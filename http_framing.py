"""Content-Length framing helper reused from diagnostic v0.6 runtime_contract.py.
No diagnostic activation or route changes.
"""
import re
LIMIT=2*1024*1024
def require(ok,message):
    if not ok: raise ValueError(message)

def frame_length(headers):
    require(type(headers) is list and len(headers)<=128,'HTTP header count')
    collected={}
    for row in headers:
        require(type(row) is list and len(row)==2 and all(type(v) is str and len(v)<=8192 and '\r' not in v and '\n' not in v for v in row),'HTTP header shape')
        k,v=row
        require(re.fullmatch(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+",k) is not None,'HTTP header name')
        collected.setdefault(k.lower(),[]).append(v.strip())
    lengths=collected.get('content-length',[])
    require(len(lengths)==1 and re.fullmatch(r'[0-9]{1,10}',lengths[0]) is not None,'missing or ambiguous content length')
    require('transfer-encoding' not in collected and collected.get('content-encoding',[]) in ([],['identity']), 'unsupported HTTP framing/encoding')
    length=int(lengths[0]);require(0<=length<=LIMIT,'response limit')
    return length

