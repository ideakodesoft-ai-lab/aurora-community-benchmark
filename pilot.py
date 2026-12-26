"""Portable subset of original pilot.py. No server launch or original r4 qualification."""
import base64, hashlib, json, re, sys, time
from pathlib import Path, PurePosixPath
import http.client as http_client
ROOT=Path(__file__).resolve().parent
PORT=18081; CTX=16384; TASKS=tuple(f'T{i}' for i in range(1,7))+tuple(f'C{i}' for i in range(1,7))+tuple(f'P{i}' for i in range(1,6))+('C7-demo',)
LIMIT=2*1024*1024
GETS={'/health','/props','/slots','/v1/models'}; POSTS={'/v1/chat/completions/input_tokens','/v1/chat/completions'}
def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def enc(obj): return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii')
def emit(kind,**row): print(enc(dict(kind=kind,at_ns=time.monotonic_ns(),**row)).decode(),flush=True)
def log(msg): print(msg,file=sys.stderr,flush=True)
def strict(raw):
    def pairs(xs):
        d={}
        for k,v in xs:
            need(k not in d,'duplicate key');d[k]=v
        return d
    def no(s): raise ValueError('nonfinite JSON')
    import math
    def fl(s):
        v=float(s);need(math.isfinite(v),'nonfinite JSON');return v
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=no,parse_float=fl)
def verify_manifest(root,expected=None):
    # Verify the listed distribution files; working-tree metadata and external outputs are not part of this manifest.
    raw=(root/'SHA256SUMS').read_bytes()
    if expected is not None: need(type(expected) is str and re.fullmatch('[a-f0-9]{64}',expected) is not None and sha(raw)==expected,'manifest digest')
    seen=set()
    for line in raw.decode('ascii').splitlines():
        h,name=line.split('  ',1);p=PurePosixPath(name)
        need(re.fullmatch('[a-f0-9]{64}',h) and not p.is_absolute() and '..' not in p.parts and name not in seen and name!='SHA256SUMS','manifest path')
        f=root/name
        need(f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(root.resolve()) and sha(f.read_bytes())==h,'member mismatch: '+name);seen.add(name)
    need(bool(seen),'empty manifest');return len(seen)
class StatusError(ValueError):
    def __init__(self,status,raw,path=None): super().__init__('HTTP '+str(status)+((' '+path) if path else ''));self.status=status;self.raw=raw;self.path=path
class ProtocolError(ValueError): pass
class ToolInfrastructureError(RuntimeError): pass

def http(path,body=None,timeout=10):
    from http_framing import frame_length
    need((body is None and path in GETS) or (type(body) is bytes and 0<len(body)<=LIMIT and path in POSTS),'route/body denied')
    headers={'Content-Type':'application/json','Connection':'close','Accept-Encoding':'identity'}
    emit('http_begin',path=path,method='GET' if body is None else 'POST',request=None if body is None else body.decode('ascii'),headers=headers,timeout_s=timeout)
    c=http_client.HTTPConnection('127.0.0.1',PORT,timeout=timeout);raw=b'';status=None;hs=[];err=None
    try:
        c.request('GET' if body is None else 'POST',path,body=body,headers=headers)
        r=c.getresponse();status=r.status;hs=[list(x) for x in r.getheaders()];n=frame_length(hs)
        try: raw=r.read(n)
        except http_client.IncompleteRead as e: raw=e.partial;raise
        need(len(raw)==n,'truncated body')
        if status!=200: raise StatusError(status,raw,path)
        return strict(raw)
    except BaseException as e:
        err=type(e).__name__+': '+str(e)[:1024];raise
    finally:
        c.close();emit('http_end',path=path,status=status,headers=hs,response_b64=base64.b64encode(raw).decode(),response_sha256=sha(raw),error=err)

def request_body(t,messages,model):
    obj=dict(model=model,messages=messages,max_tokens=t['max_tokens'],temperature=.3,top_p=.95,seed=17,reasoning_effort='low',stream=False,cache_prompt=False)
    if t['tools']:
        obj['tools']=[dict(type='function',function=x) for x in t['tools']];obj['tool_choice']='auto'
    return enc(obj)
def parse_completion(resp,model):
    if not isinstance(resp,dict) or resp.get('model')!=model or resp.get('object')!='chat.completion' or not isinstance(resp.get('id'),str):raise ProtocolError('completion envelope/model')
    choices=resp.get('choices')
    if type(choices) is not list or len(choices)!=1:raise ProtocolError('completion choices')
    ch=choices[0]
    if type(ch) is not dict:raise ProtocolError('completion choice type')
    m=ch.get('message');finish=ch.get('finish_reason')
    if type(m) is not dict or m.get('role')!='assistant' or finish not in ('stop','length','tool_calls'):raise ProtocolError('completion message')
    text=m.get('content');calls=m.get('tool_calls')
    if calls is None:calls=[]
    if text is not None and type(text) is not str:raise ProtocolError('content type')
    if type(calls) is not list or (calls and finish!='tool_calls') or (not calls and finish=='tool_calls'):raise ProtocolError('native call/finish mismatch')
    if m.get('function_call'):raise ProtocolError('legacy function call not supported')
    return m,finish,text or '',calls

def run_task(t,model,ask,output=None,hardware=None,coat=None):
    """Only structured native calls are dispatched. No text parsing as calls."""
    from suite import Session
    from coat_profile import apply_coat
    msgs=apply_coat(t['messages'],coat);s=Session(t['id'],output,hardware=hardware) if t['tools'] else None
    started=time.monotonic_ns();seen=set();usage=[];final=None;stop=None
    for turn in range(1,5 if s else 2):
        raw=request_body(t,msgs,model);resp=ask(raw,t['max_tokens']);m,finish,text,calls=parse_completion(resp,model)
        usage.append(dict(usage=resp.get('usage'),timings=resp.get('timings'),finish_reason=finish))
        if not s:
            if calls:raise ProtocolError('unexpected tools on no-tool task')
            final=text;stop=finish;break
        if finish=='length':
            s.step([],text);s.stop='length';final=text;stop='length';break
        if not calls:
            s.step([],text);final=text;stop='final';break
        normalized=[];ids=[]
        for call in calls:
            if type(call) is not dict or call.get('type')!='function' or type(call.get('id')) is not str or not call['id'] or call['id'] in seen:raise ProtocolError('invalid native call ID/type')
            f=call.get('function')
            if type(f) is not dict or type(f.get('name')) is not str or type(f.get('arguments')) is not str:raise ProtocolError('invalid native function envelope')
            seen.add(call['id']);ids.append(call['id'])
            try:a=strict(f['arguments'])
            except (ValueError,TypeError):a=None
            normalized.append({'name':f['name'],'arguments':a})
        try: results=s.step(normalized,text)
        except Exception as e:
            emit('tool_dispatch_error',task=t['id'],turn=turn,call_ids=ids,calls=normalized,detail=type(e).__name__+': '+str(e)[:1024])
            raise ToolInfrastructureError('fixture or renderer failure') from e
        emit('tool_batch',task=t['id'],turn=turn,call_ids=ids,calls=normalized,results=results)
        if s.done:stop=s.stop;break
        msgs.append(dict(role='assistant',content=m.get('content'),tool_calls=calls))
        for cid,c,r in zip(ids,normalized,results):msgs.append(dict(role='tool',tool_call_id=cid,name=c['name'],content=enc(r).decode()))
    out=dict(task=t['id'],stop=stop,final=final,usage=usage,elapsed_ns=time.monotonic_ns()-started,scope='exploratory_unscored')
    if s:
        out['events']=s.events
        out['native_calls_observed']=len(s.events)
        out['native_path_status']='STRUCTURED_CALLS_OBSERVED' if s.events else ('NO_CALLS_OBSERVED' if t['id'] in ('C2','C5') else 'NOT_ESTABLISHED')
        if t['id']=='C7-demo':
            out['automated_chart_check']=s.check_chart()
            if s.artifact:
                b=s.artifact.read_bytes();need(len(b)<=LIMIT,'PNG too large');out['png_sha256']=sha(b);out['png_b64']=base64.b64encode(b).decode()
        else:out['provisional_calendar_rubric']=s.score_calendar()
        out['call_counts']={k:sum(e[k] for e in s.events) for k in ('forwarded','successful','state_changed')}
        out['call_counts']['requested']=s.requested
    return out

