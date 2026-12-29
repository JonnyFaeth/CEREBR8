"""Independent archive accounting checks, not independent replication.

Does not import REA implementation or runner. Rebuilds row spaces using opposite pivot
convention and version space by explicit candidate list filtering.
"""
import argparse,csv,gzip,hashlib,itertools,json
from collections import defaultdict
from pathlib import Path


def jsonl(p):
    with gzip.open(p,'rt') as f:return [json.loads(x) for x in f]

def read(p):
    with p.open(newline='') as f:
        return [{k:(v if k in ('family','policy','coords') else int(v,16) if k in ('prediction','admission') else int(v)) for k,v in r.items()} for r in csv.DictReader(f)]

def add(b,x,y=0):
    while x:
        p=(x&-x).bit_length()-1
        if p not in b:b[p]=(x,y);return True
        a,v=b[p];x^=a;y^=v
    return y==0

def reduce(b,x,y=0):
    for p,(a,v) in sorted(b.items()):
        if x>>p&1:x^=a;y^=v
    return x,y

def f(x,coords):
    bits=[x>>c&1 for c in coords]
    values=[1]+bits+[a*b for a,b in itertools.combinations(bits,2)]
    return sum(v<<i for i,v in enumerate(values))

def check_score(r,truth):
    assert r['n']==len(truth)
    mask=(1<<len(truth))-1;assert r['prediction']&~mask==0 and r['admission']&~mask==0
    error=r['prediction']^sum(v<<i for i,v in enumerate(truth))
    assert r['errors']==error.bit_count()
    assert r['accepted']==r['admission'].bit_count()
    assert r['wrong']==(error&r['admission']).bit_count()

def check_archive(path):
    s=json.loads((path/'summary.json').read_text())
    for name,digest in s['archive_sha256'].items():assert hashlib.sha256((path/name).read_bytes()).hexdigest()==digest
    return s

def audit030(path):
    summary=check_archive(path);ws=jsonl(path/'worlds.jsonl.gz');rs=read(path/'runs.csv')
    assert len(ws)==160 and len(rs)==1280
    worlds={w['seed']:w for w in ws};assert len(worlds)==160
    truth_support={};emp_support={}
    for w in ws:
        assert len(set(w['xs']))==64 and len(w['ys'])==len(w['observed'])==64
        assert [i for i,(a,b) in enumerate(zip(w['ys'],w['observed'])) if a!=b]==w['flips']
        b={}
        for i,x in enumerate(w['columns']):assert add(b,x,1<<i)
        assert len(b)==w['rank']
        truth_support[w['seed']]=b
        for x,y in zip(w['xs'],w['ys']):
            rem,z=reduce(b,x);assert rem==0
            if w['family']!='hash':assert (f(z,range(w['rank']))&w['theta']).bit_count()%2==y
        assert all(reduce(b,x)[0]!=0 for x in w['stress']) and len(set(w['stress']))==len(w['stress'])
        b={}
        for x in w['xs'][:48]:assert add(b,x)
        emp_support[w['seed']]=b
    seen=set();predictions=0;stress_checks=0
    for r in rs:
        w=worlds[r['seed']];p=r['policy'];budget=r['budget'];b=emp_support[r['seed']];key=(r['seed'],p,budget)
        assert key not in seen and budget in (24,48) and r['family']==w['family'];seen.add(key)
        coords=[int(x) for x in r['coords'].split(';') if x];assert coords==sorted(set(coords)) and all(0<=x<16 for x in coords)
        assert r['learned_rank']==(len(b) if p!='raw' else -1)
        if p in ('raw','raw_support'):assert coords==list(range(16))
        else:assert len(coords)==len(b)
        if p=='adaptive':
            projected={}
            for x,_ in b.values():add(projected,sum((x>>c&1)<<i for i,c in enumerate(coords)))
            assert len(projected)==len(b)
        equations={};consistent=True
        for x,y in zip(w['xs'][:budget],w['observed'][:budget]):
            if not add(equations,f(x,coords),y):consistent=False
        assert len(equations)==r['model_rank'] and int(not consistent)==r['inconsistent']
        passed=0
        for i,x in enumerate(w['xs'][48:]+w['stress']):
            residual,y=reduce(equations,f(x,coords));ok=consistent and residual==0 and (p=='raw' or reduce(b,x)[0]==0)
            if i<16:
                assert bool(r['admission']>>i&1)==ok
                if ok:assert (r['prediction']>>i&1)==y
                predictions+=1
            else:passed+=ok;stress_checks+=1
        assert r['stress_n']==len(w['stress']) and r['stress_admitted']==passed
        check_score(r,w['ys'][48:]);assert r['train_work']<=r['work']
        assert r['work']+r['stress_work']==sum(r[k] for k in ('coord','conjunction','mask_words','distance'))
    return dict(rows=len(rs),worlds=len(ws),predictions_recomputed=predictions,stress_checks_recomputed=stress_checks,hashes_verified=len(summary['archive_sha256']))

def audit031(path):
    summary=check_archive(path);ws=jsonl(path/'worlds.jsonl.gz');rs=read(path/'runs.csv');ts=jsonl(path/'trace.jsonl.gz')
    lib=[int(x['mask'],16) for x in json.loads((path/'library.json').read_text())]
    assert len(lib)==len(set(lib));width=(len(lib)+63)//64
    assert len(ws)==128 and len(rs)==2048 and len(ts)==8192
    groups=defaultdict(list);checkpoints={}
    for t in ts:groups[(t['seed'],t['policy'])].append(t)
    for r in rs:
        k=(r['seed'],r['policy'],r['budget']);assert k not in checkpoints;checkpoints[k]=r
    labels=0;predictions=0;choice_checks=0
    for w in ws:
        assert len(set(w['pool']+w['test']))==128 and len(w['pool'])==len(w['test'])==64
        truth=int(w['truth'],16);observed=int(w['observed'],16)
        assert {x for x in range(128) if (truth^observed)>>x&1}==set(w['flips'])<=set(w['pool'])
        if w['truth_index'] is None:assert truth not in lib
        else:assert lib[w['truth_index']]==truth
        for p in ('random','spacefill','random_disagree','balance'):
            history=[];alive=lib[:];counts=[0,0];work=0;mask_work=0;distance=0
            for j,t in enumerate(groups[(w['seed'],p)],1):
                x=t['x'];eligible=[u for u in w['pool'] if u not in history]
                assert t['step']==j and t['family']==w['family'] and x in eligible and t['before']==len(alive)
                if j<=4:assert x==w['pool'][j-1]
                elif p=='spacefill':
                    v={u:min((u^h).bit_count() for h in history) for u in eligible}
                    assert v[x]==max(v.values())==t['score'];distance+=len(history)*len(eligible);choice_checks+=1
                elif p in ('balance','random_disagree') and alive:
                    v={}
                    for u in eligible:
                        count=sum(m>>u&1 for m in alive);v[u]=min(count,len(alive)-count)
                    if p=='balance':assert v[x]==max(v.values())==t['score']
                    else:assert v[x]>0 or max(v.values())==0
                    mask_work+=3*width*len(eligible);choice_checks+=1
                y=observed>>x&1;assert y==t['label'];counts[y]+=1
                alive=[m for m in alive if m>>x&1==y];history.append(x)
                mask_work+=2*width;work=mask_work+distance
                assert len(alive)==t['after'] and t['work']==work;labels+=1
                if j in (4,8,12,16):
                    r=checkpoints[(w['seed'],p,j)];assert r['alive']==len(alive) and r['truth_alive']==int(truth in alive)
                    pm=0;am=0
                    for i,u in enumerate(w['test']):
                        no=sum(m>>u&1 for m in alive);zero=len(alive)-no
                        pred=int(no>zero) if alive else int(counts[1]>counts[0]);ad=bool(alive) and min(no,zero)==0
                        pm|=pred<<i;am|=ad<<i;predictions+=1
                    assert r['prediction']==pm and r['admission']==am
                    check_score(r,[truth>>u&1 for u in w['test']]);assert r['mask_words']==mask_work and r['distance']==distance and r['query_work']==work
                    assert r['prediction_work']==3*width*len(w['test']) and r['work']==work+r['prediction_work']
            assert len(history)==16
    return dict(rows=len(rs),worlds=len(ws),trace_rows=labels,predictions_recomputed=predictions,choice_objectives_recomputed=choice_checks,library_size=len(lib),hashes_verified=len(summary['archive_sha256']))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();root=Path(__file__).resolve().parents[1]/'experiments/rea'
    r={'030':audit030(root/'rea030'),'031':audit031(root/'rea031'),'scope':'Independent recalculation of archive scores and query choices, not independent reproduction or human review.'}
    args.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps(r))
if __name__=='__main__':main()
