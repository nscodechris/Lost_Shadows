"""Offline Artwork Studio tests; isolated workspace, no real API calls."""
import argparse, csv, io, json, os, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from test_art_production import ProductionTests
import artwork_studio as studio
import produce_art as art

class StudioTests(ProductionTests):
    def setUp(self):
        super().setUp();self.data=self.fake_image();self.p=art.candidate(self.job);self.digest=art.sha(self.data)
        art.atomic(self.p,self.data);art.atomic(self.p.with_suffix('.json'),json.dumps({'key':self.key,'sha256':self.digest}).encode())
        art.atomic(self.p.with_suffix('.inspection.json'),json.dumps({'key':self.key,'sha256':self.digest,'verdict':'PASS','slots':['lizard'],'notes':'clear'}).encode())
        self.s=studio.Studio();self.s.refresh()
    def change(self,decision='APPROVE',slots='lizard',digest=None):return {'key':self.key,'sha256':digest or self.digest,'decision':decision,'slots':slots}
    def test_pass_is_not_approval(self):
        e=self.s.entries[self.key];self.assertEqual(e['verdict'],'PASS');self.assertEqual(e['decision'],'');self.assertNotIn(self.key,art.registry())
    def test_save_reload_and_clear(self):
        self.s.save([self.change()]);s=studio.Studio();s.refresh();self.assertEqual(s.entries[self.key]['decision'],'APPROVE');s.save([self.change('')]);self.assertEqual(studio.decisions()[self.key]['decision'],'')
    def test_preserve_other_existing_decisions(self):
        studio.write_decisions({'unrelated':{'key':'unrelated','sha256':'x','decision':'REJECT','slots':''}});self.s.save([self.change()]);self.assertIn('unrelated',studio.decisions())
    def test_wrong_slots_rejected(self):
        with self.assertRaises(ValueError):self.s.save([self.change(slots='snake')]);self.assertFalse(studio.decisions())
    def test_batch_is_atomic(self):
        with self.assertRaises(ValueError):self.s.save([self.change(),self.change('REJECT')])
        self.assertFalse(studio.decisions())
    def test_stale_digest_rejected(self):
        self.s.save([self.change()]);self.p.write_bytes(self.fake_image((512,512)))
        with self.assertRaises(ValueError):self.s.save([self.change()])
        self.s.refresh();self.assertEqual(self.s.entries[self.key]['decision'],'');self.assertTrue(self.s.entries[self.key]['error'])
    def test_replacement_does_not_inherit_approval(self):
        self.s.save([self.change()]);from PIL import Image
        buf=io.BytesIO();Image.new('RGB',(2048,1152),'#885533').save(buf,format='WEBP');data=buf.getvalue();art.atomic(self.p,data);art.atomic(self.p.with_suffix('.json'),json.dumps({'key':self.key,'sha256':art.sha(data)}).encode());self.s.refresh();self.assertEqual(self.s.entries[self.key]['decision'],'');self.assertEqual(self.s.entries[self.key]['verdict'],'UNINSPECTED')
    def test_import_uses_existing_validator(self):
        self.s.save([self.change()]);
        with patch.object(art.subprocess,'run') as audit:self.s.import_assets();audit.assert_called_once()
        self.assertTrue(self.s.entries[self.key]['imported']);self.assertEqual(self.s.snapshot()['counts']['pending_import'],0);self.assertEqual((art.ASSETS/self.job['file']).read_bytes(),self.data)
    def test_thumbnail_keeps_original(self):
        from PIL import Image
        data,typ=self.s.image(self.key,'thumb');self.assertEqual(typ,'image/webp');self.assertLessEqual(Image.open(io.BytesIO(data)).width,480);self.assertEqual(self.p.read_bytes(),self.data)
    def test_regeneration_dry_run_and_archive(self):
        self.s.save([self.change('REJECT')]);args=argparse.Namespace(key=[self.key],budget_usd=2,workers=8,inspection_workers=4,execute=False)
        with patch.object(art,'generate') as generate:studio.regenerate(args);generate.assert_not_called()
        self.assertFalse((art.STAGING/'backups').exists());args.execute=True
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake'}),patch.object(art,'generate') as generate:studio.regenerate(args);generate.assert_called_once();self.assertTrue(args.replace);self.assertTrue(args.adaptive)
        copies=list((art.STAGING/'backups').glob('studio-regenerate-*/'+self.p.name));self.assertEqual(len(copies),1);self.assertEqual(copies[0].read_bytes(),self.data)
    def test_regeneration_blocks_unapproved_selection(self):
        args=argparse.Namespace(key=[self.key],budget_usd=2,workers=8,inspection_workers=4,execute=False)
        with self.assertRaises(ValueError):studio.regenerate(args)
    def test_server_token_and_saved_decision(self):
        # Bind an ephemeral port to test real local HTTP without external network access.
        server=ThreadingHTTPServer(('127.0.0.1',0),studio.handler(self.s,0));port=server.server_port;server.RequestHandlerClass=studio.handler(self.s,port)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();self.addCleanup(thread.join,2);self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        base=f'http://127.0.0.1:{port}';self.assertIn(b'Artwork Studio',urllib.request.urlopen(base+'/').read());self.assertEqual(json.load(urllib.request.urlopen(base+'/api/list'))['counts']['candidates'],1)
        def req(token):return urllib.request.Request(base+'/api/save',data=json.dumps({'changes':[self.change()]}).encode(),headers={'Content-Type':'application/json','Origin':base,'X-Studio-Token':token})
        with self.assertRaises(urllib.error.HTTPError) as err:urllib.request.urlopen(req('wrong'))
        self.assertEqual(err.exception.code,403);self.assertFalse(studio.decisions());self.assertEqual(json.load(urllib.request.urlopen(req(self.s.token)))['approved'],1)
        with self.assertRaises(urllib.error.HTTPError):urllib.request.urlopen(base+'/image?key=../../.env')

if __name__=='__main__':
    # Run only Studio-specific tests (baseline production tests are run separately).
    suite=unittest.TestSuite(StudioTests(n) for n in unittest.defaultTestLoader.getTestCaseNames(StudioTests) if n in StudioTests.__dict__)
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
