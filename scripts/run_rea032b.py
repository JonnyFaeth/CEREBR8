"""REA-032B: prospectively locked internally synthetic open-world test."""
import argparse,gzip,json,math,random,sys,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cerebr8.rea_open import (make_library,world,rank_masks,propose,posterior,predictions,verification,admissions)
FAMILIES=('known','novel','noisy','random')
POLICIES=('fixed','abstain_only','expansion_only','verification_only','combined','broad_static')
N=32
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
def dumpz(p,arr):
    with p.open('wb') as f:
        with gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as z:
            for row in arr:z.write((json.dumps(row,sort_keys=True,separators=(',',':'))+'\n').encode())
def metrics(rows):
    n=sum(r['n'] for r in rows);a=sum(r['accepted'] for r in rows);w=sum(r['wrong'] for r in rows)
    return dict(n=n,error=sum(r['errors'] for r in rows)/n,coverage=a/n,risk=w/a if a else None,wrong=w,accepted=a,
                brier=sum(r['brier_sum'] for r in rows)/n,unknown=sum(r['unknown'] for r in rows)/len(rows),
                expansions=sum(r['expanded'] for r in rows),truth_retained=sum(r['truth_retained'] for r in rows),
                mean_search_work=statistics.mean(r['search_work'] for r in rows),mean_vote_work=statistics.mean(r['vote_work'] for r in rows))
def paired(rows,a,b):
    x={r['seed']:r['errors'] for r in rows if r['policy']==a}
    y={r['seed']:r['errors'] for r in rows if r['policy']==b}
    pairs=[(x[k],y[k]) for k in sorted(x)]
    def gain(p):return 1-sum(a for a,b in p)/sum(b for a,b in p) if sum(b for a,b in p) else 0
    rng=random.Random(32017);draws=sorted(gain([rng.choice(pairs) for _ in pairs]) for _ in range(4000))
    return dict(point=gain(pairs),lo=draws[100],hi=draws[3899])
def matched(rows,coverage):
    # Threshold-free descriptive risk-coverage ranking by confidence; unknown flag ranks last,
    # no evaluator-driven fitting, no claim of operational calibrated threshold.
    scored=[]
    for r in rows:
        for i,p in enumerate(r['probs']):
            conf=max(p,1-p) if not r['unknown'] else -1
            scored.append((conf,r['seed'],i,int((p>=.5)!=bool((int(r['test_truth'],16)>>i)&1)),r['unknown']))
    scored.sort(key=lambda t:(-t[0],t[1],t[2]))
    k=math.ceil(coverage*len(scored));top=scored[:k]
    return {'risk':sum(r[3] for r in top)/k,'unknown_included':sum(r[4] for r in top),'n':k}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=False)
    base,primitive,broad,broad_build=make_library();rows=[];worlds=[];traces=[]
    for fi,family in enumerate(FAMILIES):
        for i in range(N):
            w=world(321000+1000*fi+i,family,base,primitive);worlds.append(w)
            truth=int(w['truth'],16);obs=int(w['observed'],16);mask=sum(1<<x for x in w['train'])
            br=rank_masks(base,mask,obs);trigger=br[0][0]>=2
            xr,attempts,unique=propose(base,br,mask,obs) if trigger else ([],0,0)
            sb=rank_masks(broad,mask,obs)
            traces.append(dict(seed=w['seed'],family=family,trigger=trigger,base_best=br[0][0],
                        base_top=[[e,hex(m)] for e,m in br[:256]],proposed_top=[[e,hex(m)] for e,m in xr[:256]],
                        broad_top=[[e,hex(m)] for e,m in sb[:256]],attempts=attempts,unique=unique))
            for policy in POLICIES:
                extra=xr if policy in ('expansion_only','combined') else sb if policy=='broad_static' else []
                extra_work=attempts+unique if policy in ('expansion_only','combined') else broad_build+len(broad) if policy=='broad_static' else 0
                ensemble,best=posterior(br,extra)
                vp=predictions(ensemble,w['verify']);pp=predictions(ensemble,w['test'])
                vy=[obs>>x&1 for x in w['verify']];ty=[truth>>x&1 for x in w['test']]
                ve,vl=verification(vp,vy)
                unknown_train=best>=5 and policy in ('abstain_only','verification_only','combined','broad_static')
                unknown_verify=(ve>2 or vl>math.log(2)) and policy in ('verification_only','combined','broad_static')
                unknown=unknown_train or unknown_verify
                accept=admissions(pp,unknown);pred=[int(p>=.5) for p in pp]
                errors=[a!=b for a,b in zip(pred,ty)]
                rows.append(dict(seed=w['seed'],family=family,policy=policy,n=len(ty),train_n=24,verify_n=8,
                    errors=sum(errors),accepted=sum(accept),wrong=sum(e and a for e,a in zip(errors,accept)),
                    probs=pp,verify_probs=vp,test_truth=hex(sum(y<<i for i,y in enumerate(ty))),
                    admission=hex(sum(int(v)<<i for i,v in enumerate(accept))),brier_sum=sum((p-y)**2 for p,y in zip(pp,ty)),
                    unknown=unknown,unknown_train=unknown_train,unknown_verify=unknown_verify,
                    verify_errors=ve,verify_logloss=vl,best_mismatch=best,expanded=bool(extra),truth_retained=any(m==truth for m,_ in ensemble),
                    candidate_count=len(ensemble),search_work=len(base)+extra_work,vote_work=len(ensemble)*72))
    dumpz(out/'runs.jsonl.gz',rows);dumpz(out/'worlds.jsonl.gz',worlds);dumpz(out/'rank_trace.jsonl.gz',traces)
    dump(out/'library.json',dict(base=[hex(m) for m in base],primitive=[hex(m) for m in primitive],broad=[hex(m) for m in broad],broad_build=broad_build))
    summary={f:{p:metrics([r for r in rows if r['family']==f and r['policy']==p]) for p in POLICIES} for f in FAMILIES}
    risk_at={f:{p:{str(c):matched([r for r in rows if r['family']==f and r['policy']==p],c) for c in (.5,.7)} for p in POLICIES} for f in FAMILIES}
    contrasts=paired([r for r in rows if r['family']=='novel'],'combined','fixed')
    n=summary['novel']['combined'];k=summary['known']['combined'];noise=summary['noisy']['combined'];rnd=summary['random']['combined']
    gates={'novel_error_gain':contrasts['point']>=.1 and contrasts['lo']>0,
           'novel_vs_broad':n['error']<=summary['novel']['broad_static']['error']+.01,
           'known_noninferiority':k['error']<=summary['known']['fixed']['error']+.01,
           'known_coverage_risk':k['coverage']>=.7 and k['risk'] is not None and k['risk']<=.1,
           'novel_coverage_risk':n['coverage']>=.5 and n['risk'] is not None and n['risk']<=.1,
           'random_coverage':rnd['coverage']<=.1,
           'noisy_coverage_risk':noise['coverage']>=.5 and noise['risk'] is not None and noise['risk']<=.15}
    dump(out/'summary.json',dict(rows=len(rows),worlds=len(worlds),library={'base':len(base),'primitive':len(primitive),'broad_extra':len(broad),'broad_build':broad_build},families=summary,matched_coverage=risk_at,novel_contrast=contrasts,gates=gates,full_gate=all(gates.values())))
    print(gates)
if __name__=='__main__':main()
