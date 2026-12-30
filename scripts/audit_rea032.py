"""Archive audit; separate from experiment learners/runners, not independent replication."""
import argparse,gzip,hashlib,json,math,statistics
from collections import defaultdict
from pathlib import Path
import numpy as np
from sklearn.datasets import load_digits,load_iris,load_wine

def read(p):
    with gzip.open(p,'rt') as f:return [json.loads(s) for s in f]
def canon(x,y):
    h=hashlib.sha256()
    for o,t in [(x,'<f8'),(y,'<i8')]:
        a=np.asarray(o,dtype=t);h.update(str(a.shape).encode());h.update(a.tobytes())
    return h.hexdigest()
def audit_a(path):
    rows=read(path/'runs.jsonl.gz');splits=read(path/'splits.jsonl.gz');sources=json.loads((path/'sources.json').read_text());summary=json.loads((path/'summary.json').read_text())
    assert len(rows)==240 and len(splits)==60
    data={n:l(return_X_y=True) for n,l in [('digits',load_digits),('iris',load_iris),('wine',load_wine)]}
    for d,(x,y) in data.items():assert canon(x,y)==sources[d]['sha256']
    S={(s['dataset'],s['seed'],s['budget']):s for s in splits};assert len(S)==60
    for (d,seed,b),s in S.items():
        tr,va,te,inner=map(set,(s['train'],s['validation'],s['test'],s['inner']))
        assert len(te)==len(s['test']) and len(tr)==len(s['train']) and tr.isdisjoint(te) and va.isdisjoint(inner) and va|inner==tr
        assert max(tr|te)<len(data[d][1]) and s['truth']==data[d][1][s['test']].tolist()
        if b=='half':assert tr<=set(S[(d,seed,'full')]['train']) and s['test']==S[(d,seed,'full')]['test']
    K={};preds=0
    for r in rows:
        k=(r['dataset'],r['seed'],r['budget']);s=S[k];p=r['policy'];assert (*k,p) not in K;K[(*k,p)]=r
        assert r['n']==len(s['test']) and r['train_n']==len(s['train'])
        for key,metric in [('pred','correct'),('stress_pred','stress_correct')]:
            assert len(r[key])==r['n'] and r[metric]==sum(a==b for a,b in zip(r[key],s['truth']));preds+=r['n']
        assert r['total_s']==statistics.median(r['time_repeats'])
        assert r['param']==(.1,1.,10.)[max(range(3),key=lambda i:r['inner_scores'][i])]
    for d,M in summary['datasets'].items():
        for p,m in M.items():
            q=[r for r in rows if r['dataset']==d and r['policy']==p];n=sum(r['n'] for r in q)
            assert m['accuracy']==sum(r['correct'] for r in q)/n and m['stress_accuracy']==sum(r['stress_correct'] for r in q)/n
    ratios=[r['total_s']/K[(r['dataset'],r['seed'],r['budget'],'raw_ridge')]['total_s'] for r in rows if r['policy']=='pca_ridge']
    assert statistics.median(ratios)==summary['median_paired_time_ratio']
    return dict(rows=len(rows),splits=len(splits),predictions_checked=preds,source_hashes=len(data),time_medians=True)
def close(x,y):return math.isclose(x,y,abs_tol=1e-10,rel_tol=1e-10)
def audit_b(path):
    rows=read(path/'runs.jsonl.gz');worlds=read(path/'worlds.jsonl.gz');traces=read(path/'rank_trace.jsonl.gz');lib_path=path/'library.json'
    lib=json.loads(lib_path.read_text() if lib_path.exists() else gzip.open(path/'library.json.gz','rt').read())
    base=list(map(lambda x:int(x,16),lib['base']));primitive=[int(x,16) for x in lib['primitive']];broad=[int(x,16) for x in lib['broad']];base_set=set(base)
    from itertools import combinations
    broad_rebuilt=set()
    for a,b in combinations(primitive,2):broad_rebuilt.update([a&b,a|b,a^b])
    assert sorted(broad_rebuilt-base_set)==broad
    assert len(rows)==768 and len(worlds)==len(traces)==128
    R={(r['seed'],r['policy']):r for r in rows};T={t['seed']:t for t in traces};assert len(R)==768 and len(T)==128
    predcheck=0;proposal_checks=0
    for w in worlds:
        train,verify,test=w['train'],w['verify'],w['test']
        assert len(set(train+verify+test))==96 and list(map(len,(train,verify,test)))==[24,8,64]
        truth=int(w['truth'],16);obs=int(w['observed'],16)
        assert set(w['flips'])=={x for x in range(128) if (truth^obs)>>x&1}<=set(train+verify)
        if w['family']=='novel':assert truth not in base_set and truth in broad_rebuilt
        if w['family'] in ('known','noisy'):assert truth in base_set
        t=T[w['seed']]
        bits=sum(1<<x for x in train)
        # Explicit mismatch counting through masks rather than calling learner.
        def order(masks):
            return sorted((((m^obs)&bits).bit_count(),m) for m in masks)
        br=order(base);sr=order(broad);trigger=br[0][0]>=2
        assert t['trigger']==trigger and t['base_best']==br[0][0]
        grown=set()
        if trigger:
            for _,a in br[:12]:
                for b in base:grown.update([a&b,a|b,a^b])
            grown-=base_set
        xr=order(grown)
        assert t['attempts']==(12*len(base)*3 if trigger else 0) and t['unique']==len(grown)
        for key,rank in [('base_top',br),('proposed_top',xr),('broad_top',sr)]:
            assert t[key]==[[e,hex(m)] for e,m in rank[:256]]
        proposal_checks+=1
        for p in ('fixed','abstain_only','expansion_only','verification_only','combined','broad_static'):
            r=R[(w['seed'],p)];extra=xr if p in ('expansion_only','combined') else sr if p=='broad_static' else []
            group=[br[:256]]+([extra[:256]] if extra else [])
            k=min(e for g in group for e,_ in g);weighted=[(m,9.0**(k-e)/len(g)) for g in group for e,m in g]
            norm=sum(v for _,v in weighted)
            def calc(xs):return [sum(v for m,v in weighted if m>>x&1)/norm for x in xs]
            vp=calc(verify);pp=calc(test)
            assert all(close(a,b) for a,b in zip(vp,r['verify_probs'])) and all(close(a,b) for a,b in zip(pp,r['probs']))
            vp=r['verify_probs'];pp=r['probs'];vy=[obs>>x&1 for x in verify];ty=[truth>>x&1 for x in test]
            ve=sum((a>=.5)!=bool(b) for a,b in zip(vp,vy));vl=sum(-math.log(max(1e-12,a if b else 1-a)) for a,b in zip(vp,vy))/len(vy)
            ut=k>=5 and p in ('abstain_only','verification_only','combined','broad_static')
            uv=(ve>2 or vl>math.log(2)) and p in ('verification_only','combined','broad_static')
            ad=[not(ut or uv) and max(a,1-a)>=.9 for a in pp];er=[(a>=.5)!=bool(b) for a,b in zip(pp,ty)]
            assert r['unknown']==(ut or uv) and r['unknown_train']==ut and r['unknown_verify']==uv and r['verify_errors']==ve and close(r['verify_logloss'],vl)
            assert r['accepted']==sum(ad) and r['wrong']==sum(a and b for a,b in zip(ad,er)) and r['errors']==sum(er)
            assert int(r['test_truth'],16)==sum(b<<i for i,b in enumerate(ty)) and int(r['admission'],16)==sum(a<<i for i,a in enumerate(ad))
            assert close(r['brier_sum'],sum((a-b)**2 for a,b in zip(pp,ty))) and r['truth_retained']==any(m==truth for m,_ in weighted)
            assert r['candidate_count']==len(weighted) and r['vote_work']==72*len(weighted)
            extra_work=t['attempts']+t['unique'] if p in ('expansion_only','combined') else lib['broad_build']+len(broad) if p=='broad_static' else 0
            assert r['search_work']==len(base)+extra_work;predcheck+=72
    summary=json.loads((path/'summary.json').read_text())
    for f,M in summary['families'].items():
        for p,m in M.items():
            q=[r for r in rows if r['family']==f and r['policy']==p];n=sum(r['n'] for r in q);a=sum(r['accepted'] for r in q);wrong=sum(r['wrong'] for r in q)
            assert m['error']==sum(r['errors'] for r in q)/n and m['coverage']==a/n and m['risk']==(wrong/a if a else None)
    return dict(rows=len(rows),worlds=len(worlds),probability_checks=predcheck,rank_traces_recomputed=proposal_checks,broad_library_rebuilt=len(broad))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();path=Path(__file__).resolve().parents[1]/'experiments/rea'
    v={'032a':audit_a(path/'rea032a'),'032b':audit_b(path/'rea032b'),'scope':'separate archive accounting; internal, not external replication'}
    a.output.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n');print(v)
if __name__=='__main__':main()
