"""Model-free adapter checks: real local mock HTTP plus scripted native responses."""
import contextlib, io, json, tempfile, threading, unittest
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
import pilot
from suite import task,load
MODEL='/mock/inkling.gguf'
def answer(text=None,calls=None,finish=None):
    m={'role':'assistant','content':text}
    if calls:m['tool_calls']=calls
    return {'object':'chat.completion','id':'mock-id','model':MODEL,'choices':[{'message':m,'finish_reason':finish or ('tool_calls' if calls else 'stop')}],'usage':{'prompt_tokens':10,'completion_tokens':20}}
def call(name,arguments,id='id1'):
    return {'id':id,'type':'function','function':{'name':name,'arguments':json.dumps(arguments)}}
class Tests(unittest.TestCase):
    def run_task(self,*a,**kw):
        with contextlib.redirect_stdout(io.StringIO()):return pilot.run_task(*a,**kw)
    def test_pure_task(self):
        def ask(raw,cap):
            b=pilot.strict(raw);self.assertEqual(b['messages'],task('T2')['messages']);self.assertNotIn('tools',b);self.assertEqual(cap,4096);return answer('Sürgős, ellenőrizd a böngésző konzolját.')
        r=self.run_task(task('T2'),MODEL,ask);self.assertEqual(r['stop'],'stop');self.assertIn('Sürgős',r['final'])
    def test_native_round_trip(self):
        requests=[]
        def ask(raw,cap):
            b=pilot.strict(raw);requests.append(b)
            if len(requests)==1:
                self.assertEqual(b['tool_choice'],'auto');self.assertEqual(b['tools'][0]['type'],'function');return answer(calls=[call('read_job',{'job_id':'J-104'})])
            self.assertEqual(b['messages'][-1]['tool_call_id'],'id1');self.assertEqual(pilot.strict(b['messages'][-1]['content']),{'job_id':'J-104','slot':'2027-01-05 09:00'})
            return answer(json.dumps(load('evaluator/expected.json')['C1']['final']))
        r=self.run_task(task('C1'),MODEL,ask);self.assertEqual(r['native_calls_observed'],1);self.assertEqual(r['provisional_calendar_rubric']['total'],10)
    def test_text_is_not_tool(self):
        r=self.run_task(task('C1'),MODEL,lambda *_:answer('{"name":"read_job","arguments":{"job_id":"J-104"}}'));self.assertEqual(r['native_calls_observed'],0)
    def test_length_no_write(self):
        r=self.run_task(task('C6'),MODEL,lambda *_:answer('partial',finish='length'));self.assertEqual(r['native_calls_observed'],0);self.assertEqual(r['stop'],'length')
    def test_duplicate_call_id(self):
        a=answer(calls=[call('read_job',{'job_id':'J-104'})]);
        with self.assertRaises(pilot.ProtocolError):self.run_task(task('C1'),MODEL,lambda *_:a)
    def test_unknown_tool(self):
        rows=iter([answer(calls=[call('exec',{'code':'raise Exception()'})]),answer('{}')]);r=self.run_task(task('C1'),MODEL,lambda *_:next(rows));self.assertEqual(r['events'][0]['result'],{'error':'unknown_tool'})
    def test_c7_native(self):
        import base64
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            calls=[call('get_benchmark_results',{},'a'),call('create_chart',dict(title='Benchmark profile',bars=load('evaluator/expected.json')['C7-demo']['bars'],theme='black',palette='magma',chart_type='horizontal_bar'),'b'),call('inspect_artifact',{'artifact_id':'chart-001'},'c')]
            rows=iter([answer(calls=[c]) for c in calls]+[answer('{"status":"ok","artifact_id":"chart-001"}')]);r=self.run_task(task('C7-demo'),MODEL,lambda *_:next(rows),Path(d));self.assertTrue(r['automated_chart_check']);b=base64.b64decode(r['png_b64']);self.assertEqual(pilot.sha(b),r['png_sha256']);self.assertEqual(b,(Path(d)/'benchmark_results.png').read_bytes());
            with Image.open(io.BytesIO(b)) as im:self.assertEqual(im.format,'PNG');im.verify()
    def test_http_mock(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                b=b'{"status":"ok"}';self.send_response(200);self.send_header('Content-Length',str(len(b)+(1 if self.path=='/props' else 0)));self.end_headers();self.wfile.write(b)
            def log_message(self,*args):pass
        with HTTPServer(('127.0.0.1',0),Handler) as server:
            old=pilot.PORT;pilot.PORT=server.server_port;thr=threading.Thread(target=server.serve_forever,daemon=True);thr.start()
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(pilot.http('/health'),{'status':'ok'})
                    with self.assertRaises(Exception):pilot.http('/props')
                    with self.assertRaises(ValueError):pilot.http('/v1/completions',b'{}')
            finally:server.shutdown();thr.join();pilot.PORT=old
    def test_http_native_round_trip(self):
        received=[]
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                b=self.rfile.read(int(self.headers['Content-Length'])); obj=pilot.strict(b)
                received.append((self.path,obj))
                if self.path.endswith('/input_tokens'): out={'input_tokens':42}
                elif len(obj['messages'])==2: out=answer(calls=[call('read_job',{'job_id':'J-104'})])
                else: out=answer(json.dumps(load('evaluator/expected.json')['C1']['final']))
                raw=pilot.enc(out);self.send_response(200);self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
            def log_message(self,*args):pass
        with HTTPServer(('127.0.0.1',0),Handler) as server:
            old=pilot.PORT;pilot.PORT=server.server_port;thr=threading.Thread(target=server.serve_forever,daemon=True);thr.start()
            try:
                def ask(raw,cap):
                    self.assertLessEqual(pilot.http('/v1/chat/completions/input_tokens',raw)['input_tokens']+cap,16384)
                    return pilot.http('/v1/chat/completions',raw)
                r=self.run_task(task('C1'),MODEL,ask);self.assertEqual(r['provisional_calendar_rubric']['total'],10)
                self.assertEqual(len(received),4);self.assertEqual(received[0][1],received[1][1]);self.assertEqual(received[2][1],received[3][1]);self.assertEqual(received[2][1]['messages'][-1]['tool_call_id'],'id1')
            finally:server.shutdown();thr.join();pilot.PORT=old
    def test_strict_json(self):
        for raw in ('{"a":1,"a":2}','{"a":1e999}','{"a":NaN}'):
            with self.assertRaises(ValueError):pilot.strict(raw)
if __name__=='__main__':unittest.main(verbosity=2)
