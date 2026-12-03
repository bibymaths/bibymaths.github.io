"""Structural checks for the GitHub Pages deployment workflow (Astro site, installed at cutover, D-30).

Replaces the Hugo-era tests/test_metrics_workflow.py, which read .github/workflows/hugo.yaml.
Same guarantees: monthly refresh through the snapshot workflow (D-71), statistics collected and validated before the build, no pushes or
commits from the deploy, cache restore/save share a key, the CV export never publishes candidates.
"""
from pathlib import Path
import unittest
import yaml

ROOT=Path(__file__).resolve().parents[1]
WORKFLOW=ROOT/'.github/workflows/deploy.yml'
BUILD='Build (cards, astro check, build, Pagefind, privacy scan)'


class WorkflowTests(unittest.TestCase):
    def test_schedule_and_existing_deployment_preserved(self):
        # BaseLoader preserves the YAML 'on' key instead of YAML 1.1 boolean coercion.
        d=yaml.load(WORKFLOW.read_text(),Loader=yaml.BaseLoader)
        # monthly (D-71): no schedule of its own; the monthly snapshot workflow starts it, and it runs on push
        self.assertNotIn('schedule',d['on'])
        # gitleaks-action fails on any other event (a workflow_run deploy broke on 2026-12-01)
        self.assertLessEqual(set(d['on']),{'push','pull_request','workflow_dispatch','schedule'})
        snap=yaml.load((ROOT/'.github/workflows/github-snapshot.yml').read_text(),Loader=yaml.BaseLoader)
        self.assertEqual(snap['on']['schedule'],[{'cron':'17 3 1 * *'}])
        self.assertEqual(snap['permissions']['actions'],'write')
        last=snap['jobs']['snapshot']['steps'][-1]
        self.assertIn('gh workflow run deploy.yml --ref main',last['run'])
        self.assertNotIn('if',last)
        self.assertIn('push',d['on']); self.assertIn('workflow_dispatch',d['on'])
        self.assertEqual(d['permissions'],{'contents':'read','pages':'write','id-token':'write'})
        self.assertEqual(d['jobs']['deploy']['needs'],'build')
        self.assertEqual(d['jobs']['deploy']['steps'][0]['uses'],'actions/deploy-pages@v4')
        steps=d['jobs']['build']['steps']; names=[s.get('name') for s in steps]
        for name in ['Install and test research metrics tools','Collect and validate research metrics',
                     'Scan repository with Gitleaks',BUILD,'Check links']:
            self.assertIn(name,names)
        self.assertLess(names.index('Collect and validate research metrics'),names.index(BUILD))
        self.assertFalse(any('git push' in s.get('run','') or 'git commit' in s.get('run','') for s in steps))

    def test_gitleaks_is_authenticated(self):
        # without the token the action's owner lookup is anonymous; when it is rate limited it demands a licence
        for name in ('deploy.yml','ci.yml'):
            d=yaml.load((ROOT/'.github/workflows'/name).read_text(),Loader=yaml.BaseLoader)
            steps=[s for j in d['jobs'].values() for s in j['steps'] if s.get('uses','').startswith('gitleaks/')]
            self.assertEqual(len(steps),1,name)
            self.assertEqual(steps[0].get('env',{}).get('GITHUB_TOKEN'),'${{ github.token }}',name)

    def test_cache_and_export_do_not_publish_candidates(self):
        d=yaml.load(WORKFLOW.read_text(),Loader=yaml.BaseLoader)
        steps=d['jobs']['build']['steps']
        restore=next(s for s in steps if s.get('uses')=='actions/cache/restore@v4')
        save=next(s for s in steps if s.get('uses')=='actions/cache/save@v4')
        self.assertEqual(restore['with']['key'],save['with']['key'])
        collect=next(s for s in steps if s.get('name')=='Collect and validate research metrics')
        self.assertIn('--deployed-snapshot',collect['run']); self.assertIn('--previous',collect['run'])
        export=next(s for s in steps if s.get('uses')=='actions/upload-artifact@v4')
        self.assertNotIn('discovery-candidates',export['with']['path'])
        self.assertIn('generated/stats.tex',export['with']['path'])


if __name__=='__main__': unittest.main()
