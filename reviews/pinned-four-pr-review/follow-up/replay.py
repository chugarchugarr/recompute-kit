#!/usr/bin/env python3
"""Disposable scoped fixture replay; accepts the two pinned exact tool blobs."""
import json, pathlib, shlex, subprocess, sys, tempfile, hashlib
from concurrent.futures import ThreadPoolExecutor
P=pathlib.Path
tools=[P(x).resolve() for x in sys.argv[1:]]
if len(tools)!=2:
    raise SystemExit("usage: replay.py ORIGINAL_TOOL CANDIDATE_TOOL")
blobs=['16d73d1beed1a2517aa96b03eb0d456a51215aa8','b15a6c8938773f88fbc4b91b06c06573fa38ec7a']
normalized=['efe567d47fb32a223c1c4bf9a0a98b44d7bfe718b16b25aca61e86a2156103ca','2dcb9346fb21110cb52c0f29c01f8e9acadf3068ba55cd23ebcf45e9cd0a95cd']
for tool,b,n in zip(tools,blobs,normalized):
    raw=tool.read_bytes()
    blob=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    if blob==b: print("exact blob",b)
    elif hashlib.sha256(raw).hexdigest()==n: print("normalized local replay",n)
    else: raise SystemExit("UNVERIFIABLE: tool bytes do not match pinned blob or normalized source")
pre='import os, sys\nfrom target import x\nnonce=os.environ["RECOMPUTE_KILL_NONCE"]\ntoken=f"RECOMPUTE-KILL:{nonce}:RULE_A"\n'
cases={
'exact_assertion':(pre+'assert x == 1, token\n',(0,'KILLED'),(0,'KILLED')),
'exact_standalone':(pre+'if x == 2: print(token); sys.exit(1)\n',(0,'KILLED'),(0,'KILLED')),
'prefix_collision':(pre+'assert x == 1, token+"B"\nassert x == 1, token\n',(0,'KILLED'),(2,'CRASHED')),
'different_witness':(pre+'assert x == 1, f"RECOMPUTE-KILL:{nonce}:RULE_B"\n',(2,'CRASHED'),(2,'CRASHED')),
'wrong_nonce':(pre+'assert x == 1, "RECOMPUTE-KILL:wrong:RULE_A"\n',(2,'CRASHED'),(2,'CRASHED')),
'plain_unrelated':(pre+'if x == 2: raise OSError("RULE_A")\nassert x == 1, token\n',(2,'CRASHED'),(2,'CRASHED')),
'embedded_in_log':(pre+'if x == 2: print("log: "+token); sys.exit(1)\n',(0,'KILLED'),(2,'CRASHED')),
'cross_stream':(pre+'if x == 2: print(token[:-1],end=""); print(token[-1],file=sys.stderr); sys.exit(1)\n',(0,'KILLED'),(2,'CRASHED')),
'whitespace_suffix':(pre+'assert x == 1, token+" "\n',(0,'KILLED'),(2,'CRASHED')),
'correct_token_wrong_path':(pre+'if x == 2: print(token); raise OSError("unrelated")\nassert x == 1, token\n',(0,'KILLED'),(0,'KILLED')),
'decorative':(pre+'assert True\n',(1,'SURVIVED'),(1,'SURVIVED')),
'metadata_only':('from pathlib import Path\nif Path("target.py").stat().st_size != 6: raise RuntimeError("size")\nfrom vendor import x\nassert x == 1\n',(2,'UNVERIFIABLE'),(2,'UNVERIFIABLE')),
'content_only':('from pathlib import Path\nif b"\\x00" in Path("target.py").read_bytes(): raise RuntimeError("invalid content")\nfrom vendor import x\nassert x == 1\n',(1,'SURVIVED'),(1,'SURVIVED')),
'green_read':('from pathlib import Path\nPath("target.py").read_bytes()\nfrom vendor import x\nassert x == 1\n',(2,'UNVERIFIABLE'),(2,'UNVERIFIABLE'))}
def one(args):
    i,tool,name,source,old,new=args
    with tempfile.TemporaryDirectory() as t:
        r=P(t);d=r/'fixture';d.mkdir()
        (d/'target.py').write_text('x = 1\n');(d/'vendor.py').write_text('x = 1\n');(d/'check.py').write_text(source)
        mutation={'file':'target.py','find':'x = 1','replace':'x = 2','class':'guard','label':name,'kill_witness':'RULE_A'}
        m=r/'mutations.json';out=r/'run.json';m.write_text(json.dumps([mutation]))
        p=subprocess.run([sys.executable,str(tool),'--dir',str(d),'--test-cmd',shlex.quote(sys.executable)+' -B check.py','--mutations',str(m),'--out',str(out)],capture_output=True,text=True)
        if not out.exists(): raise RuntimeError(p.stdout+p.stderr)
        a=json.loads(out.read_text());row=a['results'][0];actual=(p.returncode,row['verdict']);expected=[old,new][i]
        print(('old','candidate')[i],name,actual,a['verdict'],flush=True)
        if actual!=expected: raise RuntimeError((name,actual,expected,p.stdout,p.stderr))
        if 'mutation_sha256' in row:
            proj={k:mutation[k] for k in ('file','find','replace')}
            legacy=hashlib.sha256(json.dumps(proj,sort_keys=True,separators=(', ',': '),ensure_ascii=True).encode()).hexdigest()
            compact=hashlib.sha256(json.dumps(proj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
            if row['mutation_sha256']!=[compact,legacy][i]: raise RuntimeError('digest mismatch')
with ThreadPoolExecutor(max_workers=6) as ex:
    list(ex.map(one,[(i,tool,name,source,old,new) for i,tool in enumerate(tools) for name,(source,old,new) in cases.items()]))
print('28/28 expected outcomes matched; known limitations intentionally remain; not full upstream CI')
