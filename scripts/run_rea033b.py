"""REA-033B equal-label-budget sequential observation experiment; lock dev before eval."""
import argparse,gzip,hashlib,json,math,random,statistics,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from threadpoolctl import threadpool_limits
from cerebr8.rea_voi import DOMAIN,NOISE,FAMILIES,library,make_world,Inference,choose,predict_and_verify

BASELINES=('random_distinct','random_pairs','random_mixed','entropy','bald','diagnostic','brier_voi')
POLICIES=BASELINES+('hybrid',)
ALPHAS=(0.,.01,.03,.1,.3)
DEV_N=8
EVAL_N=24
DEV_START=350000
EVAL_START=360000
STRUCTURED=('base_clean','base_noisy','broad_clean','broad_noisy','heterogeneous')
BUDGET=24

def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
def dumpz(p,arr):
    with gzip.GzipFile(filename='',fileobj=p.open('wb'),mode='wb',mtime=0) as z:
        for r in arr:z.write((json.dumps(r,sort_keys=True,separators=(',',':'))+'\n').encode())
def source_hash():
    a=Path(__file__);b=a.parents[1]/'cerebr8/rea_voi.py';return hashlib.sha256(a.read_bytes()+b.read_bytes()).hexdigest()
def generate(start,n,b,p,g):return [make_world(start+fi*1000+i,f,b,p,g) for fi,f in enumerate(FAMILIES) for i in range(n)]
def score(world,r):
    t=int(world['truth'],16);y=[t>>x&1 for x in world['test']]
    err=[int((p>=.5)!=bool(v)) for p,v in zip(r['probs'],y)];ad=r['admission']
    return dict(n=len(y),errors=sum(err),accepted=sum(ad),wrong=sum(e*a for e,a in zip(err,ad)),
                y=hex(sum(v<<i for i,v in enumerate(y))),brier_sum=sum((p-v)**2 for p,v in zip(r['probs'],y)))
def one(w,table,nbase,policy,alpha):
    t=time.perf_counter()
    mod=Inference(table,nbase);rng=random.Random(w['seed']+7007)
    trace=[]
    for j in range(BUDGET):
        if j<4:x,detail=w['pool'][j],None
        else:x,detail=choose(mod,policy,w['pool'],alpha,rng,j)
        k=int(mod.counts[x]);y=w['obs'][str(x)][k]
        assert k<3 and x in w['pool']
        trace.append(dict(x=x,visit=k+1,y=y,score=detail))
        mod.observe(x,y)
    r=predict_and_verify(mod,w['verify'],np.asarray(w['verify_obs']),w['test'])
    elapsed=time.perf_counter()-t
    return dict(seed=w['seed'],family=w['family'],policy=policy,alpha=alpha if policy=='hybrid' else None,
                trace=trace,labels=24,verification_labels=8,unique=int(np.count_nonzero(mod.counts)),repeats=24-int(np.count_nonzero(mod.counts)),
                elapsed_s=elapsed,**r,**score(w,r))
def metrics(rows):
    n=sum(r['n'] for r in rows);a=sum(r['accepted'] for r in rows);w=sum(r['wrong'] for r in rows)
    return dict(rows=len(rows),n=n,error=sum(r['errors'] for r in rows)/n,brier=sum(r['brier_sum'] for r in rows)/n,
                coverage=a/n,risk=w/a if a else None,accepted=a,wrong=w,mean_unique=statistics.mean(r['unique'] for r in rows),
                mean_repeats=statistics.mean(r['repeats'] for r in rows),null_mean=statistics.mean(r['groups'][2] for r in rows),
                unknown_rate=statistics.mean(r['unknown'] for r in rows),
                median_s=statistics.median(r['elapsed_s'] for r in rows),mean_update_evals=statistics.mean(r['update_evals'] for r in rows))
def utility(rows):
    # Development-only, equal world weights, risk/coverage loss not conditional on admission.
    return statistics.mean(r['brier_sum']/r['n']+.25*(r['wrong']+.15*(r['n']-r['accepted']))/r['n'] for r in rows)
def paired(rows,a,b):
    index={}
    for r in rows:index.setdefault((r['family'],r['seed']),{})[r['policy']]=r['brier_sum']
    groups={}
    for (f,s),d in index.items():groups.setdefault(f,[]).append((d[a],d[b]))
    def gain(p):return 1-sum(a for a,b in p)/sum(b for a,b in p)
    vals=[x for g in groups.values() for x in g];rng=random.Random(35077)
    draws=sorted(gain([rng.choice(g) for g in groups.values() for _ in g]) for _ in range(4000))
    return dict(point=gain(vals),lo=draws[100],hi=draws[3899],worlds=len(vals))
def matched(rows,c):
    vals=[]
    for r in rows:
        y=int(r['y'],16)
        for i,p in enumerate(r['probs']):vals.append((max(p,1-p) if not r['unknown'] else -1,r['seed'],i,int((p>=.5)!=bool(y>>i&1)),r['unknown']))
    vals.sort(key=lambda a:(-a[0],a[1],a[2]));k=math.ceil(c*len(vals));v=vals[:k]
    return dict(n=k,risk=sum(x[3] for x in v)/k,unknown_included=sum(x[4] for x in v))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--mode',choices=('dev','eval'),required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--lock',type=Path);args=ap.parse_args()
    if args.mode=='eval' and not args.lock:ap.error('eval requires committed lock')
    args.output.mkdir(parents=True,exist_ok=False)
    st=time.perf_counter();b,p,g=library();table=np.array([[(m>>x)&1 for x in range(DOMAIN)] for m in b+g],dtype=float);build=time.perf_counter()-st;primitive_count=len(p)
    with threadpool_limits(limits=1):
        if args.mode=='dev':
            worlds=generate(DEV_START,DEV_N,b,p,g);rows=[]
            for w in worlds:
                for policy in BASELINES:rows.append(one(w,table,len(b),policy,0.))
                for alpha in ALPHAS:rows.append(one(w,table,len(b),'hybrid',alpha))
            vals={str(a):utility([r for r in rows if r['policy']=='hybrid' and r['alpha']==a]) for a in ALPHAS}
            # Prefer lower weight in tie, including 0.
            alpha=min(ALPHAS,key=lambda a:(vals[str(a)],a))
            devb={p:metrics([r for r in rows if r['policy']==p and r['family'] in STRUCTURED])['brier'] for p in BASELINES}
            comparator=min(BASELINES,key=lambda p:(devb[p],p))
            # Remove timing from deterministic development artifacts; lock not dependent on timing.
            for r in rows:r.pop('elapsed_s')
            dumpz(args.output/'worlds.jsonl.gz',worlds);dumpz(args.output/'runs.jsonl.gz',rows)
            dump(args.output/'lock.json',dict(alpha=alpha,utility=vals,comparator=comparator,dev_brier=devb,worlds=len(worlds),source_sha256=source_hash()))
            print('lock',alpha,comparator,vals)
        else:
            lock=json.loads(args.lock.read_text());assert lock['source_sha256']==source_hash()
            alpha=lock['alpha'];comparator=lock['comparator'];assert alpha in ALPHAS and comparator in BASELINES
            worlds=generate(EVAL_START,EVAL_N,b,p,g);rows=[]
            for w in worlds:
                order=list(POLICIES);random.Random(w['seed']+90).shuffle(order)
                for policy in order:rows.append(one(w,table,len(b),policy,alpha))
            dumpz(args.output/'worlds.jsonl.gz',worlds);dumpz(args.output/'runs.jsonl.gz',rows)
            dump(args.output/'library.json',dict(base=[hex(x) for x in b],broad=[hex(x) for x in g],primitive=[hex(x) for x in p]))
            fam={f:{p:metrics([r for r in rows if r['family']==f and r['policy']==p]) for p in POLICIES} for f in FAMILIES}
            pooled={p:metrics([r for r in rows if r['policy']==p]) for p in POLICIES}
            subset=[r for r in rows if r['family'] in STRUCTURED];struct={p:metrics([r for r in subset if r['policy']==p]) for p in POLICIES}
            contrasts={p:paired(subset,'hybrid',p) for p in BASELINES}
            K={(r['seed'],r['policy']):r for r in rows}
            ratio=statistics.median(r['elapsed_s']/K[(r['seed'],comparator)]['elapsed_s'] for r in rows if r['policy']=='hybrid')
            h=struct['hybrid'];contrast=contrasts[comparator]
            best_eval=min(struct[p]['brier'] for p in BASELINES)
            def qual(m,coverage,risk):return m['coverage']>=coverage and m['risk'] is not None and m['risk']<=risk
            noisy=[r for r in rows if r['family'] in ('base_noisy','broad_noisy') and r['policy']=='hybrid']
            noisybase=[r for r in rows if r['family'] in ('base_noisy','broad_noisy') and r['policy']==comparator]
            gates={'primary_brier_gain':contrast['point']>=.05 and contrast['lo']>0,
                   'strong_baseline_noninferiority':h['brier']<=best_eval+.005,
                   'structured_risk_coverage':qual(h,.5,.1),
                   'noisy_brier_noninferiority':metrics(noisy)['brier']<=metrics(noisybase)['brier']+.005,
                   'random_rejection':fam['random']['hybrid']['coverage']<=.1,
                   'beyond_rejection':fam['beyond_broad']['hybrid']['coverage']<=.1,
                   'warm_time_bound':ratio<=1.2}
            coverage={f:{p:{str(z):matched([r for r in rows if r['family']==f and r['policy']==p],z) for z in (.5,.7)} for p in POLICIES} for f in FAMILIES}
            # Audit diagnoses against simulated source; never given to acquisition.
            diagnoses={}
            W={w['seed']:w for w in worlds}
            for p in POLICIES:
                rr=[r for r in rows if r['policy']==p]
                rates={}
                for f,true_group in [('base_clean',0),('base_noisy',0),('broad_clean',1),('broad_noisy',1),('random',2),('heterogeneous',0)]:
                    ss=[r for r in rr if r['family']==f];rates[f]=statistics.mean(int(np.argmax(r['groups']))==true_group for r in ss)
                matched_noise=[r for r in rr if r['family']!='heterogeneous']
                diagnoses[p]={'top_group_accuracy_by_family':rates,'noise_mae':statistics.mean(abs(float(np.dot(r['noise_probs'],NOISE))-W[r['seed']]['p']) for r in matched_noise)}
            dump(args.output/'summary.json',dict(rows=len(rows),worlds=len(worlds),alpha=alpha,comparator=comparator,library={'base':len(b),'broad':len(g),'primitive':primitive_count,'cold_setup_s':build},
                 structured=struct,pooled=pooled,families=fam,contrasts=contrasts,median_time_ratio=ratio,matched_coverage=coverage,diagnoses=diagnoses,gates=gates,full_gate=all(gates.values())))
            print(gates)
if __name__=='__main__':main()
