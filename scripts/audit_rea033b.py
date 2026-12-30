"""Independent batch-likelihood accounting and sampled acquisition audit (no learner import)."""
import argparse,gzip,hashlib,json,math,random,statistics
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
P=np.array([.01,.1,.2,.35])
K=len(P);N=64
STRUCTURED={'base_clean','base_noisy','broad_clean','broad_noisy','heterogeneous'}
BASELINES=('random_distinct','random_pairs','random_mixed','entropy','bald','diagnostic','brier_voi')
POLICIES=BASELINES+('hybrid',)
def read(p):
    if p.exists():
        with gzip.open(p,'rt') as f:return [json.loads(l) for l in f]
    manifest=json.loads((p.parent/'runs_archive.json').read_text());chunks=[]
    for part in manifest['parts']:
        b=(p.parent/part['file']).read_bytes();assert len(b)==part['bytes'] and hashlib.sha256(b).hexdigest()==part['sha256'];chunks.append(b)
    raw=b''.join(chunks);assert len(raw)==manifest['bytes'] and hashlib.sha256(raw).hexdigest()==manifest['sha256']
    return [json.loads(l) for l in gzip.decompress(raw).decode().splitlines()]
def eq(a,b):return bool(np.allclose(a,b,atol=2e-10,rtol=1e-9))
def entropy(p):
    p=np.clip(p,1e-15,1-1e-15);return -p*np.log2(p)-(1-p)*np.log2(1-p)
def batch(T,nb,history):
    # Rebuild likelihood from counts, rather than sequentially update joint weights.
    ones=np.zeros(N,dtype=int);zeros=np.zeros(N,dtype=int)
    for a in history:
        (ones if a['y'] else zeros)[a['x']]+=1
    mism=ones.sum()+T@(zeros-ones)
    L=len(history)
    W=P[None,:]**mism[:,None]*(1-P)[None,:]**(L-mism[:,None])
    W[:nb]/=3*nb*K;W[nb:]/=3*(len(T)-nb)*K
    q1=(1-P)**ones[:,None]*P**zeros[:,None];q0=P**ones[:,None]*(1-P)**zeros[:,None]
    z=np.prod((q1+q0)/2,axis=0)/(3*K);q=q1/(q1+q0)
    norm=W.sum()+z.sum();W/=norm;z/=norm
    group=np.stack([W[:nb].sum(axis=0),W[nb:].sum(axis=0),z])
    latent=T.T@W.sum(axis=1)+q@z
    observed=T.T@(W@(1-2*P))+np.sum(W*P)+(P+q*(1-2*P))@z
    return W,z,q,group,np.clip(latent,0,1),np.clip(observed,0,1)
def verify_world(w,base,broad):
    pool,verify,test=w['pool'],w['verify'],w['test'];assert [len(pool),len(verify),len(test)]==[32,8,24]
    assert set(pool+verify+test)==set(range(64)) and len(set(pool+verify+test))==64
    assert set(w['obs'])=={str(x) for x in pool};assert all(len(s)==3 and all(y in (0,1) for y in s) for s in w['obs'].values()) and len(w['verify_obs'])==8
    t=int(w['truth'],16)
    if w['family'].startswith('base') or w['family']=='heterogeneous':assert t in base
    elif w['family'].startswith('broad'):assert t in broad
    else:assert t not in base and t not in broad
    if w['p']==0 and w['heterogeneous_bit'] is None:
        assert all(y==t>>int(x)&1 for x,s in w['obs'].items() for y in s)
        assert all(y==t>>x&1 for x,y in zip(verify,w['verify_obs']))
def audit_row(w,r,T,nb):
    assert w['seed']==r['seed'] and w['family']==r['family'] and r['labels']==24 and r['verification_labels']==8
    tr=r['trace'];assert len(tr)==24
    counts={};rng=random.Random(w['seed']+7007);pool=w['pool']
    for j,a in enumerate(tr):
        x=a['x'];k=counts.get(x,0);assert x in pool and k<3 and a['visit']==k+1 and a['y']==w['obs'][str(x)][k]
        if j<4:assert x==pool[j] and a['score'] is None
        elif r['policy'].startswith('random'):
            unseen=[u for u in pool if not counts.get(u,0)];eligible=[u for u in pool if counts.get(u,0)<3];single=[u for u in pool if counts.get(u,0)==1]
            choices=unseen if r['policy']=='random_distinct' else (single or unseen) if r['policy']=='random_pairs' else eligible
            assert x==rng.choice(choices) and a['score'] is None
        else:assert a['score']['eligible']==sum(counts.get(u,0)<3 for u in pool) and a['score']['unseen']==sum(counts.get(u,0)==0 for u in pool)
        counts[x]=k+1
    assert r['unique']==len(counts) and r['repeats']==24-len(counts) and r['update_evals']==24*(len(T)+1)*K
    _,_,_,g,l,o=batch(T,nb,tr);pp=np.asarray(r['probs']);vp=np.asarray(r['verify_probs'])
    assert eq(g.sum(axis=1),r['groups']) and eq(g.sum(axis=0),r['noise_probs'])
    assert eq(pp,l[w['test']]) and eq(vp,o[w['verify']])
    yv=np.asarray(w['verify_obs']);vl=float(-np.log(np.maximum(1e-12,np.where(yv,o[w['verify']],1-o[w['verify']]))).mean())
    assert eq(vl,r['verify_loss'])
    unk=bool(g[2].sum()>=.5 or vl>math.log(2));assert unk==r['unknown']
    ad=np.logical_and(np.maximum(pp,1-pp)>=.9,not unk);assert np.array_equal(ad,r['admission'])
    truth=int(w['truth'],16);y=np.array([truth>>x&1 for x in w['test']]);err=(pp>=.5)!=y
    assert r['y']==hex(sum(int(v)<<i for i,v in enumerate(y)))
    assert r['errors']==int(err.sum()) and r['accepted']==int(ad.sum()) and r['wrong']==int((err&ad).sum()) and eq(r['brier_sum'],((pp-y)**2).sum())
def audit_choice(w,r,T,nb,j):
    # Hypothetical one-step posterior recomputation for each eligible action.
    # Independent predictive gain conditional on new label 0 or 1, rather than covariance.
    old=r['trace'][:j];counts={x:sum(a['x']==x for a in old) for x in w['pool']}
    eligible=[x for x in w['pool'] if counts[x]<3];unseen=[x for x in w['pool'] if counts[x]==0]
    _,_,_,mass,_,obs=batch(T,nb,old);a=r['trace'][j];policy=r['policy'];vals=[];details=[]
    for x in eligible:
        z=obs[x];h=float(entropy(z));bald=h-float((mass*entropy(P)).sum())
        _,_,_,g0,l0,_=batch(T,nb,old+[{'x':x,'y':0}])
        _,_,_,g1,l1,_=batch(T,nb,old+[{'x':x,'y':1}])
        # I(Y;G,R)=H(G,R)-E H(G,R|Y)
        def ce(g):
            v=g[g>0];return -float(np.sum(v*np.log2(v)))
        diag=max(0.,ce(mass)-(1-z)*ce(g0)-z*ce(g1))
        targets=[u for u in unseen if u!=x]
        brier=float(z*(1-z)*np.mean((l1[targets]-l0[targets])**2)) if targets and policy in ('hybrid','brier_voi') else 0.
        d={'entropy':h,'bald':max(0.,bald),'diagnostic':diag,'brier':brier}
        v=brier+r['alpha']*diag if policy=='hybrid' else brier if policy=='brier_voi' else d[policy]
        vals.append(v);details.append(d)
    i=eligible.index(a['x']);assert abs(vals[i]-max(vals))<2e-10
    assert eq(vals[i],a['score']['value'])
    for k,v in details[i].items():assert eq(v,a['score'][k])
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();root=Path(__file__).resolve().parents[1]/'experiments/rea'
    dv=root/'rea033b_dev';ev=root/'rea033b';lock=json.loads((dv/'lock.json').read_text());lib=json.loads((ev/'library.json').read_text())
    base=[int(x,16) for x in lib['base']];broad=[int(x,16) for x in lib['broad']];T=np.array([[(m>>i)&1 for i in range(N)] for m in base+broad],dtype=float)
    dw,dr,ew,er=read(dv/'worlds.jsonl.gz'),read(dv/'runs.jsonl.gz'),read(ev/'worlds.jsonl.gz'),read(ev/'runs.jsonl.gz')
    assert [len(dw),len(dr),len(ew),len(er)]==[56,672,168,1344]
    assert len({w['seed'] for w in dw+ew})==224 and max(w['seed'] for w in dw)<min(w['seed'] for w in ew)
    with threadpool_limits(limits=1):
        for ww,rr in ((dw,dr),(ew,er)):
            W={w['seed']:w for w in ww}
            for w in ww:verify_world(w,set(base),set(broad))
            for r in rr:audit_row(W[r['seed']],r,T,len(base))
        util={s:statistics.mean(r['brier_sum']/r['n']+.25*(r['wrong']+.15*(r['n']-r['accepted']))/r['n'] for r in dr if r['policy']=='hybrid' and r['alpha']==float(s)) for s in lock['utility']}
        assert util==lock['utility'] and float(min(util,key=lambda s:(util[s],float(s))))==lock['alpha']
        vals={p:sum(r['brier_sum'] for r in dr if r['policy']==p and r['family'] in STRUCTURED)/sum(r['n'] for r in dr if r['policy']==p and r['family'] in STRUCTURED) for p in BASELINES}
        assert vals==lock['dev_brier'] and min(vals,key=lambda p:(vals[p],p))==lock['comparator']
        # Sample one prespecified first eval world per family, all five active policies, actions 5 & 24.
        W={w['seed']:w for w in ew};checks=0
        for r in er:
            if r['seed']%1000==0 and not r['policy'].startswith('random'):
                for j in (4,23):audit_choice(W[r['seed']],r,T,len(base),j);checks+=1
    s=json.loads((ev/'summary.json').read_text())
    for f,M in s['families'].items():
        for p,m in M.items():
            rr=[r for r in er if r['family']==f and r['policy']==p];n=sum(r['n'] for r in rr);a0=sum(r['accepted'] for r in rr);w0=sum(r['wrong'] for r in rr)
            assert eq(m['brier'],sum(r['brier_sum'] for r in rr)/n) and m['error']==sum(r['errors'] for r in rr)/n and m['coverage']==a0/n and m['risk']==(w0/a0 if a0 else None)
    R={(r['seed'],r['policy']):r for r in er}
    ratio=statistics.median(r['elapsed_s']/R[(r['seed'],lock['comparator'])]['elapsed_s'] for r in er if r['policy']=='hybrid');assert ratio==s['median_time_ratio']
    out=dict(worlds=len(dw)+len(ew),rows=len(dr)+len(er),query_events_checked=(len(dr)+len(er))*24,
            final_probabilities_checked=(len(dr)+len(er))*32,independent_sampled_acquisition_objectives=checks,dev_lock_recalculated=True,
            scope='Internal independent batch likelihood and ledger accounting; sampled score checks, not external replication')
    a.output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
if __name__=='__main__':main()
