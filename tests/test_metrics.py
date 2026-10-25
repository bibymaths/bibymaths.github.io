"""Deterministic adapter, reconciliation, privacy, export, and CLI tests. No network."""
from __future__ import annotations
import copy
import io
import json
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit

import jsonschema

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from metrics import adapters as api
from metrics.core import (ROOT, collect, expire, json_text, latex, reconcile,
                          summarize, tex_escape, utcnow, validate)
from metrics.http import Client, NoRedirect, SourceError
import update_metrics

FIXTURE = json.loads((Path(__file__).parent / "fixtures/metrics.json").read_text())
PROJECTS = [dict(id="example", pypi="example", doi="10.5281/zenodo.100",
                 repo_visibility="public", repo="https://github.com/bibymaths/example"),
            dict(id="private-project", repo_visibility="private")]


def fixture(key): return copy.deepcopy(FIXTURE[key])


def pypi_response(downloads=2):
    end = date.today() - timedelta(days=1)
    rows = [{"category": "without_mirrors", "date": (end - timedelta(days=i)).isoformat(),
             "downloads": downloads} for i in range(30)]
    rows += [{**r, "category": "with_mirrors", "downloads": 1000} for r in rows]
    return {"package": "example", "type": "overall_downloads", "data": rows}


class FakeClient:
    def __init__(self): self.fail = set(); self.records = [fixture("zenodo")]; self.packages = [fixture("ghcr")]
    def get(self, url):
        if any(host in url for host in self.fail): raise SourceError("network_error")
        if "pypi.org/pypi/" in url: return {"info": {"name": "example"}}
        if "pypistats.org" in url and "/recent" in url: return {"package":"example","type":"recent_downloads","data":{"last_month":60}}
        if "pypistats.org" in url: return pypi_response()
        if "zenodo.org/api/records/" in url: return fixture("zenodo")
        if "api.github.com/repos/" in url:
            return {"private": False, "html_url": "https://github.com/bibymaths/example", "stargazers_count": 3, "forks_count": 1}
        raise AssertionError(url)
    def pages(self, url, params=None, **kwargs):
        if any(host in url for host in self.fail): raise SourceError("network_error")
        if "zenodo.org" in url: return self.records
        if "/versions" in url: return [fixture("version")]
        if "/packages" in url: return self.packages
        if "/releases" in url: return []
        raise AssertionError(url)


class Response(io.BytesIO):
    def geturl(self): return "https://api.github.com/test"


class HTTPTests(unittest.TestCase):
    def test_timeout_retry_exhaustion(self):
        calls=[]; waits=[]
        def opener(*args, **kwargs): calls.append(1); raise TimeoutError()
        with self.assertRaisesRegex(SourceError, "network_error"):
            Client(opener=opener, sleep=waits.append).get("https://api.github.com/test")
        self.assertEqual(len(calls), 3); self.assertEqual(waits, [1,2])

    def test_retry_then_success(self):
        results = [URLError("network"), Response(b'{}')]
        def opener(*args, **kwargs):
            r=results.pop(0)
            if isinstance(r, Exception): raise r
            return r
        self.assertEqual(Client(opener=opener, sleep=lambda _:None).get("https://api.github.com/test"), {})

    def test_rate_limit_does_not_wait_unbounded(self):
        def opener(*args, **kwargs): raise HTTPError("x", 403, "limited", {"X-RateLimit-Remaining":"0", "Retry-After":"60"}, None)
        with self.assertRaisesRegex(SourceError,"rate_limited"):
            Client(opener=opener).get("https://api.github.com/test")

    def test_status_codes(self):
        for status,code in [(404,"not_found"),(401,"access_denied"),(403,"access_denied"),(500,"upstream_error"),(429,"rate_limited")]:
            with self.subTest(status=status):
                def opener(*args, **kwargs): raise HTTPError("x", status, "error", {}, None)
                with self.assertRaisesRegex(SourceError,code):
                    Client(opener=opener,sleep=lambda _:None).get("https://api.github.com/test")

    def test_malformed_json(self):
        with self.assertRaisesRegex(SourceError,"malformed_response"):
            Client(opener=lambda *a,**k:Response(b'not json')).get("https://api.github.com/test")

    def test_credentials_scoped_to_github(self):
        seen=[]
        class R(Response):
            def geturl(self): return "https://pypi.org/test"
        def opener(req,**kwargs): seen.append(dict(req.header_items())); return R(b'{}')
        Client("secret", "package-secret",opener=opener).get("https://pypi.org/test")
        self.assertNotIn("Authorization",seen[0])

    def test_packages_token_is_separate(self):
        seen=[]
        class R(Response):
            def geturl(self): return "https://api.github.com/users/x/packages"
        def opener(req,**kwargs): seen.append(req.get_header("Authorization")); return R(b'[]')
        Client("repo-secret","read-only",opener=opener).get("https://api.github.com/users/x/packages")
        self.assertEqual(seen,["Bearer read-only"])

    def test_untrusted_urls_and_redirects(self):
        for url in ["http://api.github.com/test","https://token@api.github.com/test","https://example.org/test"]:
            with self.assertRaises(SourceError): Client().get(url)
        self.assertIsNone(NoRedirect().redirect_request(None,None,302,"",{},"https://evil.example"))

    def test_zenodo_pagination_uses_anonymous_limit(self):
        client=Client(); queries=[]
        def get(url):
            q=parse_qs(urlsplit(url).query); queries.append(q)
            page=int(q["page"][0]); return {"hits":{"hits":[{"id":i} for i in range(25 if page==1 else 1)],"total":26}}
        client.get=get
        self.assertEqual(len(client.pages("https://zenodo.org/api/records",zenodo=True)),26)
        self.assertEqual(queries[0]["size"],["25"]); self.assertEqual(len(queries),2)

    def test_ghcr_pagination(self):
        client=Client(); calls=[]
        def get(url):
            calls.append(url); return [{"id":i} for i in range(100)] if len(calls)==1 else []
        client.get=get
        self.assertEqual(len(client.pages("https://api.github.com/users/x/packages")),100)
        self.assertIn("page=2",calls[1])

    def test_github_link_header_overrides_default_page_size(self):
        class PagedResponse(io.BytesIO):
            def __init__(self,url,page):
                super().__init__(json.dumps([{"id":i} for i in range(30 if page==1 else 2)]).encode())
                self.url=url; self.headers={"Link":'<https://api.github.com/ignored>; rel="next"' if page==1 else ''}
            def geturl(self): return self.url
        def opener(request,**kwargs):
            return PagedResponse(request.full_url,int(parse_qs(urlsplit(request.full_url).query)["page"][0]))
        client=Client(opener=opener)
        self.assertEqual(len(client.pages('https://api.github.com/users/example/packages/container/example/versions')),32)

    def test_truncated_zenodo_search_rejected(self):
        client=Client(); client.get=lambda _: {"hits":{"hits":[],"total":{"value":10000,"relation":"gte"}}}
        with self.assertRaisesRegex(SourceError,"incomplete_pagination"):
            client.pages("https://zenodo.org/api/records",zenodo=True)


class AdapterTests(unittest.TestCase):
    def test_pypi_counts_without_mirrors_only(self):
        result=api.pypi(FakeClient(),"Example",history=True)
        self.assertEqual(result["downloads_30d"],60)
        self.assertEqual(result["period"]["days"],30); self.assertEqual(len(result["history"]),30)

    def test_zero_is_available(self):
        client=FakeClient(); original=client.get
        client.get=lambda u: {"package":"example","type":"recent_downloads","data":{"last_month":0}} if "pypistats.org" in u else original(u)
        self.assertEqual(api.pypi(client,"example")["downloads_30d"],0)

    def test_unknown_package(self):
        client=FakeClient(); client.get=lambda _: (_ for _ in ()).throw(SourceError("not_found"))
        with self.assertRaisesRegex(SourceError,"not_found"): api.pypi(client,"deleted")

    def test_pypi_downtime(self):
        client=FakeClient(); client.fail={"pypistats.org"}
        with self.assertRaisesRegex(SourceError,"network_error"): api.pypi(client,"example")

    def test_sparse_history_not_invented_and_duplicates_rejected(self):
        for duplicate in [True,False]:
            client=FakeClient(); original=client.get; response=pypi_response()
            if duplicate: response["data"].append(response["data"][0])
            else: response["data"].pop(0)
            client.get=lambda u: response if "/overall" in u else original(u)
            result=api.pypi(client,"example",history=True)
            self.assertEqual(result["downloads_30d"],60)
            self.assertEqual(result["history_status"],"unavailable" if duplicate else "current")
            if not duplicate: self.assertEqual(len(result["history"]),29)

    def test_negative_and_boolean_counts_rejected(self):
        for value in [-1,True,1.5,"5",None]:
            with self.assertRaises(SourceError): api.count(value)

    def test_pypi_identity_mismatch(self):
        client=FakeClient(); client.get=lambda _: {"info":{"name":"different"}}
        with self.assertRaisesRegex(SourceError,"identity_mismatch"): api.pypi(client,"example")

    def test_zenodo_counter_scope(self):
        result=api.zenodo_metrics(fixture("zenodo"))
        self.assertEqual(result["unique_downloads_all_versions"],20)
        self.assertEqual(result["unique_downloads_record"],5)
        self.assertEqual(result["downloads_all_versions"],30)

    def test_zenodo_discovery_verifies_returned_orcid(self):
        client=FakeClient(); unrelated=fixture("zenodo")
        unrelated["metadata"]["creators"][0]["orcid"]="0000-0000-0000-0000"
        client.records.append(unrelated)
        self.assertEqual(len(api.zenodo_discover(client)),1)

    def test_zenodo_contributor_orcid_url_supported(self):
        client=FakeClient(); record=client.records[0]
        record["metadata"]["creators"]=[]
        record["metadata"]["contributors"]=[{"orcid":"https://orcid.org/0009-0005-3179-7408"}]
        self.assertEqual(len(api.zenodo_discover(client)),1)

    def test_zenodo_missing_all_versions_not_fabricated(self):
        record=fixture("zenodo"); record["stats"]={"unique_downloads":5}
        self.assertNotIn("unique_downloads_all_versions",api.zenodo_metrics(record))

    def test_zenodo_nested_explicit_scope(self):
        record=fixture("zenodo"); record["stats"]={"all_versions":{"unique_downloads":9}}
        self.assertEqual(api.zenodo_metrics(record)["unique_downloads_all_versions"],9)

    def test_zenodo_missing_doi(self):
        record=fixture("zenodo"); del record["doi"]
        with self.assertRaisesRegex(SourceError,"missing_doi"): api.zenodo_identity(record)

    def test_concept_doi_resolution(self):
        client=FakeClient(); client.get=lambda _: (_ for _ in ()).throw(SourceError("not_found"))
        self.assertEqual(api.zenodo_record(client,"10.5281/zenodo.100")["id"],101)

    def test_private_package_and_repo_exclusion(self):
        client=FakeClient(); private=fixture("ghcr"); private["visibility"]="private"; client.packages.append(private)
        result=api.ghcr(client); self.assertEqual(len(result),1)
        self.assertNotIn("pulls",result[0]); self.assertNotIn("downloads",result[0])
        client.packages[0]["repository"]["private"]=True
        self.assertIsNone(api.ghcr(client)[0]["repository"])

    def test_github_release_assets_distinct(self):
        client=FakeClient(); original=client.pages
        client.pages=lambda u,*a,**k:[{"id":1,"draft":False,"prerelease":False,"published_at":"2025-01-01T00:00:00Z","tag_name":"v1","assets":[{"id":1,"download_count":12}]}]*2 if "/releases" in u else original(u,*a,**k)
        result=api.github(client,PROJECTS[0]["repo"])
        self.assertEqual(result["release_asset_downloads"],12); self.assertEqual(result["release_count"],1)
        self.assertNotIn("package_downloads",result)

    def test_duplicate_ghcr_packages_counted_once(self):
        client=FakeClient(); client.packages.append(fixture('ghcr'))
        self.assertEqual(len(api.ghcr(client)),1)


class PipelineTests(unittest.TestCase):
    def dataset(self,client=None,previous=None):
        return collect(client or FakeClient(),copy.deepcopy(PROJECTS),[],previous,github=True,reuse_daily_cache=False)

    def test_schema_and_summary(self):
        data,report=self.dataset(); validate(data,PROJECTS,[])
        self.assertEqual(data["summary"]["pypi_downloads_30d"]["value"],60)
        self.assertEqual(data["summary"]["zenodo_unique_downloads"]["value"],20)
        self.assertEqual(data["summary"]["public_ghcr_packages"]["value"],1)
        self.assertNotIn("private-project",data["projects"])
        self.assertTrue(all(c["verified"] for c in report["candidates"]))

    def test_stable_ids_not_slugs_or_names(self):
        identity=api.zenodo_identity(fixture("zenodo"))
        ids,reasons=reconcile(identity,PROJECTS,[])
        self.assertEqual(ids,["example"]); self.assertIn("exact_curated_doi",reasons)
        identity["doi"]="10.5281/zenodo.900"; identity["concept_doi"]=""; identity["repositories"]=[]
        self.assertEqual(reconcile(identity,PROJECTS,[])[0],[])

    def test_duplicate_versions_and_concept_doi(self):
        client=FakeClient(); new=fixture("zenodo"); new["id"]=102; new["doi"]="10.5281/zenodo.102"
        client.records += [new,copy.deepcopy(new)]
        data,_=self.dataset(client); validate(data,PROJECTS,[])
        self.assertEqual(data["summary"]["zenodo_unique_downloads"]["value"],20)
        self.assertEqual(len(data["projects"]["example"]["zenodo"]["records"]),1)

    def test_scholarly_outputs_not_software(self):
        client=FakeClient(); client.records[0]["metadata"]["resource_type"]["type"]="publication"
        # Ensure direct lookups also return the scholarly record.
        original=client.get; client.get=lambda u: client.records[0] if "zenodo.org" in u else original(u)
        data,report=self.dataset(client)
        self.assertIsNone(data["summary"]["zenodo_unique_downloads"]["value"])
        self.assertFalse(report["candidates"][0]["verified"])

    def test_reclassified_concept_revokes_prior_software_observation(self):
        old,_=self.dataset()
        for resource_type in ["publication","poster","other"]:
            with self.subTest(resource_type=resource_type):
                client=FakeClient()
                client.records[0]["metadata"]["resource_type"]["type"]=resource_type
                original=client.get
                client.get=lambda url: client.records[0] if "zenodo.org" in url else original(url)
                data,report=self.dataset(client,old)
                validate(data,PROJECTS,[])
                entry=data["projects"]["example"]["zenodo"]
                self.assertEqual(entry["error"],"non_software_output")
                self.assertEqual(entry["status"],"unavailable")
                self.assertFalse(entry["available"])
                self.assertNotIn("records",entry)
                self.assertIsNone(data["summary"]["zenodo_unique_downloads"]["value"])
                self.assertEqual(data["summary"]["zenodo_unique_downloads"]["included_projects"],0)
                self.assertTrue(all(not c["verified"] for c in report["candidates"] if c["source"]=="zenodo"))
                self.assertEqual(data["projects"]["example"]["pypi"]["status"],"current")

    def test_reclassified_repository_only_concept_revoked_after_relationship_loss(self):
        projects=copy.deepcopy(PROJECTS); projects[0].pop("doi")
        old,_=collect(FakeClient(),projects,[])
        client=FakeClient()
        client.records[0]["metadata"]["resource_type"]["type"]="publication"
        client.records[0]["metadata"]["related_identifiers"]=[]
        data,_=collect(client,projects,[],old)
        validate(data,projects,[])
        entry=data["projects"]["example"]["zenodo"]
        self.assertEqual(entry["error"],"non_software_output")
        self.assertFalse(entry["available"])
        self.assertNotIn("records",entry)

    def test_non_software_version_exclusion_outranks_discovery_failure(self):
        old,_=self.dataset(); client=FakeClient(); rejected=fixture("zenodo")
        rejected["metadata"]["resource_type"]["type"]="publication"
        original_get,original_pages=client.get,client.pages
        client.get=lambda url: rejected if "zenodo.org" in url else original_get(url)
        def pages(url,*args,**kwargs):
            if "zenodo.org" in url: raise SourceError("network_error")
            return original_pages(url,*args,**kwargs)
        client.pages=pages
        data,_=self.dataset(client,old)
        validate(data,PROJECTS,[])
        self.assertEqual(data["projects"]["example"]["zenodo"]["error"],"non_software_output")
        self.assertFalse(data["projects"]["example"]["zenodo"]["available"])

    def test_conflicting_resource_types_revoke_whole_concept(self):
        old,_=self.dataset()
        for rejected_is_latest in [False,True]:
            with self.subTest(rejected_is_latest=rejected_is_latest):
                client=FakeClient(); rejected=fixture("zenodo")
                rejected.update(id=102 if rejected_is_latest else 99,
                                doi="10.5281/zenodo.102" if rejected_is_latest else "10.5281/zenodo.99")
                rejected["metadata"]["resource_type"]["type"]="publication"
                client.records.append(rejected)
                data,_=self.dataset(client,old)
                validate(data,PROJECTS,[])
                self.assertEqual(data["projects"]["example"]["zenodo"]["error"],"non_software_output")
                self.assertFalse(data["projects"]["example"]["zenodo"]["available"])

    def test_outputs_doi_cross_reference(self):
        p=copy.deepcopy(PROJECTS); p[0].pop("doi")
        identity=api.zenodo_identity(fixture("zenodo")); identity["repositories"]=[]
        output={"id":"out","project":"example","doi":identity["doi"],"schema_type":"SoftwareSourceCode"}
        self.assertEqual(reconcile(identity,p,[output])[0],["example"])
        output["schema_type"]="ScholarlyArticle"
        self.assertEqual(reconcile(identity,p,[output])[0],[])

    def test_ambiguous_candidates_quarantined(self):
        p=copy.deepcopy(PROJECTS); p.append(dict(id="other",repo_visibility="private",doi="10.5281/zenodo.101"))
        data,report=collect(FakeClient(),p,[])
        candidate=next(c for c in report["candidates"] if c["source"]=="zenodo")
        self.assertFalse(candidate["verified"]); self.assertEqual(candidate["reason"],["ambiguous_identity"])
        self.assertIsNone(data["summary"]["zenodo_unique_downloads"]["value"])

    def test_unmatched_candidates_not_published(self):
        client=FakeClient(); extra=fixture("zenodo"); extra.update(id=901,conceptrecid="900",doi="10.5281/zenodo.901",conceptdoi="10.5281/zenodo.900")
        extra["metadata"]["related_identifiers"]=[]; client.records.append(extra)
        data,report=self.dataset(client)
        self.assertEqual(len(data["projects"]["example"]["zenodo"]["records"]),1)
        self.assertTrue(any(not c["verified"] for c in report["candidates"]))

    def test_partial_failure_preserves_values_and_timestamp(self):
        old,_=self.dataset(); client=FakeClient(); client.fail={"pypistats.org"}
        data,_=self.dataset(client,old); validate(data,PROJECTS,[])
        entry=data["projects"]["example"]["pypi"]
        self.assertEqual(entry["downloads_30d"],60); self.assertEqual(entry["status"],"stale")
        self.assertEqual(entry["collected_at"],old["projects"]["example"]["pypi"]["collected_at"])
        self.assertIsNone(data["summary"]["pypi_downloads_30d"]["value"])
        self.assertEqual(data["summary"]["zenodo_unique_downloads"]["value"],20)

    def test_new_verified_concept_failure_prevents_current_partial_total(self):
        old,_=self.dataset()
        for stats in [{}, {"version_unique_downloads":"invalid"}]:
            for previous in [None,old]:
                with self.subTest(stats=stats,previous=bool(previous)):
                    client=FakeClient(); new=fixture("zenodo")
                    new.update(id=201,conceptrecid="200",doi="10.5281/zenodo.201",
                               conceptdoi="10.5281/zenodo.200",stats=stats)
                    client.records.append(new)
                    data,_=self.dataset(client,previous)
                    validate(data,PROJECTS,[])
                    entry=data["projects"]["example"]["zenodo"]
                    self.assertEqual(entry["status"],"stale" if previous else "unavailable")
                    self.assertEqual(entry["error"],"missing_metric" if not stats else "invalid_count")
                    if previous:
                        self.assertEqual(entry["records"],old["projects"]["example"]["zenodo"]["records"])
                        self.assertEqual(entry["collected_at"],old["projects"]["example"]["zenodo"]["collected_at"])
                    else:
                        self.assertNotIn("records",entry)
                    summary=data["summary"]["zenodo_unique_downloads"]
                    self.assertIsNone(summary["value"])
                    self.assertEqual(summary["included_projects"],0)
                    self.assertEqual(data["projects"]["example"]["pypi"]["status"],"current")

    def test_failed_repository_only_concept_remains_eligible_but_unavailable(self):
        projects=copy.deepcopy(PROJECTS); projects[0].pop("doi")
        client=FakeClient(); client.records[0]["stats"]={}
        data,_=collect(client,projects,[])
        validate(data,projects,[])
        self.assertEqual(data["projects"]["example"]["zenodo"]["status"],"unavailable")
        self.assertEqual(data["summary"]["zenodo_unique_downloads"]["eligible_projects"],1)

    def test_restricted_curated_record_revokes_fallback_despite_discovery_outage(self):
        old,_=self.dataset()
        for access in ["restricted","closed","embargoed"]:
            with self.subTest(access=access):
                client=FakeClient(); rejected=fixture("zenodo")
                rejected["metadata"]["access_right"]=access
                original_get,original_pages=client.get,client.pages
                client.get=lambda url: rejected if "zenodo.org" in url else original_get(url)
                def pages(url,*args,**kwargs):
                    if "zenodo.org" in url: raise SourceError("network_error")
                    return original_pages(url,*args,**kwargs)
                client.pages=pages
                data,_=self.dataset(client,old)
                validate(data,PROJECTS,[])
                entry=data["projects"]["example"]["zenodo"]
                self.assertEqual(entry["error"],"not_public")
                self.assertFalse(entry["available"])
                self.assertNotIn("records",entry)
                self.assertIsNone(data["summary"]["zenodo_unique_downloads"]["value"])

    def test_restricted_discovered_record_revokes_prior_repository_match(self):
        projects=copy.deepcopy(PROJECTS); projects[0].pop("doi")
        old,_=collect(FakeClient(),projects,[])
        for access in ["restricted","closed"]:
            with self.subTest(access=access):
                client=FakeClient()
                client.records[0]["metadata"]["access_right"]=access
                # Even loss of the relationship cannot resurrect the prior concept.
                client.records[0]["metadata"]["related_identifiers"]=[]
                data,report=collect(client,projects,[],old)
                validate(data,projects,[])
                entry=data["projects"]["example"]["zenodo"]
                self.assertEqual(entry["error"],"not_public")
                self.assertFalse(entry["available"])
                self.assertNotIn("records",entry)
                self.assertFalse(any(c["source"]=="zenodo" for c in report["candidates"]))

    def test_restricted_concept_cannot_reenter_through_other_open_versions(self):
        old,_=self.dataset()
        for stats in [fixture("zenodo")["stats"],{}]:
            with self.subTest(stats=stats):
                client=FakeClient(); rejected=fixture("zenodo")
                rejected["id"]=102; rejected["doi"]="10.5281/zenodo.102"
                rejected["metadata"]["access_right"]="restricted"
                client.records[0]["stats"]=stats
                client.records.append(rejected)
                original=client.get
                client.get=lambda url: client.records[0] if "zenodo.org" in url else original(url)
                data,_=self.dataset(client,old)
                validate(data,PROJECTS,[])
                self.assertEqual(data["projects"]["example"]["zenodo"]["error"],"not_public")
                self.assertFalse(data["projects"]["example"]["zenodo"]["available"])

    def test_unknown_and_unavailable_distinct(self):
        client=FakeClient(); client.fail={"pypistats.org"}; data,_=self.dataset(client)
        e=data["projects"]["example"]["pypi"]; self.assertFalse(e["available"]); self.assertNotIn("downloads_30d",e)
        self.assertEqual(e["status"],"unavailable")

    def test_expired_data(self):
        data,_=self.dataset(); entry=data["projects"]["example"]["pypi"]
        future=(datetime.now(timezone.utc)+timedelta(days=15)).isoformat()
        expire(entry,future); self.assertEqual(entry["status"],"stale")

    def test_no_zero_for_all_versions_missing(self):
        client=FakeClient(); client.records[0]["stats"]={"unique_downloads":5}
        original=client.get; client.get=lambda u: client.records[0] if "zenodo.org" in u else original(u)
        data,_=self.dataset(client); validate(data,PROJECTS,[])
        self.assertIsNone(data["summary"]["zenodo_unique_downloads"]["value"])

    def test_schema_rejects_unknown_fields_and_negative(self):
        data,_=self.dataset()
        for field,value in [("pulls",5),("downloads_30d",-1),("downloads_30d",True)]:
            bad=copy.deepcopy(data); bad["projects"]["example"]["pypi"][field]=value
            with self.assertRaises(jsonschema.ValidationError): validate(bad,PROJECTS,[])

    def test_wrong_summary_rejected(self):
        data,_=self.dataset(); data["summary"]["pypi_downloads_30d"]["value"]=999
        with self.assertRaisesRegex(ValueError,"incorrect summary"): validate(data,PROJECTS,[])

    def test_duplicate_concept_across_projects_rejected(self):
        data,_=self.dataset(); data["projects"]["private-project"]={"zenodo":copy.deepcopy(data["projects"]["example"]["zenodo"])}
        with self.assertRaisesRegex(ValueError,"duplicate Zenodo"): validate(data,PROJECTS,[])

    def test_sensitive_urls_rejected(self):
        data,_=self.dataset(); data["projects"]["example"]["pypi"]["url"]="https://token@pypi.org/project/example/"
        with self.assertRaises(ValueError): validate(data,PROJECTS,[])

    def test_same_day_pypi_observation_reused(self):
        old,_=self.dataset(); client=FakeClient(); client.fail={"pypistats.org", "pypi.org"}
        data,_=collect(client,PROJECTS,[],old)
        self.assertEqual(data["projects"]["example"]["pypi"],old["projects"]["example"]["pypi"])

    def test_discovered_only_zenodo_survives_outage(self):
        projects=copy.deepcopy(PROJECTS); projects[0].pop("doi")
        old,_=collect(FakeClient(),projects,[])
        client=FakeClient(); client.fail={"zenodo.org"}
        data,_=collect(client,projects,[],old)
        self.assertEqual(data["projects"]["example"]["zenodo"]["status"],"stale")
        self.assertEqual(data["projects"]["example"]["zenodo"]["records"],old["projects"]["example"]["zenodo"]["records"])
        validate(data,projects,[])

    def test_expired_current_snapshot_rejected(self):
        data,_=self.dataset(); data["projects"]["example"]["pypi"]["collected_at"]=(datetime.now(timezone.utc)-timedelta(days=15)).isoformat()
        with self.assertRaisesRegex(ValueError,"expired data"): validate(data,PROJECTS,[])

    def test_unapproved_zenodo_evidence_rejected(self):
        data,_=self.dataset(); data["projects"]["example"]["zenodo"]["records"][0]["identity_evidence"]["identifier"]="10.5281/zenodo.99999"
        with self.assertRaisesRegex(ValueError,"unapproved Zenodo"): validate(data,PROJECTS,[])

    def test_private_repo_stars_never_published(self):
        client=FakeClient(); original=client.get
        client.get=lambda url: {"private":True,"html_url":PROJECTS[0]["repo"]} if "api.github.com/repos" in url else original(url)
        old,_=self.dataset(); data,_=self.dataset(client,old)
        self.assertFalse(data["projects"]["example"]["github"]["available"])
        self.assertNotIn("stars",data["projects"]["example"]["github"])

    def test_rate_limited_ghcr_retains_inventory(self):
        old,_=self.dataset(); client=FakeClient(); original=client.pages
        def pages(url,*a,**k):
            if "/packages" in url: raise SourceError("rate_limited")
            return original(url,*a,**k)
        client.pages=pages
        data,_=self.dataset(client,old)
        self.assertEqual(data["projects"]["example"]["ghcr"]["status"],"stale")
        self.assertEqual(len(data["projects"]["example"]["ghcr"]["packages"]),1)
        self.assertIsNone(data["summary"]["public_ghcr_packages"]["value"])

    def test_latex_and_missing_macros(self):
        data,_=self.dataset(); tex=latex(data)
        self.assertIn(r'\newcommand{\PyPIDownloadsThirtyDays}{60}',tex)
        self.assertIn(r'\newcommand{\ZenodoUniqueDownloads}{20}',tex)
        self.assertEqual(tex_escape('a_%&#{}\\'),r'a\_\%\&\#\{\}\textbackslash{}')
        client=FakeClient(); client.fail={"pypi.org","zenodo.org","api.github.com"}
        missing,_=self.dataset(client); self.assertIn(r'\newcommand{\PyPIDownloadsThirtyDays}{N/A}',latex(missing))

    def test_deterministic_serialization(self):
        a,_=self.dataset(); b=copy.deepcopy(a)
        self.assertEqual(json_text(a),json_text(b)); self.assertTrue(json_text(a).endswith('\n'))

    def test_generator_writes_only_validated_outputs(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(update_metrics,'registry',return_value=(PROJECTS,[])):
            code=update_metrics.main(['--output-root',temp,'--github'],client=FakeClient())
            self.assertEqual(code,0)
            root=Path(temp); data=json.loads((root/'data/metrics.json').read_text()); validate(data,PROJECTS,[])
            self.assertEqual((root/'data/metrics.json').read_text(),(root/'static/metrics/software.json').read_text())
            self.assertTrue((root/'generated/stats.tex').exists()); self.assertTrue((root/'generated/discovery-candidates.json').exists())
            with patch.object(update_metrics,'validate',side_effect=ValueError('invalid')):
                before=(root/'data/metrics.json').read_text()
                with self.assertRaises(ValueError): update_metrics.main(['--output-root',temp],client=FakeClient())
                self.assertEqual((root/'data/metrics.json').read_text(),before)


if __name__ == '__main__': unittest.main()
