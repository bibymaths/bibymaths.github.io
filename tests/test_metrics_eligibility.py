"""Eligibility transitions must not restore rejected observations through fallback."""
from __future__ import annotations

import copy
import itertools
import unittest

from test_metrics import FakeClient, PROJECTS, fixture
from metrics import adapters as api
from metrics.core import PUBLICATION_EXCLUSIONS, collect, state, summarize, utcnow, validate
from metrics.http import SourceError


class EligibilityTests(unittest.TestCase):
    def setUp(self):
        self.projects = copy.deepcopy(PROJECTS)
        self.projects[0].pop("doi")
        self.old, _ = collect(FakeClient(), self.projects, [])

    def assert_revoked(self, data, error):
        validate(data, self.projects, [])
        entry = data["projects"]["example"]["zenodo"]
        self.assertFalse(entry["available"])
        self.assertEqual(entry["status"], "unavailable")
        self.assertEqual(entry["error"], error)
        self.assertNotIn("records", entry)
        self.assertNotIn("collected_at", entry)
        self.assertIsNone(data["summary"]["zenodo_unique_downloads"]["value"])

    def client_with_record(self, record, *, search=True):
        client = FakeClient()
        client.records = [record] if search else []
        original_get = client.get
        client.get = lambda url: record if "zenodo.org" in url else original_get(url)
        return client

    def test_confirmed_exclusion_survives_incomplete_presentation_metadata(self):
        for error, change in [("non_software_output", "publication"), ("not_public", "closed")]:
            for missing in ["title", "publication_date", "doi", "related_identifiers"]:
                with self.subTest(error=error, missing=missing):
                    record = fixture("zenodo")
                    if error == "not_public": record["metadata"]["access_right"] = change
                    else: record["metadata"]["resource_type"]["type"] = change
                    if missing == "doi": record.pop("doi")
                    else: record["metadata"].pop(missing)
                    data, _ = collect(self.client_with_record(record), self.projects, [], self.old)
                    self.assert_revoked(data, error)

    def test_prior_record_refreshed_when_missing_from_orcid_results(self):
        for error in ["non_software_output", "not_public"]:
            for outage in [False, True]:
                with self.subTest(error=error, outage=outage):
                    record = fixture("zenodo")
                    if error == "not_public": record["metadata"]["access_right"] = "restricted"
                    else: record["metadata"]["resource_type"]["type"] = "publication"
                    client = self.client_with_record(record, search=False)
                    if outage:
                        original = client.pages
                        def pages(url, *args, **kwargs):
                            if "zenodo.org" in url: raise SourceError("network_error")
                            return original(url, *args, **kwargs)
                        client.pages = pages
                    data, _ = collect(client, self.projects, [], self.old)
                    self.assert_revoked(data, error)

    def test_rejection_precedence_independent_of_record_order(self):
        restricted = fixture("zenodo"); restricted["metadata"]["access_right"] = "restricted"
        publication = fixture("zenodo"); publication["metadata"]["resource_type"]["type"] = "publication"
        malformed = fixture("zenodo"); malformed["stats"] = {}
        for records in itertools.permutations([restricted, publication, malformed]):
            with self.subTest(order=[r["metadata"]["access_right"] for r in records]):
                client = FakeClient(); client.records = list(records)
                data, _ = collect(client, self.projects, [], self.old)
                self.assert_revoked(data, "not_public")

    def test_fallback_policy_enforced_at_state_boundary(self):
        prior = self.old["projects"]["example"]["zenodo"]
        for error in PUBLICATION_EXCLUSIONS:
            for payload in [None, {"records": prior["records"]}]:
                with self.subTest(error=error, payload=bool(payload)):
                    result = state(payload, utcnow(), error, prior)
                    self.assertFalse(result["available"])
                    self.assertNotIn("records", result)
                    self.assertEqual(result["error"], error)

    def test_validator_rejects_available_exclusions_even_with_valid_old_records(self):
        for error in PUBLICATION_EXCLUSIONS:
            for status in ["current", "stale"]:
                with self.subTest(error=error, status=status):
                    data = copy.deepcopy(self.old)
                    data["projects"]["example"]["zenodo"].update(error=error, status=status)
                    data["summary"] = summarize(data["projects"])
                    with self.assertRaisesRegex(ValueError, "excluded observation"):
                        validate(data, self.projects, [])

    def test_malformed_new_verified_concept_cannot_reduce_current_total(self):
        client = FakeClient(); incomplete = fixture("zenodo")
        incomplete.update(id=201, conceptrecid="200", doi="10.5281/zenodo.201", conceptdoi="10.5281/zenodo.200")
        incomplete["metadata"].pop("title")
        client.records.append(incomplete)
        data, _ = collect(client, self.projects, [], self.old)
        validate(data, self.projects, [])
        entry = data["projects"]["example"]["zenodo"]
        self.assertEqual(entry["status"], "stale")
        self.assertEqual(entry["error"], "malformed_response")
        self.assertEqual(entry["records"], self.old["projects"]["example"]["zenodo"]["records"])
        self.assertIsNone(data["summary"]["zenodo_unique_downloads"]["value"])

    def test_changed_project_association_quarantines_old_and_new_project(self):
        projects = self.projects + [{"id":"other", "repo_visibility":"public", "repo":"https://github.com/bibymaths/other"}]
        record = fixture("zenodo")
        record["metadata"]["related_identifiers"][0]["identifier"] = "https://github.com/bibymaths/other"
        data, _ = collect(self.client_with_record(record), projects, [], self.old)
        validate(data, projects, [])
        for pid in ["example", "other"]:
            entry = data["projects"][pid]["zenodo"]
            self.assertEqual(entry["error"], "identity_mismatch")
            self.assertFalse(entry["available"])
            self.assertNotIn("records", entry)

    def test_revocation_survives_subsequent_outage_and_can_recover_on_verified_data(self):
        record = fixture("zenodo"); record["metadata"]["resource_type"]["type"] = "publication"
        rejected, _ = collect(self.client_with_record(record), self.projects, [], self.old)
        self.assert_revoked(rejected, "non_software_output")
        unavailable = FakeClient(); unavailable.fail = {"zenodo.org"}
        data, _ = collect(unavailable, self.projects, [], rejected)
        validate(data, self.projects, [])
        self.assertFalse(data["projects"]["example"]["zenodo"]["available"])
        self.assertNotIn("records", data["projects"]["example"]["zenodo"])
        recovered, _ = collect(FakeClient(), self.projects, [], data)
        validate(recovered, self.projects, [])
        self.assertEqual(recovered["projects"]["example"]["zenodo"]["status"], "current")

    def test_refresh_identity_mismatch_revokes_prior_observation(self):
        record = fixture("zenodo"); record["id"] = 999
        client = self.client_with_record(record, search=False)
        data, _ = collect(client, self.projects, [], self.old)
        self.assert_revoked(data, "identity_mismatch")

    def test_ineligible_concept_does_not_remove_other_projects_metrics(self):
        projects = self.projects + [{"id":"other", "repo_visibility":"public", "repo":"https://github.com/bibymaths/other"}]
        record = fixture("zenodo"); record["metadata"]["resource_type"]["type"] = "publication"
        other = fixture("zenodo")
        other.update(id=201, conceptrecid="200", doi="10.5281/zenodo.201", conceptdoi="10.5281/zenodo.200")
        other["metadata"]["related_identifiers"][0]["identifier"] = "https://github.com/bibymaths/other"
        client = self.client_with_record(record); client.records.append(other)
        data, _ = collect(client, projects, [], self.old)
        validate(data, projects, [])
        self.assertFalse(data["projects"]["example"]["zenodo"]["available"])
        self.assertEqual(data["projects"]["other"]["zenodo"]["status"], "current")
        self.assertEqual(data["summary"]["zenodo_unique_downloads"]["value"],20)
        self.assertEqual(data["summary"]["zenodo_unique_downloads"]["status"],"partial")

    def test_metrics_adapter_rejects_non_software_before_missing_display_fields(self):
        record = fixture("zenodo")
        record["metadata"]["resource_type"]["type"] = "publication"
        record["metadata"].pop("title")
        with self.assertRaisesRegex(SourceError, "non_software_output"):
            api.zenodo_metrics(record)

    def test_malformed_classification_is_transient_and_cannot_crash_grouping(self):
        for value in [None, [], {}, {"type": []}, {"type": {}}, {"type": None}]:
            with self.subTest(resource_type=value):
                record = fixture("zenodo"); record["metadata"]["resource_type"] = value
                data, _ = collect(self.client_with_record(record), self.projects, [], self.old)
                validate(data, self.projects, [])
                entry = data["projects"]["example"]["zenodo"]
                self.assertEqual(entry["status"], "stale")
                self.assertEqual(entry["error"], "malformed_response")
                self.assertEqual(entry["records"], self.old["projects"]["example"]["zenodo"]["records"])

    def test_confirmed_access_restriction_outranks_malformed_classification(self):
        record = fixture("zenodo")
        record["metadata"].update(access_right="closed", resource_type=["invalid"])
        data, _ = collect(self.client_with_record(record), self.projects, [], self.old)
        self.assert_revoked(data, "not_public")


if __name__ == "__main__": unittest.main()
