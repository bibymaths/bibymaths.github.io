"""Server-side rendering checks with isolated synthetic data, never live APIs."""
from __future__ import annotations
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("hugo"), "Hugo executable is required for template integration checks")
class HugoTests(unittest.TestCase):
    def build(self, metrics):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        shutil.copytree(ROOT / 'data', root / 'data')
        path = root / 'data/metrics.json'
        if metrics is None: path.unlink(missing_ok=True)
        else: path.write_text(json.dumps(metrics))
        override = root / 'config.toml'
        override.write_text('dataDir = ' + json.dumps(str(root / 'data')) + '\n')
        subprocess.run(['hugo','--config',f'hugo.toml,{override}','--destination',str(root/'public'),
                        '--cacheDir',str(root/'cache'),'--minify','--buildFuture'],
                       cwd=ROOT, check=True, capture_output=True, text=True,
                       env={**os.environ,'HUGO_ENVIRONMENT':'production','HUGO_RESOURCEDIR':str(root/'resources')})
        return (root/'public/software/index.html').read_text(), (root/'public/portfolio/index.html').read_text()

    def test_zero_stale_and_ghcr_render_in_static_html(self):
        metrics={'projects':{'phoskintime':{
            'pypi':{'available':True,'status':'stale','downloads_30d':0,
                    'collected_at':'2025-01-01T00:00:00Z','url':'https://pypi.org/project/phoskintime/'},
            'zenodo':{'available':True,'status':'current','collected_at':'2025-01-01T00:00:00Z',
                      'records':[{'unique_downloads_all_versions':1234,'resource_type':'software','url':'https://zenodo.org/records/101'}]},
            'ghcr':{'available':True,'status':'current','collected_at':'2025-01-01T00:00:00Z',
                    'packages':[{'name':'phoskintime','url':'https://github.com/users/bibymaths/packages/container/package/phoskintime'}]}
        }}}
        software, portfolio=self.build(metrics)
        self.assertIn('PyPI · 0 downloads / 30 days',software)
        self.assertIn('Zenodo · 1,234 unique downloads',software)
        self.assertIn('GHCR · 1 public container',software)
        self.assertIn('stale',software)
        self.assertIn('data-research-tags=ODE/PDE|Optimization|Proteomics|Networks',software)
        self.assertIn('href=https://github.com/bibymaths/phoskintime',software)
        self.assertLess(software.index('id=phoskintime'),software.index('id=tirzepatide-pbpk'))
        self.assertIn('/files/Abhinav_Mishra_CV_03_04_2026.pdf',portfolio)
        self.assertNotIn('fetch("https://pypistats.org',software)

    def test_site_works_without_metrics_dataset(self):
        software,_=self.build(None)
        self.assertIn('id=phoskintime',software)
        self.assertNotIn('class=project-metrics',software)


if __name__=='__main__': unittest.main()
