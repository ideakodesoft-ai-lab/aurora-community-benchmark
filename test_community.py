import json, tempfile, unittest, threading, contextlib, io
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler, HTTPServer
import pilot, run
from suite import load
from coat_profile import identity

class Community(unittest.TestCase):
    def test_coat_pinned(self):
        self.assertEqual(identity()['sha256'],'9622768c672695369a910441e7a91b268a94559eaf0e88f5d574bc3d31026033')
    def test_fixture_registry_pinned(self):
        self.assertEqual(pilot.sha((pilot.ROOT/'tasks.json').read_bytes()),'a888cf6f4a9f1131f03dcb93f2906fd9dbef6f7381b5405cb9a1f2997f4786a1')
    def test_mock_capture(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                req=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                data=pilot.enc({'object':'chat.completion','id':'mock','model':req['model'],'choices':[{'message':{'role':'assistant','content':'mock'},'finish_reason':'stop'}]})
                self.send_response(200);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
            def log_message(self,*a):pass
        with tempfile.TemporaryDirectory() as d, HTTPServer(('127.0.0.1',0),Handler) as server:
            th=threading.Thread(target=server.serve_forever,daemon=True);th.start()
            try:
                p=Path(d); meta=p/'metadata.json';meta.write_bytes((pilot.ROOT/'metadata.example.json').read_bytes())
                a=SimpleNamespace(manifest_sha256=pilot.sha((pilot.ROOT/'SHA256SUMS').read_bytes()),metadata=meta,port=server.server_port,profile='bare',model='mock',output=p/'run',check_input_tokens=False)
                with contextlib.redirect_stderr(io.StringIO()),contextlib.redirect_stdout(io.StringIO()): self.assertEqual(run.run(a),0)
                r=json.loads((a.output/'summary.json').read_text());self.assertEqual([x['task'] for x in r['results']],list(pilot.TASKS));self.assertEqual(r['events_sha256'],pilot.sha((a.output/'events.jsonl').read_bytes()));self.assertIsNone(r['telemetry']);self.assertEqual(r['status'],'FULL_PASS_CAPTURED_NOT_SCORED')
            finally:server.shutdown();th.join()
    def test_deadline_partial(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); meta=p/'metadata.json';meta.write_bytes((pilot.ROOT/'metadata.example.json').read_bytes())
            a=SimpleNamespace(manifest_sha256=pilot.sha((pilot.ROOT/'SHA256SUMS').read_bytes()),metadata=meta,port=8080,profile='coated-hu',model='mock',output=p/'run',check_input_tokens=False)
            with patch('pilot.run_task',side_effect=run.Deadline),contextlib.redirect_stderr(io.StringIO()),contextlib.redirect_stdout(io.StringIO()): self.assertEqual(run.run(a),1)
            r=json.loads((a.output/'summary.json').read_text());self.assertEqual(r['status'],'PROFILE_TIMEOUT');self.assertEqual(r['interrupted_task'],'T1');self.assertEqual(r['results'],[])
