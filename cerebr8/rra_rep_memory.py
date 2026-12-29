"""023: frozen source-only composition archive and disagreement query search."""
import csv,json,platform
from pathlib import Path
from collections import defaultdict
from random import Random
from statistics import mean
import numpy as np
from .rra_grammar import depth,nodes,expr,eval_ast,random_ast,mutate,monomials,featurize,rollout
from .rra_aware_verification import metrics,qualify,upper
from .rra_verification import quantile
from .rra_abstraction import write_run
POLICIES=("static","random","feedback","disagreement","memory_random","memory_disagreement")
SPLITS={"calibration":range(2310,2318),"evaluation":range(2320,2336)}
def canonical(t):
    if isinstance(t,str):return t
    op=t[0];children=[canonical(c) for c in t[1:]]
    if op in ("add","mul"):children.sort(key=expr)
    return (op,*children)
def subtrees(t):
    if isinstance(t,str):return []
    return [t]+[q for child in t[1:] for q in subtrees(child)]
def truth(source,k,rng):
    a,b,c,d=rng.uniform(-.35,.35,4);e=rng.choice((-1,1))*rng.uniform(.65,1.1)
    if source:
        if k==0:g=lambda x,u:np.sin(np.pi*(x+u));exact=("sin",("add","x","u"))
        elif k==1:g=lambda x,u:np.tanh(2*x*u);exact=("tanh",("mul","x","u"))
        else:g=lambda x,u:1/(.4+(x-u)**2);exact=None
    else:
        if k==0:g=lambda x,u:np.tanh(2*np.sin(np.pi*(x+u)));exact=("tanh",("sin",("add","x","u")))
        elif k==1:g=lambda x,u:np.cos(np.pi*np.tanh(2*x*u));exact=("cos",("tanh",("mul","x","u")))
        elif k==2:g=lambda x,u:np.cos(np.pi*x*u**2);exact=("cos",("mul","x",("sq","u")))
        else:g=lambda x,u:1/(.35+(x+.45*u)**2);exact=None
    return lambda x,u:a+b*x+c*u+d*x*u+e*g(x,u),g,canonical(exact) if exact else None
def world(source,seed,k,i):
    rng=np.random.default_rng(seed*100+i);f,g,exact=truth(source,k,rng);sigma=(.03,.10)[i%2]
    def pts(n,r):return rng.uniform(-r,r,(n,2))
    def labels(q):return np.asarray(f(q[:,0],q[:,1]))+rng.normal(0,sigma,len(q))
    tr=pts(24,.8);sel=pts(24 if source else 12,1)
    pool=np.concatenate([rng.uniform(0,1.25,(24,2))*np.asarray(sign) for sign in ((-1,-1),(-1,1),(1,-1),(1,1))])
    iid=pts(24,1);ch=pts(12,1.5);test=pts(48,1.25);probe=pts(64,1.5)
    rolls=[(rng.uniform(-.5,.5),rng.uniform(-1,1,12)) for _ in range(3)]
    return tr,labels(tr),sel,labels(sel),pool,labels(pool),iid,labels(iid),ch,labels(ch),test,probe,rolls,f,g,exact,sigma
def proposal(rng,seen,policy,i,best,archive,limit=32):
    if policy=="static":return monomials()[i],True
    memory=policy.startswith("memory") and bool(archive)
    for attempt in range(10000):
        if memory and i<8:
            t=archive[i%len(archive)] if attempt==0 else mutate(rng,rng.choice(archive))
        elif policy not in ("static","random","source") and i>=16 and best is not None and rng.random()<.8:
            t=mutate(rng,rng.choice(archive) if memory and rng.random()<.5 else best)
        else:t=random_ast(rng,rng.choice((1,2,3,4)))
        t=canonical(t)
        if 0<depth(t)<=4 and expr(t) not in seen:return t,False
    raise RuntimeError("candidate grammar exhausted")
def candidate(train,ty,t,poly):
    X=featurize(train,t,poly);c=np.linalg.solve(X.T@X+.05*np.eye(5),X.T@ty)
    return dict(t=t,poly=poly,c=c,s=f"mono({t[0]},{t[1]})" if poly else expr(t),
        n=2*sum(t)-1 if poly else nodes(t))
def pred(c,q):return featurize(q,c["t"],c["poly"])@c["c"]
def rank(c):return c["mse"],c["n"],c["s"]
def selection(c,x,y):
    c["mse"]=float(np.mean((pred(c,x)-y)**2));return c["n"]*len(y)
def query_ids(policy,models,pool,seed):
    rng=Random(seed);use_dis=policy in ("disagreement","memory_disagreement")
    score=np.std([pred(c,pool) for c in sorted(models,key=rank)[:6]],axis=0) if use_dis else np.zeros(96)
    ids=[]
    for i in range(0,96,24):
        ix=list(range(i,i+24))
        ids.extend(sorted(ix,key=lambda k:(-score[k],k))[:3] if use_dis else rng.sample(ix,3))
    cost=sum(c["n"]*len(pool) for c in sorted(models,key=rank)[:6]) if use_dis else 0
    return ids,cost
def search(train,ty,sel,sy,pool,reveal,policy,seed,archive=(),source=False):
    rng=Random(seed);seen=set();models=[];cost=0;queries=[];initial=[]
    n=96 if source else 32
    if archive:
        j=seed%len(archive);archive=archive[j:]+archive[:j]
    for i in range(n):
        if i==16 and not source:
            queries,querycost=query_ids(policy,models,pool,seed);cost+=querycost
            sel=np.concatenate([sel,pool[queries]]);sy=np.concatenate([sy,np.array([reveal(j) for j in queries])])
            for c in models:cost+=selection(c,sel,sy)
        best=min(models,key=rank)["t"] if models else None
        t,poly=proposal(rng,seen,"source" if source else policy,i,best,archive,n)
        c=candidate(train,ty,t,poly);seen.add(c["s"]);cost+=c["n"]*len(ty)+selection(c,sel,sy)
        if i<16:initial.append(c["mse"])
        models.append(c)
    best=min(models,key=rank)
    history=[dict(expression=c["s"],nodes=c["n"],mse=c["mse"],initial_mse=initial[i] if i<len(initial) else None) for i,c in enumerate(models)]
    return best,dict(history=json.dumps(history,separators=(",",":")),query_selected=";".join(map(str,queries)),fits=len(models),feature_cost=cost,
       score_evaluations=96*6 if policy in ("disagreement","memory_disagreement") else 0,chosen=best["s"],coefficient=";".join(map(str,best["c"])),selection_mse=best["mse"])
def audit(c,iid,iy,ch,cy,sigma):
    res=abs(pred(c,iid)-iy);vr=float(np.sqrt(np.mean(res[:12]**2)));q=quantile(res[12:]);cr=float(np.sqrt(np.mean((pred(c,ch)-cy)**2)))
    gate_score=max(vr/(.1+sigma),q/(.2+2*sigma),cr/(.15+sigma))
    return dict(accepted=int(gate_score<=1.1),gate_score=gate_score,iid_rmse=vr,halfwidth=q,challenge_rmse=cr)
def evaluate(c,test,probe,rolls,f,g,exact,archive):
    p=lambda q:pred(c,q)
    der=float(np.sqrt(np.mean((p(test)-f(test[:,0],test[:,1]))**2)));rm,div=rollout(p,f,rolls)
    structural=int(exact is not None and not c["poly"] and c["t"]==exact)
    nonlinear=featurize(probe,c["t"],c["poly"])[:,-1];sem=int(float(np.max(abs(nonlinear-g(probe[:,0],probe[:,1]))))<=1e-8)
    trees=set(expr(t) for t in subtrees(c["t"])) if not c["poly"] else set()
    reuse=int(any(depth(t)>=2 and expr(t) in trees for t in archive))
    return dict(test_rmse=der,roll_rmse=rm,divergences=div,correct=int(der<=.15 and rm<=.1 and div==0),structural=structural,semantic=sem,reuse=reuse,
       depth=0 if c["poly"] else depth(c["t"]))
def archive_sources(output):
    records=[];entries=defaultdict(list);trees={}
    for seed in range(2300,2308):
        for i in range(12):
            k=i//4;tr,ty,se,sy,pool,py,iid,iy,ch,cy,te,probe,ro,f,g,exact,sigma=world(True,seed,k,i)
            c,r=search(tr,ty,se,sy,pool,lambda _: (_ for _ in ()).throw(RuntimeError("no source query")),"source",seed*100+i,source=True)
            a=audit(c,iid,iy,ch,cy,sigma)
            if a["accepted"]:
                per={expr(t):t for t in subtrees(c["t"])}
                for name,t in per.items():
                    trees[name]=t;entries[name].append(dict(seed=seed,episode=i,gate_score=a["gate_score"],source_expression=c["s"]))
            ev=evaluate(c,te,probe,ro,f,g,exact,())
            records.append(dict(seed=seed,episode=i,family=k,stress=int(k==2),noise=sigma,labels=84,**r,**a,**ev))
    ranked=sorted(entries,key=lambda s:(-len(entries[s]),mean(v["gate_score"] for v in entries[s]),s))[:16]
    archive=[dict(expression=s,tree=trees[s],depth=depth(trees[s]),count=len(entries[s]),provenance=entries[s]) for s in ranked]
    p=Path(output);p.mkdir(parents=True,exist_ok=True)
    (p/"archive.json").write_text(json.dumps(archive,indent=2,allow_nan=False)+"\n")
    with (p/"source_worlds.csv").open("w",newline="") as h:
        w=csv.DictWriter(h,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    summary=dict(worlds=len(records),accepted=sum(r["accepted"] for r in records),false_accepted=sum(r["accepted"] and not r["correct"] for r in records),
          exact=sum(r["structural"] for r in records),source_fits=sum(r["fits"] for r in records),source_labels=sum(r["labels"] for r in records),
          source_feature_cost=sum(r["feature_cost"] for r in records),archive_n=len(archive),compound_n=sum(r["depth"]>=2 for r in archive))
    return archive,summary
def target_rows(split,seed,archive):
    trees=tuple(canonical(a["tree"]) for a in archive)
    for i in range(16):
        k=i//4;tr,ty,se,sy,pool,py,iid,iy,ch,cy,te,probe,ro,f,g,exact,sigma=world(False,seed,k,i)
        for policy in POLICIES:
            c,r=search(tr,ty,se,sy,pool,lambda j:py[j],policy,seed*100+i,trees if policy.startswith("memory") else ())
            a=audit(c,iid,iy,ch,cy,sigma);ev=evaluate(c,te,probe,ro,f,g,exact,trees)
            yield dict(split=split,seed=seed,episode=i,family=k,stress=int(k==3),noise=sigma,policy=policy,labels=84,**r,**a,**ev)
def summary23(rows,archive,source):
    out={}
    for sp in SPLITS:
        out[sp]={}
        for pol in POLICIES:
            rs=[r for r in rows if r["split"]==sp and r["policy"]==pol];m=metrics(rs);m["upper"]=upper(rs)
            rel=[r for r in rs if r["family"]<2];il=[r for r in rs if not r["stress"]]
            m.update(related_rmse=mean(r["test_rmse"] for r in rel),reuse=mean(r["reuse"] for r in rel),exact=sum(r["structural"] for r in il),semantic=sum(r["semantic"] for r in il),
                mean_feature_cost=mean(r["feature_cost"] for r in rs),mean_fits=mean(r["fits"] for r in rs),
                families={str(k):dict(n=sum(r["family"]==k for r in rs),rmse=mean(r["test_rmse"] for r in rs if r["family"]==k),
                    exact=sum(r["structural"] for r in rs if r["family"]==k),semantic=sum(r["semantic"] for r in rs if r["family"]==k)) for k in range(4)})
            out[sp][pol]=m
    z=out["evaluation"];a,b=z["memory_disagreement"],z["random"]
    improve=all(a["families"][str(k)]["rmse"]<=.9*b["families"][str(k)]["rmse"] for k in (0,1)) and a["families"]["2"]["rmse"]<=1.1*b["families"]["2"]["rmse"]
    compare=a["related_rmse"]<min(z[p]["related_rmse"] for p in ("feedback","disagreement"))
    qual=qualify(a) and a["upper"]<=.1 and a["inlib"]>=b["inlib"]-.05
    mem=len(archive)>=2 and a["reuse"]>=.25
    return dict(source=source,splits=out,invention_pass=improve,comparators_pass=compare,verification_pass=qual,memory_pass=mem,h23=improve and compare and qual and mem)
def experiment23(output):
    archive,source=archive_sources(output);rows=[r for sp,seeds in SPLITS.items() for seed in seeds for r in target_rows(sp,seed,archive)]
    return write_run(output,rows,dict(protocol="RRA-023",python=platform.python_version(),summary=summary23(rows,archive,source)))
