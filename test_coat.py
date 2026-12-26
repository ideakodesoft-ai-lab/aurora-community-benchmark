import unittest,copy,contextlib,io,json
import pilot,suite
from coat_profile import apply_coat,load_coat,identity
from test_pilot import answer,call,MODEL
class Coat(unittest.TestCase):
    def test_all_tasks(self):
        c=load_coat()
        for tid in pilot.TASKS:
            t=suite.task(tid);before=copy.deepcopy(t);m=apply_coat(t['messages'],c)
            self.assertEqual(t,before);self.assertEqual(m[0]['role'],'system')
            if t['messages'][0]['role']=='system':
                self.assertEqual(m[1:],t['messages'][1:]);self.assertTrue(m[0]['content'].startswith(c));self.assertTrue(m[0]['content'].endswith(t['messages'][0]['content']))
            else:self.assertEqual(m[1:],t['messages']);self.assertEqual(m[0]['content'],c)
    def test_native_coat_once(self):
        c=load_coat();req=[];replies=iter([answer(calls=[call('read_job',{'job_id':'J-104'})]),answer(json.dumps(suite.load('evaluator/expected.json')['C1']['final']))])
        def ask(raw,cap):req.append(pilot.strict(raw));return next(replies)
        with contextlib.redirect_stdout(io.StringIO()):r=pilot.run_task(suite.task('C1'),MODEL,ask,coat=c)
        self.assertEqual(r['provisional_calendar_rubric']['total'],10)
        self.assertEqual(len(req),2)
        for b in req:self.assertEqual(b['messages'][0]['content'].count(c),1);self.assertEqual(b['seed'],17);self.assertEqual(b['temperature'],.3);self.assertEqual(b['reasoning_effort'],'low')
        self.assertEqual(req[1]['messages'][-1]['role'],'tool')
    def test_identity(self):
        self.assertEqual(len(identity()['files']),4);self.assertEqual(len(identity()['sha256']),64)
