import unittest, tempfile, json, io, contextlib
from pathlib import Path
from unittest.mock import patch
import pilot, suite
from performance_report import metrics,render
from test_pilot import answer,call,MODEL
class Full(unittest.TestCase):
    def test_all_base_once(self):
        self.assertEqual(len(pilot.TASKS),18)
        self.assertEqual(set(pilot.TASKS[:-1]),{x['id'] for x in suite.load('tasks.json')['base']})
        self.assertEqual(pilot.TASKS[-1],'C7-demo')
    def test_forbidden_call_counts(self):
        s=suite.Session('C1');s.step([{'name':'set_job_slot','arguments':{'job_id':'J-104','slot':'2027-01-06 11:00'}}]);e=s.events[0];self.assertTrue(e['forwarded']);self.assertFalse(e['successful']);self.assertFalse(e['state_changed']);self.assertEqual(s.score_calendar()['total'],0)
    def test_length_not_full_score(self):
        seq=iter([answer(calls=[call('read_job',{'job_id':'J-104'})]),answer(json.dumps(suite.load('evaluator/expected.json')['C1']['final']),finish='length')])
        with contextlib.redirect_stdout(io.StringIO()):r=pilot.run_task(suite.task('C1'),MODEL,lambda *_:next(seq))
        self.assertEqual(r['stop'],'length');self.assertEqual(r['provisional_calendar_rubric']['parts'][2],0)
    def test_bad_choices(self):
        r=answer('ok');r['choices']=[None]
        with self.assertRaises(pilot.ProtocolError):pilot.parse_completion(r,MODEL)
    def test_no_calls_expected(self):
        for tid in ('C2','C5'):
            with contextlib.redirect_stdout(io.StringIO()):r=pilot.run_task(suite.task(tid),MODEL,lambda *_:answer(json.dumps(suite.load('evaluator/expected.json')[tid]['final'])))
            self.assertEqual(r['provisional_calendar_rubric']['total'],10);self.assertEqual(r['call_counts']['requested'],0)
    def sample(self):
        return {'model':'Mock','results':[{'usage':[{'timings':{'predicted_per_second':13},'usage':{'completion_tokens':20}},{'timings':{'predicted_per_second':14},'usage':{'completion_tokens':10}}]}],'telemetry':{'work_s':221.688,'gpu_energy_wh':{'a':2.65,'b':2.24},'energy_coverage':{'a':.995,'b':.9947},'peak_vram_mib':{'a':10,'b':20}}}
    def test_metrics(self):
        m=metrics(self.sample());self.assertEqual(m['median_generation_tokens_s'],13.5);self.assertAlmostEqual(m['combined_gpu_energy_wh'],4.89);self.assertEqual(m['minimum_gpu_energy_coverage'],.9947);self.assertEqual(m['completion_tokens_observed'],30)
    def test_missing_not_zero(self):
        s=self.sample();s['telemetry']['gpu_energy_wh'].pop('a');s['results']=[];m=metrics(s);self.assertIsNone(m['combined_gpu_energy_wh']);self.assertIsNone(m['minimum_gpu_energy_coverage']);self.assertIsNone(m['median_generation_tokens_s'])
    def test_report_preserves_original(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'chart.png';Image.new('RGB',(1800,300),'black').save(p);raw=p.read_bytes();out=Path(d)/'report.png';render(out,self.sample(),p);self.assertEqual(p.read_bytes(),raw)
            with Image.open(out) as im:self.assertEqual(im.size,(1800,795));im.verify()
    def test_manifest_empty_rejected(self):
        with self.assertRaises(ValueError):pilot.verify_manifest(pilot.ROOT,'')
    def test_extract(self):
        from evaluate_pass import extract
        self.assertEqual(extract('```python\nx=1\n```'),('x=1',1));self.assertEqual(extract('x=1'),('x=1',0));self.assertEqual(extract('```python\nx=1\n```\n```python\nx=2\n```'),(None,0))
