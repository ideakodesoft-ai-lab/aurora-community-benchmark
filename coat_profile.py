"""One fixed, synthetic context package; no task-specific answers."""
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FILES=('SOUL.md','CONTEXT.md','skills/problem-solving.md','skills/tool-usage.md')
def coat_dir(language):
    if language not in ('hu','en'):raise ValueError('coat language')
    return ROOT/('coat' if language=='hu' else 'coat-en')
def load_coat(language='hu'):
    return '\n\n'.join((coat_dir(language)/n).read_text(encoding='utf-8').strip() for n in FILES)
def identity(language='hu'):
    return {'id':'coat-v1-'+language,'sha256':hashlib.sha256(load_coat(language).encode('utf-8')).hexdigest(),'files':{n:hashlib.sha256((coat_dir(language)/n).read_bytes()).hexdigest() for n in FILES}}
def apply_coat(messages, coat):
    import copy
    msgs=copy.deepcopy(messages)
    if not coat:return msgs
    if msgs and msgs[0]['role']=='system':
        msgs[0]['content']=coat+'\n\n# Specific task instructions (take precedence)\n'+msgs[0]['content']
    else:msgs.insert(0,{'role':'system','content':coat})
    return msgs
