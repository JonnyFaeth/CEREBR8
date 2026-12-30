"""Frozen dev/evaluation split for REA-033. Run dev, commit threshold, then evaluate."""
import argparse,gzip,hashlib,json,math,random,statistics,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cerebr8.rea_open import make_library
from cerebr8.rea_decision import FAMILIES,make_world,noise_estimate,initial_diagnostic,solve

POLICIES=('base_no_guard','base_guard','broad_guard','naive_stage','decision_engine','decision_no_guard')
THRESHOLDS=(0.,.025,.05,.1,.15,.2,.3,.5,1.)
DEV_N=16
EVAL_N=40
DEV_START=330000
EVAL_START=340000

def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def dumpz(p,rows):
    with p.open('wb') as f:
        with gzip.GzipFile(fileobj=f,mode='wb',filename='',mtime=0) as z:
            for r in rows:z.write((json.dumps(r,sort_keys=True,separators=(',',':'))+'\n').encode())
def measured_library():
    t=time.perf_counter();base,primitive,broad,build=make_library()
    return base,primitive,broad,build,time.perf_counter()-t
def seeds(start,n,base,pr,broad):
    return [make_world(start+f*1000+i,name,base,pr,broad) for f,name in enumerate(FAMILIES) for i in range(n)]

def score_outputs(world,result):
    # Learner has already returned; truth only enters evaluation/scoring.
    truth=int(world['truth'],16);y=[truth>>x&1 for x in world['test']]
    errs=[int((p>=.5)!=bool(t)) for p,t in zip(result['probs'],y)]
    ad=result['admitted']
    return dict(n=len(y),errors=sum(errs),accepted=sum(ad),wrong=sum(e*a for e,a in zip(errs,ad)),
                brier_sum=sum((p-t)**2 for p,t in zip(result['probs'],y)),true_retained=truth in result['retained'],
                y=hex(sum(v<<i for i,v in enumerate(y))),admission=hex(sum(int(v)<<i for i,v in enumerate(ad))))

def fit_stage(base,broad,w,policy,threshold):
    start=time.perf_counter()
    p,conf=noise_estimate(w['pairs']);diag=None
    if policy in ('naive_stage','decision_engine','decision_no_guard'):
        diag=initial_diagnostic(base,w['pairs'],w['triage'],p,conf)
    if policy=='broad_guard':expand=True
    elif policy=='naive_stage':expand=diag['initial_best']>=2
    elif policy in ('decision_engine','decision_no_guard'):expand=diag['score']>=threshold
    else:expand=False
    guard=policy not in ('base_no_guard','decision_no_guard')
    r=solve(base,broad,w['pairs'],w['triage'],w['verify'],w['test'],p,expand,guard)
    elapsed=time.perf_counter()-start
    work=r['candidate_evals']+r['vote_evals']
    if diag:work+=diag['initial_candidate_evals']+diag['initial_vote_evals']
    evals=r['candidate_evals']+(diag['initial_candidate_evals'] if diag else 0)
    votes=r['vote_evals']+(diag['initial_vote_evals'] if diag else 0)
    return dict(seed=w['seed'],family=w['family'],policy=policy,expanded=expand,noise_est=p,conflicts=conf,diag=diag,
                candidate_evals=evals,vote_evals=votes,work=work,elapsed_s=elapsed,
                **{k:v for k,v in r.items() if k not in ('candidate_evals','vote_evals','admitted','retained')},
                **score_outputs(w,r))

def dev(base,primitive,broad,out):
    worlds=seeds(DEV_START,DEV_N,base,primitive,broad)
    records=[];utility={}
    # Cache both possible final fits; only development data guide threshold.
    denom=len(base)+len(broad)
    for w in worlds:
        p,c=noise_estimate(w['pairs']);d=initial_diagnostic(base,w['pairs'],w['triage'],p,c)
        arms={}
        for expand in (False,True):
            r=solve(base,broad,w['pairs'],w['triage'],w['verify'],w['test'],p,expand,True)
            m=score_outputs(w,r)
            work=r['candidate_evals']+d['initial_candidate_evals']
            # Loss per test state: wrong admitted cost 1, abstention .15, all forced errors .25.
            loss=(m['wrong']+.15*(m['n']-m['accepted'])+.25*m['errors'])/m['n']+.02*work/denom
            arms[str(expand)]=dict(loss=loss,work=work,**m)
        records.append(dict(seed=w['seed'],family=w['family'],diag=d,noise_est=p,conflicts=c,arms=arms))
    for t in THRESHOLDS:
        utility[str(t)]=statistics.mean(r['arms'][str(r['diag']['score']>=t)]['loss'] for r in records)
    # Ties favor less expansion (higher threshold).
    threshold=min(THRESHOLDS,key=lambda t:(utility[str(t)],-t))
    dumpz(out/'dev_worlds.jsonl.gz',worlds);dumpz(out/'dev_records.jsonl.gz',records)
    lock=dict(threshold=threshold,threshold_losses=utility,worlds=len(worlds),dev_range=DEV_START,
              eval_range=EVAL_START,source_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    dump(out/'threshold_lock.json',lock);print('threshold',threshold,utility)
def metrics(rs):
    n=sum(r['n'] for r in rs);a=sum(r['accepted'] for r in rs);wrong=sum(r['wrong'] for r in rs)
    return dict(rows=len(rs),n=n,error=sum(r['errors'] for r in rs)/n,coverage=a/n,risk=wrong/a if a else None,accepted=a,wrong=wrong,
            brier=sum(r['brier_sum'] for r in rs)/n,expanded=sum(r['expanded'] for r in rs)/len(rs),
            unknown=sum(r['unknown'] for r in rs)/len(rs),true_retained=sum(r['true_retained'] for r in rs),
            candidate_evals=statistics.mean(r['candidate_evals'] for r in rs),vote_evals=statistics.mean(r['vote_evals'] for r in rs),
            mean_work=statistics.mean(r['work'] for r in rs),median_s=statistics.median(r['elapsed_s'] for r in rs))
def matched(rs,c):
    ranked=[]
    for r in rs:
        y=int(r['y'],16)
        for i,p in enumerate(r['probs']):
            ranked.append((max(p,1-p) if not r['unknown'] else -1,r['seed'],i,int((p>=.5)!=bool(y>>i&1)),r['unknown']))
    ranked.sort(key=lambda t:(-t[0],t[1],t[2]));k=math.ceil(c*len(ranked));s=ranked[:k]
    return dict(n=k,risk=sum(r[3] for r in s)/k,unknown_included=sum(r[4] for r in s))
def contrast(rows,a,b,key,relative=False):
    # Paired world bootstrap stratified by known evaluator families.
    buckets={}
    for r in rows:buckets.setdefault((r['family'],r['seed']),{})[r['policy']]=r[key]
    strata={}
    for (f,s),m in buckets.items():strata.setdefault(f,[]).append((m[a],m[b]))
    def diff(ps):
        x=sum(a for a,b in ps);y=sum(b for a,b in ps)
        return (1-x/y) if relative and y else (y-x)/len(ps)
    points=[p for v in strata.values() for p in v];rng=random.Random(33077)
    draws=sorted(diff([rng.choice(v) for v in strata.values() for _ in v]) for _ in range(4000))
    return dict(point=diff(points),lo=draws[100],hi=draws[3899],worlds=len(points))
def evaluate(base,primitive,broad,build,build_s,out,lock):
    assert lock['source_hash']==hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    threshold=lock['threshold'];assert threshold in THRESHOLDS
    worlds=seeds(EVAL_START,EVAL_N,base,primitive,broad);rows=[]
    for w in worlds:
        order=list(POLICIES);random.Random(w['seed']+100).shuffle(order)
        for p in order:rows.append(fit_stage(base,broad,w,p,threshold))
    dumpz(out/'worlds.jsonl.gz',worlds);dumpz(out/'runs.jsonl.gz',rows)
    fam={f:{p:metrics([r for r in rows if r['family']==f and r['policy']==p]) for p in POLICIES} for f in FAMILIES}
    pooled={p:metrics([r for r in rows if r['policy']==p]) for p in POLICIES}
    lookup={(r['seed'],r['policy']):r for r in rows}
    ratio=statistics.median(r['elapsed_s']/lookup[(r['seed'],'broad_guard')]['elapsed_s'] for r in rows if r['policy']=='decision_engine')
    structured=('broad_clean','broad_noisy')
    main=[r for r in rows if r['family'] in structured]
    comp={p:metrics([r for r in main if r['policy']==p]) for p in POLICIES}
    c=pooled['decision_engine'];b=pooled['broad_guard'];k=fam['base_clean']['decision_engine'];noise=fam['base_noisy']['decision_engine']
    novel=comp['decision_engine'];bg=comp['broad_guard'];rnd=fam['random']['decision_engine'];beyond=fam['beyond_broad']['decision_engine']
    nonnull=lambda m,risk,coverage:m['coverage']>=coverage and m['risk'] is not None and m['risk']<=risk
    gates={'warm_candidate_savings':c['candidate_evals']<=.7*b['candidate_evals'],
           'warm_time_savings':ratio<=.8,
           'structured_error_noninferiority':novel['error']<=bg['error']+.02,
           'structured_coverage_risk':nonnull(novel,.1,.5),
           'known_clean_coverage_risk':nonnull(k,.05,.7),
           'known_noisy_coverage_risk':nonnull(noise,.1,.5),
           'avoid_noisy_expansion':noise['expanded']<=.2,
           'broaden_on_structured_novel':novel['expanded']>=.7,
           'random_rejection':rnd['coverage']<=.1,
           'beyond_rejection':beyond['coverage']<=.1}
    risk_at={f:{p:{str(z):matched([r for r in rows if r['family']==f and r['policy']==p],z) for z in (.5,.7)} for p in POLICIES} for f in FAMILIES}
    summaries=dict(rows=len(rows),worlds=len(worlds),threshold=threshold,library=dict(base=len(base),broad_extra=len(broad),cold_build_ops=build,cold_build_s=build_s),
            families=fam,pooled=pooled,structured=comp,median_warm_time_ratio=ratio,
            candidate_gain=contrast(rows,'decision_engine','broad_guard','candidate_evals',True),
            novel_error_gain_vs_broad=contrast(main,'decision_engine','broad_guard','errors',True),
            novel_error_gain_vs_naive=contrast(main,'decision_engine','naive_stage','errors',True),
            matched_coverage=risk_at,gates=gates,full_gate=all(gates.values()))
    dump(out/'summary.json',summaries);print(gates)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--mode',choices=['dev','eval'],required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--lock',type=Path);args=ap.parse_args()
    if args.mode=='eval' and not args.lock:ap.error('eval requires committed development lock')
    args.output.mkdir(parents=True,exist_ok=False)
    b,p,g,build,elapsed=measured_library()
    if args.mode=='dev':dev(b,p,g,args.output)
    else:evaluate(b,p,g,build,elapsed,args.output,json.loads(args.lock.read_text()))
if __name__=='__main__':main()
