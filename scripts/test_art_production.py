"""Offline tests; no API credentials or calls, no production artwork modified."""
import argparse, csv, io, json, os, shutil, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import produce_art as art

class ProductionTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.assets=self.root/'game/static/game';self.assets.mkdir(parents=True)
        self.docs=self.root/'docs';self.docs.mkdir()
        for p in (art.MATRIX,art.REGISTRY):shutil.copy2(p,self.docs/p.name if p==art.MATRIX else self.assets/p.name)
        for e in art.registry().values():shutil.copy2(art.ASSETS/e['file'],self.assets/e['file'])
        self.patch=patch.multiple(art,ROOT=self.root,ASSETS=self.assets,STAGING=self.root/'.art_production',MATRIX=self.docs/art.MATRIX.name,REGISTRY=self.assets/art.REGISTRY.name);self.patch.start();self.addCleanup(self.patch.stop)
        self.key='crossing-bridge/lizard'
        # Tests remain valid after the real artwork library is complete.
        reg=art.registry();reg.pop(self.key,None);art.REGISTRY.write_text(json.dumps(reg))
        rows=art.read_rows()
        for row in rows:
            if art.key_for(row)==self.key:row['status']='MISSING'
        with art.MATRIX.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        self.job=art.jobs()[self.key];(art.ASSETS/self.job['file']).unlink(missing_ok=True)
    def fake_image(self,size=None):
        # Only a synthetic test fixture, never included in the release.
        buf=io.BytesIO();Image.new('RGB',size or (2048,1152),'#397c57').save(buf,format='WEBP');return buf.getvalue()
    def args(self,execute=False):return argparse.Namespace(key=[self.key],active_only=False,include_refresh=False,low_resolution_only=False,replace=False,limit=1,execute=execute,model=art.MODEL,quality='high',no_inspect=True)
    def test_matrix_has_all_combinations(self):
        jobs=art.jobs();self.assertEqual(sum(not k.startswith('asset/') for k in jobs),550)
        self.assertEqual(len([j for k,j in jobs.items() if not k.startswith('asset/') and j['ready']]),len(art.registry()))
        self.assertEqual(len(set(j['file'] for j in jobs.values())),len(jobs))
    def test_dry_run_never_calls_api(self):
        with patch.object(art,'api_image') as api:art.generate(self.args());api.assert_not_called()
    def test_generation_resume_and_manual_approval(self):
        data=self.fake_image()
        with patch.dict(os.environ,{'OPENAI_API_KEY':'unit-test-not-real'}),patch.object(art,'api_image',return_value=(data,{'request_id':'test-fixture'})) as api:
            art.generate(self.args(True));art.generate(self.args(True));self.assertEqual(api.call_count,1)
        self.assertNotIn(self.key,art.registry());art.review()
        path=art.STAGING/'review.csv'
        self.assertIn('Download review.csv',(art.STAGING/'review.html').read_text())
        with path.open(newline='') as f: rows=list(csv.DictReader(f))
        self.assertEqual(rows[0]['decision'],'');self.assertEqual(rows[0]['slots'],'lizard')
        rows[0]['decision']='APPROVE'
        def write():
            with path.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        rows[0]['slots']='dragon';write()
        with self.assertRaises(ValueError):art.import_approved()
        self.assertNotIn(self.key,art.registry())
        rows[0]['slots']='lizard';write()
        with patch.object(art.subprocess,'run') as audit:art.import_approved();audit.assert_called_once()
        self.assertEqual(art.registry()[self.key]['slots'],['lizard']);self.assertEqual(art.registry()[self.key]['sha256'],art.sha(data))
        self.assertTrue((art.ASSETS/self.job['file']).exists())
        with patch.object(art.subprocess,'run') as audit:art.import_approved();audit.assert_not_called()
    def test_wrong_resolution_rejected(self):
        with self.assertRaises(ValueError):art.check_image(self.fake_image((512,512)),self.job)
    def test_package_gate_refuses_incomplete(self):
        import subprocess
        with patch.object(art.subprocess,'run',side_effect=subprocess.CalledProcessError(1,['audit'])) as call:
            with self.assertRaises(subprocess.CalledProcessError):art.package(self.root/'release.zip',self.root/'old.zip')
            self.assertIn('--require-complete',call.call_args.args[0]);self.assertFalse((self.root/'release.zip').exists())
if __name__=='__main__':unittest.main()
