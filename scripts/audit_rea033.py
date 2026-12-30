"""Separate REA-033 archive calculation; no import of learner or runner."""
import argparse,gzip,hashlib,json,math,statistics
from pathlib import Path

def read(p):
    with gzip.open(p,'rt') as f:return [json.loads(l) for l in f]
def close(a,b):return math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-10)
def check_world(w,base,broad):
    pairs=w['pairs'];assert len(pairs)==16 and all(len(pair)==2 and pair[0][0]==pair[1][0] for pair in pairs)
    xs=[p[0][0] for p in pairs];ts=[x for x,_ in w['triage']];vs=[x for x,_ in w['verify']];test=w['test']
    assert len(set(xs+ts+vs+test))==96 and list(map(len,(xs,ts,vs,test)))==[16,8,8,64]
    assert all(0<=x<128 and y in (0,1) for x,y in [a for pair in pairs for a in pair]+w['triage']+w['verify'])
    t=int(w['truth'],16);f=w['family']
    if f.startswith('base') or f=='heterogeneous':assert t in base
    elif f.startswith('broad'):assert t in broad
    else:assert t not in base and t not in broad
    if f in ('base_clean','broad_clean','beyond_broad','random'):
        assert all(t>>x&1==y for x,y in [a for pair in pairs for a in pair]+w['triage']+w['verify'])
def fit_rank(masks,labels):
    # Explicitly create masks of agreeing input constraints for first/second observations;
    # score all rows and sort, independent from heap top-k implementation.
    seen=set();c0=c1=y0=y1=0
    for x,y in labels:
        bit=1<<x
        if x in seen:c1+=bit;y1+=bit*y
        else:c0+=bit;y0+=bit*y;seen.add(x)
    return sorted((((m^y0)&c0).bit_count()+((m^y1)&c1).bit_count(),m) for m in masks)[:256]
def model(groups,p):
    g=[a for a in groups if a];best=min(n for a in g for n,_ in a)
    vals=[(m,math.exp((n-best)*math.log(p/(1-p)))/len(a)) for a in g for n,m in a];total=math.fsum(v for m,v in vals)
    return [(m,v/total) for m,v in vals],best
def predict(e,xs):return [round(math.fsum(v for m,v in e if m>>x&1),12) for x in xs]
def diagnostic(w,base):
    c=sum(p[0][1]!=p[1][1] for p in w['pairs']);d=min(.455,(c+.5)/18)
    p=min(.35,max(.02,(1-math.sqrt(1-2*d))/2))
    fit=fit_rank(base,[l for pair in w['pairs'] for l in pair]);e,best=model([fit],p)
    votes=predict(e,[x for x,y in w['triage']])
    am=(best-c)/max(1,2*(16-c));expected_agree=p*p/((1-p)**2+p*p)
    rate=sum((q>=.5)!=bool(y) for q,(_,y) in zip(votes,w['triage']))/8
    expect=sum(p+(1-2*p)*min(q,1-q) for q in votes)/8
    score=round(max(0.,am-expected_agree)+max(0.,rate-expect),12)
    return p,c,dict(initial_best=best,score=score,agreement_misfit=am,triage_error=rate,triage_expected_error=expect,triage_probs=votes,initial_candidate_evals=len(base),initial_vote_evals=8*len(e))
def truth_scores(w,pp,ad):
    t=int(w['truth'],16);ty=[t>>x&1 for x in w['test']];err=[(q>=.5)!=bool(y) for q,y in zip(pp,ty)]
    return dict(n=64,errors=sum(err),accepted=sum(ad),wrong=sum(e and a for e,a in zip(err,ad)),
        y=hex(sum(y<<i for i,y in enumerate(ty))),admission=hex(sum(int(a)<<i for i,a in enumerate(ad))),brier_sum=sum((p-y)**2 for p,y in zip(pp,ty)))
def final_model(w,base,broad,p):
    labels=[r for pair in w['pairs'] for r in pair]+w['triage'];br=fit_rank(base,labels);sr=fit_rank(broad,labels)
    out={}
    for expand in (False,True):
        e,b=model([br,sr if expand else []],p);pp=predict(e,w['test']);vp=predict(e,[x for x,y in w['verify']])
        loss=sum(-math.log(max(1e-12,(p+(1-2*p)*q) if y else 1-(p+(1-2*p)*q))) for q,(_,y) in zip(vp,w['verify']))/8
        ut=b/40>p+.15;uv=loss>math.log(2)
        out[expand]=dict(ens=e,best=b,pp=pp,vp=vp,loss=loss,ut=ut,uv=uv,evals=len(base)+(len(broad) if expand else 0),votes=len(e)*72)
    return out
def check_diag(a,b):
    for k,v in a.items():
        if isinstance(v,list):assert all(close(x,y) for x,y in zip(v,b[k])) and len(v)==len(b[k])
        else:assert close(v,b[k])
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ar=ap.parse_args();rt=Path(__file__).resolve().parents[1]/'experiments/rea'
    with gzip.open(rt/'rea032b/library.json.gz','rt') as f:lib=json.load(f)
    base=[int(x,16) for x in lib['base']];broad=[int(x,16) for x in lib['broad_extra' if 'broad_extra' in lib else 'broad']];bs=set(base);gs=set(broad)
    dev=rt/'rea033_dev';ev=rt/'rea033';lock=json.loads((dev/'threshold_lock.json').read_text())
    dw=read(dev/'dev_worlds.jsonl.gz');dr=read(dev/'dev_records.jsonl.gz');ew=read(ev/'worlds.jsonl.gz');rows=read(ev/'runs.jsonl.gz');assert len(dw)==len(dr)==112 and len(ew)==280 and len(rows)==1680
    assert len({w['seed'] for w in dw+ew})==392 and max(w['seed'] for w in dw)<min(w['seed'] for w in ew)
    for w,r in zip(dw,dr):
        check_world(w,bs,gs);assert r['seed']==w['seed'];p,c,d=diagnostic(w,base);assert close(p,r['noise_est']) and c==r['conflicts'];check_diag(d,r['diag'])
        fm=final_model(w,base,broad,p)
        for exp,m in fm.items():
            a=[not(m['ut'] or m['uv']) and max(q,1-q)>=.9 for q in m['pp']]
            s=truth_scores(w,m['pp'],a);u=r['arms'][str(exp)]
            for k,v in s.items():
                if isinstance(v,str):assert u[k]==v
                else:assert close(u[k],v)
            work=m['evals']+len(base);assert u['work']==work
            loss=(s['wrong']+.15*(64-s['accepted'])+.25*s['errors'])/64+.02*work/(len(base)+len(broad))
            assert close(loss,u['loss'])
    losses={t:statistics.mean(r['arms'][str(r['diag']['score']>=float(t))]['loss'] for r in dr) for t in lock['threshold_losses']}
    assert losses==lock['threshold_losses'];assert float(min(losses,key=lambda t:(losses[t],-float(t))))==lock['threshold']
    keyed={(r['seed'],r['policy']):r for r in rows};assert len(keyed)==1680
    pols=('base_no_guard','base_guard','broad_guard','naive_stage','decision_engine','decision_no_guard')
    for w in ew:
        check_world(w,bs,gs);p,c,d=diagnostic(w,base);fm=final_model(w,base,broad,p)
        for pol in pols:
            r=keyed[(w['seed'],pol)];staged=pol in ('naive_stage','decision_engine','decision_no_guard');guard=pol not in ('base_no_guard','decision_no_guard')
            exp=pol=='broad_guard' or (pol=='naive_stage' and d['initial_best']>=2) or (pol.startswith('decision_') and d['score']>=lock['threshold'])
            m=fm[exp];assert exp==r['expanded'] and close(p,r['noise_est']) and c==r['conflicts']
            if staged:check_diag(d,r['diag'])
            else:assert r['diag'] is None
            assert all(close(a,b) for a,b in zip(m['pp'],r['probs'])) and all(close(a,b) for a,b in zip(m['vp'],r['verify_probs']))
            assert close(m['loss'],r['validation_loss']) and m['best']==r['best_mismatch'] and m['ut']==r['train_unknown'] and m['uv']==r['check_unknown']
            unknown=guard and (m['ut'] or m['uv']);assert unknown==r['unknown']
            ad=[not unknown and max(q,1-q)>=.9 for q in r['probs']];s=truth_scores(w,r['probs'],ad)
            for k,v in s.items():
                if isinstance(v,str):assert v==r[k]
                else:assert close(v,r[k])
            evs=m['evals']+(len(base) if staged else 0);vs=m['votes']+(d['initial_vote_evals'] if staged else 0)
            assert r['candidate_evals']==evs and r['vote_evals']==vs and r['work']==evs+vs and r['candidate_count']==len(m['ens'])
            assert r['true_retained']==(int(w['truth'],16) in {a for a,b in m['ens']})
    s=json.loads((ev/'summary.json').read_text())
    for f,ps in s['families'].items():
        for p,m in ps.items():
            rr=[r for r in rows if r['family']==f and r['policy']==p];N=sum(r['n'] for r in rr);A=sum(r['accepted'] for r in rr);W=sum(r['wrong'] for r in rr)
            assert m['error']==sum(r['errors'] for r in rr)/N and m['coverage']==A/N and m['risk']==(W/A if A else None)
    ratio=statistics.median(r['elapsed_s']/keyed[(r['seed'],'broad_guard')]['elapsed_s'] for r in rows if r['policy']=='decision_engine')
    assert ratio==s['median_warm_time_ratio']
    out=dict(development_worlds=len(dw),threshold_losses_checked=len(losses),evaluation_worlds=len(ew),evaluation_rows=len(rows),
       final_probabilities_checked=len(rows)*72,initial_diagnostic_worlds=len(dw)+len(ew),
       policy_costs_and_metrics_verified=True,scope='Internal independent archive calculation, not external replication')
    ar.output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
if __name__=='__main__':main()
