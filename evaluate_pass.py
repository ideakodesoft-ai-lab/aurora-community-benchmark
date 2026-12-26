"""Optional functional evaluation after a completed exploratory pass; fail closed on sandbox failure."""
import argparse, ast, hashlib, json, os, re, resource, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PY=Path('/usr/bin/python3.12')
LIB=Path('/usr/lib/python3.12')
ARCH=Path('/usr/lib/x86_64-linux-gnu')
LOADER=Path('/lib64/ld-linux-x86-64.so.2')


def extract(text):
    if not isinstance(text,str) or not text.strip():return None,0
    # Do not choose among several alternative blocks.
    pattern=r'```(?:python|py)?[ \t]*\r?\n(.*?)\r?\n```'
    matches=list(re.finditer(pattern,text,re.S|re.I))
    if len(matches)==1 and text.count('```')==2:
        m=matches[0]; return m.group(1),int(re.fullmatch(r'```python[ \t]*\r?\n.*?\r?\n```',text.strip(),re.S) is not None)
    if not matches and '```' not in text:
        try:ast.parse(text);return text,0
        except (SyntaxError,ValueError):pass
    return None,0


def limits():
    resource.setrlimit(resource.RLIMIT_CPU,(8,9))
    resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))
    resource.setrlimit(resource.RLIMIT_FSIZE,(65536,65536))
    resource.setrlimit(resource.RLIMIT_NOFILE,(64,64))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))


def command(case,group):
    # Only system interpreter/libraries and the three staged test inputs are mounted.
    # No host root, home, /mnt, /proc, /sys, GPU devices, credentials or sockets.
    if sys.platform!='linux' or os.geteuid()==0 or not shutil.which('bwrap') or not all(p.exists() for p in (PY,LIB,ARCH,LOADER)):
        raise RuntimeError('Ubuntu nonroot Python 3.12/bwrap prerequisites absent')
    return [shutil.which('bwrap'),'--unshare-all','--unshare-user','--disable-userns','--die-with-parent','--new-session','--cap-drop','ALL',
            '--clearenv','--setenv','PATH','/usr/bin','--setenv','LANG','C.UTF-8','--setenv','HOME','/nonexistent',
            '--dir','/usr/bin','--ro-bind',str(PY.resolve()),str(PY),'--dir','/usr/lib','--ro-bind',str(LIB),str(LIB),
            '--ro-bind',str(ARCH),str(ARCH),'--symlink','/usr/lib','/lib','--dir','/lib64','--ro-bind',str(LOADER.resolve()),str(LOADER),
            '--ro-bind',str(case),'/case','--dir','/tmp','--chdir','/case','--remount-ro','/',
            '--',str(PY),'-I','-B','-S','/case/worker.py',group]


def groups(tid):
    text=(ROOT/'evaluator'/f'{tid}_tests.py').read_text()
    return [n.name for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')]


def run_group(tid,source,group):
    from suite import task
    with tempfile.TemporaryDirectory(prefix='aurora-py-case-') as td:
        d=Path(td);case=d/'case';case.mkdir()
        (case/'candidate.py').write_text(source,encoding='utf-8');shutil.copyfile(ROOT/'python_group_worker.py',case/'worker.py');shutil.copyfile(ROOT/'evaluator'/f'{tid}_tests.py',case/'tests.py')
        if tid=='P3':(case/'original.py').write_text(task(tid)['messages'][0]['content'].split('```python\n')[1].split('```')[0])
        cmd=command(case,group)
        with (d/'out').open('w+b') as out:
            try:
                r=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=out,stderr=out,timeout=10,preexec_fn=limits,check=False)
                out.seek(0);log=out.read(65536).decode('utf-8','replace')
            except subprocess.TimeoutExpired:return {'group':group,'status':'timeout'}
        if r.returncode==0 and log.splitlines()[-1:]==['AURORA_GROUP_PASS']:status='pass'
        elif log.startswith('bwrap:'):status='infra_error'
        else:status='fail'
        return {'group':group,'status':status,'exit_code':r.returncode,'log':log[-2000:]}


def preflight():
    # Validate actual target sandbox with trusted references before any candidate code.
    for i in range(1,6):
        tid=f'P{i}';source=(ROOT/'evaluator'/f'{tid}_reference.py').read_text()
        for g in groups(tid):
            r=run_group(tid,source,g)
            if r['status']!='pass':raise RuntimeError('sandbox/reference preflight failed: '+json.dumps(r,ensure_ascii=False))
    print('PYTHON_SANDBOX_REFERENCE_PASS 20/20',flush=True)


def evaluate(summary):
    results=summary['results']; rows=[]
    for r in results:
        tid=r['task']
        if not tid.startswith('P'):continue
        if r.get('stop') not in ('stop','length'):
            rows.append({'task':tid,'format_point':None,'functional_points':None,'quality_points':None,'groups':[],'status':'not_evaluable'});continue
        source,fmt=extract(r.get('final'))
        if source is None:
            rows.append({'task':tid,'format_point':fmt,'functional_points':0,'groups':[{'group':g,'status':'not_extractable'} for g in groups(tid)]});continue
        checks=[]
        for g in groups(tid):
            chk=run_group(tid,source,g);checks.append(chk)
            if chk['status']=='infra_error':break
        points=None if len(checks)!=4 or any(x['status']=='infra_error' for x in checks) else 7*sum(x['status']=='pass' for x in checks)/4
        rows.append({'task':tid,'format_point':fmt,'functional_points':points,'groups':checks,'quality_points':None})
        print(tid,points,'/7 functional;',fmt,'/1 format; quality pending',flush=True)
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--manifest-sha256',required=True);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--summary',type=Path);g.add_argument('--check-sandbox',action='store_true');a=p.parse_args()
    sys.path.insert(0,str(ROOT));from pilot import verify_manifest,TASKS,strict
    verify_manifest(ROOT,a.manifest_sha256)
    if a.check_sandbox:
        preflight();return
    raw=a.summary.read_bytes();s=strict(raw)
    if s.get('status')!='FULL_PASS_CAPTURED_NOT_SCORED' or [r['task'] for r in s['results']]!=list(TASKS):raise ValueError('not a completed full pass')
    output=a.summary.parent/'python-evaluation.json'
    if output.exists():raise FileExistsError(output)
    preflight()
    rows=evaluate(s)
    with output.open('x') as f:json.dump({'scope':'exploratory_functional_evaluation','source_summary_sha256':hashlib.sha256(raw).hexdigest(),'results':rows},f,ensure_ascii=False,indent=2);f.write('\n')
    print('PYTHON_EVALUATION_WRITTEN',output)

if __name__=='__main__':main()
