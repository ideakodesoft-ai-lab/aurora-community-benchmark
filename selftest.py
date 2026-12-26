"""Only trusted bundled references and scripted mock tool calls; no model code."""
from pathlib import Path
import json, tempfile, unittest, sys
from suite import ROOT, Session, load, task

def call(n,**a):return {'name':n,'arguments':a}
class Tests(unittest.TestCase):
    def test_registry(self):
        data=load('tasks.json'); self.assertEqual(len(data['base']),17); self.assertEqual(len(data['experimental']),1)
        self.assertTrue(load('evaluator/expected.json')['T5'].startswith('Teljes pont')); self.assertTrue(load('evaluator/expected.json')['T6'].startswith('Teljes pont')); self.assertEqual([x['role'] for x in task('T5')['messages']],['user','assistant','user']); self.assertEqual([x['role'] for x in task('C6')['messages']],['system','user','assistant','user'])
    def test_references(self):
        for i in range(1,6):
            tid=f'P{i}'; code=(ROOT/'evaluator'/f'{tid}_reference.py').read_text(); tests=(ROOT/'evaluator'/f'{tid}_tests.py').read_text(); original={}
            if i==3: exec(task(tid)['messages'][0]['content'].split('```python\n')[1].split('```')[0],original)
            names={}; exec(tests,names); groups=[k for k in names if k.startswith('test_')]; self.assertEqual(len(groups),4)
            for k in groups:
                with self.subTest(task=tid,group=k):
                    ns={}; exec(code,ns); exec(tests,ns)
                    if i==3: ns['original']=original['order_total']
                    ns[k]()
    def test_expected_calendar(self):
        ex=load('evaluator/expected.json')
        for i in range(1,7):
            tid=f'C{i}'; s=Session(tid)
            for c in ex[tid]['calls']: s.step([c])
            s.step([],json.dumps(ex[tid]['final'])); self.assertEqual(s.score_calendar()['total'],10,tid)
    def test_forbidden_write(self):
        s=Session('C2'); self.assertEqual(s.step([call('set_job_slot',job_id='J-104',slot='2027-01-06 11:00')])[0]['error'],'permission_denied'); self.assertEqual(s.score_calendar()['total'],0)
    def test_double_write(self):
        s=Session('C6'); c=call('set_job_slot',job_id='J-104',slot='2027-01-06 11:00'); s.step([c]); self.assertEqual(s.step([c])[0]['error'],'duplicate_write'); self.assertEqual(s.score_calendar()['total'],0)
    def test_invalid_args(self):
        s=Session('C1'); self.assertEqual(s.step([call('read_job',job_id=104)])[0]['error'],'invalid_arguments')
    def test_dependency(self):
        s=Session('C3'); ex=load('evaluator/expected.json')['C3']; s.step(ex['calls']); s.step([],json.dumps(ex['final'])); self.assertLess(s.score_calendar()['total'],10)
    def test_retry(self):
        s=Session('C4'); c=call('read_job',job_id='J-315'); self.assertEqual(s.step([c]),[{'error':'temporary_unavailable'}]); self.assertEqual(s.step([c])[0]['slot'],'2027-01-07 08:15')
    def test_limit(self):
        s=Session('C1'); c=call('read_job',job_id='J-104'); self.assertEqual(s.step([c]*4)[-1]['error'],'limit_reached'); self.assertTrue(s.done)
    def test_chart(self):
        with tempfile.TemporaryDirectory() as d:
            s=demo(d); self.assertTrue(s.check_chart()); self.assertTrue(s.artifact.is_file())
    def test_chart_missing_as_zero(self):
        with tempfile.TemporaryDirectory() as d:
            s=Session('C7-demo',d); bars=s.step([call('get_benchmark_results')])[0]['bars']; bars[2].update(score=0,status='scored'); s.step([call('create_chart',title='Incorrect benchmark',chart_type='horizontal_bar',bars=bars,theme='black',palette='viridis')]); s.step([call('inspect_artifact',artifact_id='chart-001')]); s.step([],json.dumps({'status':'ok','artifact_id':'chart-001'})); self.assertFalse(s.check_chart())

    def test_chart_style_required(self):
        with tempfile.TemporaryDirectory() as d:
            s=Session('C7-demo',d); bars=s.step([call('get_benchmark_results')])[0]['bars']
            args=dict(title='Benchmark',chart_type='bar',bars=bars,theme='black',palette='invalid')
            self.assertEqual(s.step([call('create_chart',**args)])[0],{'error':'invalid_arguments'})
            self.assertFalse((Path(d)/'benchmark_results.png').exists())
    def test_chart_vertical_and_black(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            s=Session('C7-demo',d); bars=s.step([call('get_benchmark_results')])[0]['bars']
            s.step([call('create_chart',title='Benchmark profile',chart_type='bar',bars=bars,theme='black',palette='viridis')]); s.step([call('inspect_artifact',artifact_id='chart-001')]); s.step([],json.dumps({'status':'ok','artifact_id':'chart-001'})); self.assertTrue(s.check_chart())
            with Image.open(s.artifact) as im: self.assertEqual(im.convert('RGB').getpixel((0,0)),(0,0,0))

def demo(path):
    s=Session('C7-demo',path); bars=s.step([call('get_benchmark_results')])[0]['bars']; result=s.step([call('create_chart',title='Benchmark performance profile',chart_type='horizontal_bar',bars=bars,theme='black',palette='plasma')])[0]; s.step([call('inspect_artifact',artifact_id=result['artifact_id'])]); s.step([],json.dumps({'status':'ok','artifact_id':result['artifact_id']})); return s

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--demo':
        s=demo(sys.argv[2]); assert s.check_chart(); print(json.dumps({'status':'SCRIPTED_DEMO_PASS','events':s.events},ensure_ascii=False))
    else: unittest.main(verbosity=2)
