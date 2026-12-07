"""Offline worker, budget, resume and inspection regression tests."""
import argparse, csv, io, json, os, threading, time, unittest, tempfile
from pathlib import Path
from unittest.mock import patch
import art_workers as w
import produce_art as a
from test_art_production import ProductionTests

class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
    def args(self, **kw):
        d=dict(workers=8,budget_usd=30.,image_reserve=.10,inspection_reserve=.03,model=a.MODEL,vision_model=w.VISION_MODEL)
        d.update(kw);return argparse.Namespace(**d)
    def task(self,n):return [('generate',str(i),{}) for i in range(n)]
    def test_eight_simultaneous_workers(self):
        barrier=threading.Barrier(8,timeout=5);active=0;peak=0;lock=threading.Lock()
        def work(*args):
            nonlocal active,peak
            with lock:active+=1;peak=max(peak,active)
            barrier.wait()
            with lock:active-=1
            return {'usage':{'input_tokens':100,'output_tokens':1000}}
        self.assertEqual(w.run(self.task(8),self.args(),self.root,a.atomic,work),0)
        self.assertEqual(peak,8);self.assertEqual(len(w.attempts(self.root)),8)
    def test_independent_lanes_16_plus_8(self):
        barrier=threading.Barrier(24,timeout=5);active={'generate':0,'inspect':0};peak=dict(active);lock=threading.Lock()
        def work(kind,*args):
            with lock:active[kind]+=1;peak[kind]=max(peak[kind],active[kind])
            barrier.wait()
            with lock:active[kind]-=1
            return {}
        tasks=self.task(16)+[('inspect',str(i),{}) for i in range(8)]
        self.assertEqual(w.run(tasks,self.args(workers=16,inspection_workers=8),self.root,a.atomic,work),0)
        self.assertEqual(peak,{'generate':16,'inspect':8});self.assertEqual(len(w.attempts(self.root)),24)
    def test_generation_continues_while_inspection_blocked(self):
        review_started=threading.Event();last_image=threading.Event()
        def work(kind,k,j):
            if kind=='inspect' and k=='0':
                review_started.set();self.assertTrue(last_image.wait(5))
            if kind=='generate' and k=='1':
                self.assertTrue(review_started.wait(5));last_image.set()
            return {}
        def follow(kind,k,j):
            if kind=='generate':return ('inspect',k,j)
        self.assertEqual(w.run(self.task(2),self.args(workers=1,inspection_workers=1),self.root,a.atomic,work,follow,auto_inspect=True),0)
        self.assertEqual(len(w.attempts(self.root)),4)
    def test_mixed_lanes_share_budget(self):
        tasks=self.task(16)+[('inspect',str(i),{}) for i in range(8)]
        w.run(tasks,self.args(workers=16,inspection_workers=8,budget_usd=.31),self.root,a.atomic,lambda *a:{})
        records=w.attempts(self.root)
        self.assertLessEqual(sum(r['reserved_usd'] for r in records),.31)
        self.assertLess(len(records),24)
    def test_fixed_total_includes_followup_inspections(self):
        import contextlib
        out=io.StringIO()
        def follow(kind,k,j):
            if kind=='generate':return ('inspect',k,j)
        with contextlib.redirect_stdout(out):
            w.run(self.task(3),self.args(workers=2,inspection_workers=2),self.root,a.atomic,lambda *a:{},follow,auto_inspect=True)
        self.assertIn('Images 3/3 | inspections 3/3',out.getvalue())
    def test_worker_range(self):
        self.assertEqual(a.settings(self.args(workers=32,inspection_workers=16)).workers,32)
        for args in (self.args(workers=33),self.args(inspection_workers=17)):
            with self.assertRaises(ValueError):a.settings(args)
    def test_budget_reserves_in_flight_requests(self):
        calls=[]
        def work(*args):calls.append(args);return {} # no usage -> reserve retained
        w.run(self.task(9),self.args(budget_usd=.31),self.root,a.atomic,work)
        self.assertEqual(len(calls),3)
    def test_timeout_not_retried_and_persistent_hold(self):
        def work(*args):raise TimeoutError()
        self.assertEqual(w.run(self.task(4),self.args(workers=1),self.root,a.atomic,work),1)
        self.assertEqual(w.unresolved(self.root),{('generate','0')})
    def test_cost_calculation(self):
        self.assertAlmostEqual(w.estimate({'input_tokens':100,'input_tokens_details':{'text_tokens':100,'image_tokens':0},'output_tokens':1400},a.MODEL,'generate'),.0425)
        self.assertAlmostEqual(w.estimate({'input_tokens':4000,'output_tokens':100},w.VISION_MODEL,'inspect'),.00345)
        self.assertIsNone(w.estimate({},a.MODEL,'generate'))
    def test_inspection_request_schema(self):
        from unittest.mock import MagicMock
        result={'verdict':'PASS','slots':['lizard'],'notes':'clear'}
        response=MagicMock();response.headers={};response.read.return_value=json.dumps({'status':'completed','usage':{'input_tokens':4000,'output_tokens':100},'output':[{'content':[{'type':'output_text','text':json.dumps(result)}]}]}).encode()
        with patch.object(w.urllib.request,'urlopen') as api:
            api.return_value.__enter__.return_value=response
            out,meta=w.inspect_image(b'fake',{'prompt':'one lizard'},w.VISION_MODEL,'fake')
            body=json.loads(api.call_args.args[0].data)
            self.assertEqual(out,result);self.assertFalse(body['store']);self.assertEqual(body['text']['format']['type'],'json_schema')
    def test_sigint_drains_active_calls(self):
        import signal
        calls=[]
        def work(*args):
            calls.append(args)
            os.kill(os.getpid(),signal.SIGINT)
            time.sleep(.02)
            return {}
        self.assertEqual(w.run(self.task(4),self.args(workers=1),self.root,a.atomic,work),0)
        self.assertEqual(len(calls),1)
        self.assertEqual(w.attempts(self.root)[0]['state'],'done')
    def test_http_429_pauses(self):
        import urllib.error
        def work(*args):raise urllib.error.HTTPError('https://api.openai.com',429,'rate limited',{},None)
        self.assertEqual(w.run(self.task(4),self.args(workers=1),self.root,a.atomic,work),1)
        self.assertEqual(w.attempts(self.root)[0]['http_status'],429)
        self.assertEqual(len(w.attempts(self.root)),1)
    def throttled(self,code='rate_limit_exceeded',typ='rate_limit_error',headers=None):
        import urllib.error
        return urllib.error.HTTPError('https://api.openai.com',429,'test',headers or {},io.BytesIO(json.dumps({'error':{'code':code,'type':typ}}).encode()))
    def test_classifies_rate_limit_and_retry_after(self):
        info,retry,delay=w.classify_error(self.throttled('slow_down',headers={'Retry-After':'27'}))
        self.assertTrue(retry);self.assertEqual(delay,27);self.assertEqual(info['api_code'],'slow_down')
    def test_adaptive_retry_only_explicit_temporary_error(self):
        calls=[]
        def work(kind,k,j):
            calls.append(k)
            if len(calls)==1:raise self.throttled()
            return {}
        with patch.object(w,'cooldown_seconds',return_value=0):
            self.assertEqual(w.run(self.task(2),self.args(workers=1,adaptive=True,image_rpm=60000,inspection_rpm=60000),self.root,a.atomic,work),0)
        self.assertEqual(calls,['0','0','1']);self.assertFalse(w.unresolved(self.root));self.assertIn('throttled',{r['state'] for r in w.attempts(self.root)})
    def test_adaptive_quota_stops_without_retry(self):
        def work(*args):raise self.throttled('credit_balance_exhausted','insufficient_quota')
        self.assertEqual(w.run(self.task(2),self.args(workers=1,adaptive=True),self.root,a.atomic,work),1)
        self.assertEqual(len(w.attempts(self.root)),1);self.assertEqual(w.unresolved(self.root),{('generate','0')})
    def test_adaptive_unknown_429_is_held(self):
        def work(*args):raise self.throttled(None,None)
        self.assertEqual(w.run(self.task(2),self.args(workers=1,adaptive=True),self.root,a.atomic,work),1)
        self.assertEqual(len(w.attempts(self.root)),1)
    def test_adaptive_retry_budget_stays_reserved(self):
        def work(*args):raise self.throttled()
        with patch.object(w,'cooldown_seconds',return_value=0):
            w.run(self.task(2),self.args(workers=1,adaptive=True,budget_usd=.15,image_rpm=60000,inspection_rpm=60000),self.root,a.atomic,work)
        self.assertEqual(len(w.attempts(self.root)),1)
    def test_adaptive_retry_is_bounded(self):
        def work(*args):raise self.throttled()
        with patch.object(w,'cooldown_seconds',return_value=0):
            self.assertEqual(w.run(self.task(1),self.args(workers=1,adaptive=True,image_rpm=60000,inspection_rpm=60000),self.root,a.atomic,work),1)
        self.assertEqual(len(w.attempts(self.root)),4);self.assertEqual(w.unresolved(self.root),{('generate','0')})
    def test_adaptive_long_cooldown_does_not_retry(self):
        def work(*args):raise self.throttled(headers={'Retry-After':'3600'})
        self.assertEqual(w.run(self.task(1),self.args(workers=1,adaptive=True),self.root,a.atomic,work),1)
        self.assertEqual(len(w.attempts(self.root)),1)
    def test_workspace_lock(self):
        with w.workspace_lock(self.root):
            with self.assertRaises(ValueError):
                with w.workspace_lock(self.root):pass

class IntegrationTests(ProductionTests):
    # Inherited baseline tests run once more when invoked directly; extra cases below.
    def test_automatic_inspection_is_not_approval(self):
        args=self.args(True);args.no_inspect=False
        data=self.fake_image()
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake'}),patch.object(a,'api_image',return_value=(data,{'usage':{'input_tokens':100,'output_tokens':1000},'model':a.MODEL})),patch.object(w,'inspect_image',return_value=({'verdict':'PASS','slots':['dragon'],'notes':'wrong species'},{'usage':{'input_tokens':100,'output_tokens':100}})) as vision:
            a.generate(args);self.assertEqual(vision.call_count,1)
        self.assertEqual(a.inspection(self.key,self.job)['verdict'],'REVIEW');self.assertNotIn(self.key,a.registry())
        a.review();self.assertIn('AI review:',(a.STAGING/'review.html').read_text())
        with (a.STAGING/'review.csv').open() as f:self.assertEqual(next(csv.DictReader(f))['decision'],'')
    def test_existing_candidate_inspected_without_regeneration(self):
        data=self.fake_image()
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake'}),patch.object(a,'api_image',return_value=(data,{'request_id':'old'})) as gen:
            a.generate(self.args(True));self.assertEqual(gen.call_count,1)
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake'}),patch.object(w,'inspect_image',return_value=({'verdict':'PASS','slots':['lizard'],'notes':'ok'},{})) as vision,patch.object(a,'api_image') as gen:
            a.inspect_candidates(self.args(True));a.inspect_candidates(self.args(True));self.assertEqual(vision.call_count,1);gen.assert_not_called()
        self.assertNotIn(self.key,a.registry())
    def test_uncertain_generation_requires_explicit_retry(self):
        args=self.args(True)
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake'}),patch.object(a,'api_image',side_effect=TimeoutError()) as gen:
            with self.assertRaises(ValueError):a.generate(args)
            a.generate(args);self.assertEqual(gen.call_count,1)
        args.retry_uncertain=True
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake'}),patch.object(a,'api_image',return_value=(self.fake_image(),{})) as gen:
            a.generate(args);self.assertEqual(gen.call_count,1)
        self.assertTrue(a.valid_candidate(self.key,self.job))
    def test_active_priority(self):
        pairs=[('forest/dragon',{'active':False,'slots':['dragon']}),('crossing-bridge/giant',{'active':True,'slots':['giant']})]
        self.assertEqual(sorted(pairs,key=a.priority)[0][0],'crossing-bridge/giant')

if __name__=='__main__':
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(WorkerTests),unittest.defaultTestLoader.loadTestsFromTestCase(IntegrationTests)])
    result=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not result.wasSuccessful())
