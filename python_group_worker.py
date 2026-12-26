"""Run one trusted test group with candidate source INSIDE the separate bwrap sandbox only."""
import sys, pathlib, os

# The parent chooses all paths and group names. Refuse normal direct host launch.
if len(sys.argv)!=2 or not pathlib.Path('/case/candidate.py').is_file() or pathlib.Path('/home').exists() or pathlib.Path('/mnt').exists() or pathlib.Path('/proc').exists():
    raise SystemExit('sandbox layout required')
# No generated code is executed until the namespace is established by bwrap.
import resource
resource.setrlimit(resource.RLIMIT_NPROC,(64,64))
root=pathlib.Path('/case')
import types
candidate_module=types.ModuleType('aurora_candidate')
sys.modules[candidate_module.__name__]=candidate_module
ns=candidate_module.__dict__
if (root/'original.py').is_file():
    orig={'__name__':'aurora_original'}
    exec(compile((root/'original.py').read_bytes(),'<original>','exec'),orig)
    ns['original']=orig['order_total']
# Read the trusted tests before candidate execution. No references in sandbox.
code=compile((root/'tests.py').read_bytes(),'<tests>','exec')
source=compile((root/'candidate.py').read_bytes(),'<candidate>','exec')
exec(source,ns)
exec(code,ns)
ns[sys.argv[1]]()
print('AURORA_GROUP_PASS',flush=True)
