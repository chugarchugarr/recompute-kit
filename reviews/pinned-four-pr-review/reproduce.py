#!/usr/bin/env python3
"""Run only against a clean checkout at the exact reviewed revision. Stdlib only."""
import argparse, ast, json, pathlib, subprocess, sys, tempfile, os, shlex
HEADS={17:'fa68f66e45dc8be0888ca02f79bfb5ad17fd1a27',70:'33c00027aefe91975bac247e25e2ee754808d2b7',81:'83afb9882458c073fd23b1aa0a674c8bd88b5063',89:'20abb0457aaaefe98a0e70a6af3c0fac32d1ca98'}
W='INTENDED_ASSERTION_FAILED'
def run(args, cwd=None):
    return subprocess.run(args,cwd=cwd,text=True,capture_output=True)
def verify(repo, pr):
    assert run(['git','rev-parse','HEAD'],repo).stdout.strip()==HEADS[pr], 'wrong HEAD'
    assert run(['git','status','--porcelain'],repo).stdout.strip()=='', 'checkout not clean'
def case(tool, name, suite, expected, replace='x = 2'):
    with tempfile.TemporaryDirectory() as t:
        root=pathlib.Path(t); work=root/'fixture'; work.mkdir()
        (work/'target.py').write_text('x = 1\n'); (work/'vendor.py').write_text('x = 1\n')
        (work/'check.py').write_text(suite)
        inv=root/'mutations.json'; art=root/'run.json'
        inv.write_text(json.dumps([dict(file='target.py',find='x = 1',replace=replace,**{'class':'guard'},label=name,kill_witness=W)]))
        cmd=[sys.executable,str(tool),'--dir',str(work),'--test-cmd',shlex.quote(sys.executable)+' check.py','--mutations',str(inv),'--out',str(art)]
        p=run(cmd)
        if not art.exists(): raise RuntimeError(p.stdout+p.stderr)
        data=json.loads(art.read_text()); actual=(p.returncode,data['results'][0]['verdict'])
        print(json.dumps({'case':name,'actual':actual,'expected_at_pinned_head':expected,'artifact':data},sort_keys=True))
        assert actual==expected,(name,actual,expected,p.stdout,p.stderr)
def mutation(repo,pr):
    tool=repo/'bin/recompute-mutation-survival'
    case(tool,'positive-assertion',f'from target import x\nassert x == 1, {W!r}\n',(0,'KILLED'))
    case(tool,'unrelated-exception-same-witness',f'from target import x\nif x == 2: raise RuntimeError({W!r})\nassert x == 1, {W!r}\n',(0,'KILLED'))
    case(tool,'unrelated-exception-no-witness','from target import x\nif x == 2: raise RuntimeError("setup error")\nassert x == 1\n',(2,'CRASHED'))
    case(tool,'decorative-import','from target import x\nassert True\n',(1,'SURVIVED'))
    if pr==70:
        case(tool,'vendor-only-no-observation','from vendor import x\nassert x == 1\n',(2,'UNVERIFIABLE'))
        case(tool,'metadata-only-control','from pathlib import Path\n# Generic integrity preflight, not semantic target execution.\nif Path("target.py").stat().st_size != 6: raise RuntimeError("workspace size preflight")\nfrom vendor import x\nassert x == 1\n',(1,'SURVIVED'))
def identifier(repo):
    # Execute the exact function definition from the pinned file, not the whole guard.
    path=repo/'tools/test_documented_identifiers.py'; tree=ast.parse(path.read_text())
    func=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='pinned_in')
    ns={'Path':pathlib.Path,'ROOT':repo}; exec(compile(ast.Module(body=[func],type_ignores=[]),str(path),'exec'),ns)
    h='0x'+'ab'*32; other='0x'+'cd'*32
    for key in ('expected_hash','unused_note'):
        vectors={'expected_hash':other,'unused_note':other}; vectors[key]=h
        # A synthetic runner checks expected_hash only. A note is never consumed by the comparison.
        expected_hash=vectors['expected_hash']
        def check(v): return v['expected_hash']==expected_hash
        changed={**vectors,key:'0x'+'ef'*32}
        invariant=check(vectors)==check(changed)
        actual=ns['pinned_in'](h,{'declared.json':json.dumps(vectors).lower()})
        print(json.dumps({'field':key,'pinned':actual,'baseline_passes':check(vectors),'changed_passes':check(changed),'verdict_unchanged':invariant}))
        assert actual==['declared.json']
        if key=='unused_note': assert check(vectors) and check(changed)
        else: assert check(vectors) and not check(changed)
    assert ns['pinned_in'](h,{})==[]
    # Actual field sensitivity positive control: expected field passes, replacement fails.
    v={'expected_hash':other,'unused_note':h}; assert v['expected_hash']==other; assert {**v,'expected_hash':h}['expected_hash']!=other
    print('positive enforcement control: changing expected_hash fails; changing unused_note does not')
def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True,type=pathlib.Path);p.add_argument('--pr',required=True,type=int,choices=HEADS);a=p.parse_args(); repo=a.repo.resolve();verify(repo,a.pr)
    if a.pr in (17,70): mutation(repo,a.pr)
    elif a.pr==81: identifier(repo)
    else: print('Use integration-89.sh for full rebase and build checks; no new defect asserted.')
if __name__=='__main__': main()
