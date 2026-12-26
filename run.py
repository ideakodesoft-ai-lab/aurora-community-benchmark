#!/usr/bin/env python3
"""Phase 0 community candidate: capture an already running local compatible endpoint."""
import argparse, base64, contextlib, json, signal, sys, time
from pathlib import Path
import pilot
from suite import task
from coat_profile import load_coat, identity

class Deadline(BaseException): pass

def expire(*_): raise Deadline()

def write_json(path, obj):
    with path.open('x',encoding='utf-8') as f:
        json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')

def run(a):
    count=pilot.verify_manifest(pilot.ROOT,a.manifest_sha256)
    metadata=pilot.strict(a.metadata.read_bytes())
    if not isinstance(metadata,dict):raise ValueError('metadata must be an object')
    for k in ('model_revision','quantization','backend','backend_version','chat_template','context_config','hardware','reasoning_config'):
        if not isinstance(metadata.get(k),str) or not metadata[k].strip():raise ValueError('metadata required: '+k+' (use unknown if unknown)')
    if not 1<=a.port<=65535:raise ValueError('port')
    pilot.PORT=a.port
    language={'coated-hu':'hu','coated-en':'en'}.get(a.profile)
    coat=load_coat(language) if language else None
    a.output.mkdir(parents=True,exist_ok=False)
    report={'schema':'aurora-community-candidate-v0.1','scope':'exploratory_unscored','status':'INCOMPLETE','model':a.model,'profile':a.profile,'metadata':metadata,'manifest_sha256':a.manifest_sha256,'verified_manifest_members':count,'coat':identity(language) if language else None,'requested':{'seed':17,'temperature':.3,'top_p':.95,'context':16384,'reasoning_effort':'low','cache_prompt':False,'profile_deadline_s':3600},'input_token_precheck':a.check_input_tokens,'measurement_scope':'client task-loop only; excludes server startup/load/shutdown; not original worker window','telemetry':None,'results':[]}
    started=time.monotonic();current=None
    old=signal.signal(signal.SIGALRM,expire);signal.setitimer(signal.ITIMER_REAL,3600)
    try:
        with (a.output/'events.jsonl').open('x',encoding='utf-8',buffering=1) as events,contextlib.redirect_stdout(events):
            def ask(raw,cap):
                if a.check_input_tokens:
                    n=pilot.http('/v1/chat/completions/input_tokens',raw,timeout=30).get('input_tokens')
                    pilot.need(type(n) is int and 0<n and n+cap<=pilot.CTX,'input/output budget')
                return pilot.http('/v1/chat/completions',raw,timeout=360)
            for name in pilot.TASKS:
                current=name;print('TASK '+name,file=sys.stderr,flush=True);pilot.emit('task_begin',task=name)
                try:
                    row=pilot.run_task(task(name),a.model,ask,a.output/'artifacts'/name,hardware=metadata['hardware'],coat=coat)
                except pilot.StatusError as exc:
                    if not(name.startswith('C') and exc.status in (400,422,501)):raise
                    row={'task':name,'scope':'exploratory_unscored','stop':'native_path_inconclusive','detail':str(exc)}
                except pilot.ToolInfrastructureError as exc:
                    row={'task':name,'scope':'exploratory_unscored','stop':'tool_infra_error','detail':str(exc)}
                except pilot.ProtocolError as exc:
                    if not name.startswith('C'):raise
                    row={'task':name,'scope':'exploratory_unscored','stop':'native_path_inconclusive','detail':str(exc)}
                if 'png_b64' in row:
                    raw=base64.b64decode(row.pop('png_b64'),validate=True)
                    path=a.output/'artifacts'/name/'benchmark_results.png'
                    pilot.need(path.read_bytes()==raw and pilot.sha(raw)==row['png_sha256'],'PNG evidence mismatch')
                    row['png_file']=str(path.relative_to(a.output))
                report['results'].append(row);pilot.emit('task_result',**row);current=None
            report['status']='FULL_PASS_CAPTURED_NOT_SCORED'
    except Deadline:
        report['status']='PROFILE_TIMEOUT';report['interrupted_task']=current
    except (Exception,KeyboardInterrupt) as exc:
        report['status']='INFRA_ERROR' if not isinstance(exc,KeyboardInterrupt) else 'INTERRUPTED';report['interrupted_task']=current;report['detail']=type(exc).__name__+': '+str(exc)[:1024]
    finally:
        signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)
        report['client_elapsed_s']=time.monotonic()-started
        report['events_sha256']=pilot.sha((a.output/'events.jsonl').read_bytes()) if (a.output/'events.jsonl').exists() else None
        write_json(a.output/'summary.json',report)
    print(report['status'],a.output/'summary.json',flush=True)
    return 0 if report['status']=='FULL_PASS_CAPTURED_NOT_SCORED' else 1

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--manifest-sha256',required=True);p.add_argument('--model',required=True,help='Exact response model ID');p.add_argument('--port',type=int,default=8080);p.add_argument('--profile',required=True,choices=('bare','coated-hu','coated-en'));p.add_argument('--metadata',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--check-input-tokens',action='store_true',help='Use llama.cpp-specific input_tokens endpoint');a=p.parse_args();return run(a)
if __name__=='__main__':sys.exit(main())
