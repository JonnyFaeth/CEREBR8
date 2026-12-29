"""021: ask deliberately disconfirming questions without seeing their answers."""
import platform
from random import Random
from math import pi,sin,cos,tanh,exp
from statistics import mean
import numpy as np
from .rra_aware_verification import metrics,qualify,upper,THRESHOLDS,basis as basis18
from .rra_continuous import System,rmse
from .rra_verification import evaluate10,quantile
from .rra_sysid import acquire
from .rra_abstraction import write_run
SPLITS={"development":range(2100,2112),"calibration":range(2112,2124),"evaluation":range(2124,2148)}
CLASSES=("cubic","wave")
POLICIES=("random","variance","consensus","disagreement")
def basis(q,cls):
    x,u=q
    if cls=="cubic":return (1,x,u,x**3,u**3,x*u)
    if cls=="wave":return (1,x,u,sin(pi*(x+u)),cos(pi*(x-u)),x*u)
    if cls=="poly2":return (1,x,u,x*x,u*u,x*u)
    return basis18(q,cls)
def make_world(rng,cls,k,sigma,shift,split):
    a,b,c,d,e,h=[rng.uniform(-.65,.65) for _ in range(6)]
    if k<4:
        if cls=="cubic":z=lambda x,u:x**3;w=lambda x,u:u**3
        else:z=lambda x,u:sin(pi*(x+u));w=lambda x,u:cos(pi*(x-u))
        if k==0:f=lambda x,u:a+b*x+c*u+d*z(x,u)
        elif k==1:f=lambda x,u:b*x+c*u+e*w(x,u)+h*x*u
        elif k==2:f=lambda x,u:a+d*z(x,u)+e*w(x,u)+h*x*u
        else:f=lambda x,u:a+b*x+c*u+d*z(x,u)+e*w(x,u)+h*x*u
    elif split=="development":
        if k==4:f=lambda x,u:sin(5*x*u+a)+.3*u
        else:f=lambda x,u:tanh(5*(x-u))+.2*x
    elif split=="calibration":
        if k==4:f=lambda x,u:cos(5*u+x)+.2*x
        else:f=lambda x,u:1.4*x**3/(1+x*x)+.4*u*u
    else:
        if k==4:f=lambda x,u:1.2*sin(5*x+2*u)+.2*u
        else:f=lambda x,u:1.1*exp(-4*(x+u)**2)+.4*x*u*u
    # Stress formula families deliberately distinct from 018.
    if k>=4:
        if split=="development":f=(lambda x,u:1.1*cos(4*x*u)+.2*u) if k==4 else (lambda x,u:1.2*tanh(4*x+3*u)+.2*x*x)
        elif split=="calibration":f=(lambda x,u:.8*sin(7*u-2*x)+.4*x) if k==4 else (lambda x,u:1.2/(.4+(x+u)**2)-.4)
        else:f=(lambda x,u:1.1*tanh(5*x*u)+.3*u*u) if k==4 else (lambda x,u:1.3*cos(4*x-3*u)+.2*x*u*u)
    def pts(n,r):return tuple((rng.uniform(-r,r),rng.uniform(-r,r)) for _ in range(n))
    def noisy(qs):return tuple(f(*q)+rng.gauss(0,sigma) for q in qs)
    pool=pts(48,1) if not shift else tuple((rng.uniform(-.45,1),rng.uniform(-1,.45)) for _ in range(48))
    val=pts(24,1);ch=tuple((sx*rng.uniform(0,1.5),su*rng.uniform(0,1.5)) for sx,su in ((-1,-1),(-1,1),(1,-1),(1,1)) for _ in range(24))
    test=pts(24,1.25);roll=tuple((rng.uniform(-.5,.5),tuple(rng.uniform(-1,1) for _ in range(12))) for _ in range(3))
    return System(str(k),sigma,pool,noisy(pool),val,noisy(val),test,roll,f),ch,noisy(ch)
def choose_queries(policy,variance,disagreement,seed):
    rng=Random(seed);out=[]
    for i in range(0,96,24):
        ix=list(range(i,i+24))
        if policy=="random":ids=rng.sample(ix,3)
        else:
            score=variance if policy=="variance" else disagreement
            ids=sorted(ix,key=lambda j:(score[j] if policy=="consensus" else -score[j],j))[:3]
        out.extend(ids)
    return out
def fit_committee(s,cls,ch,seed):
    X=np.array([basis(q,cls) for q in s.pool]);select=acquire(X,18,seed,"active");y=np.asarray(s.vals)[select]
    members=[];models=[]
    for c in (cls,"poly2","rbf","rational"):
        x=np.array([basis(s.pool[i],c) for i in select]);A=np.linalg.inv(x.T@x+.1*np.eye(6));coeff=A@x.T@y
        models.append((c,coeff,A));members.append(np.array([basis(q,c) for q in ch])@coeff)
    _,coef,A=models[0];v=np.array([basis(q,cls) for q in ch])
    return lambda q:float(np.asarray(basis(q,cls))@coef),select,np.einsum("ij,jk,ik->i",v,A,v),np.std(members,axis=0),coef
def base_rows(seed,split):
    rng=Random(seed)
    for cls in CLASSES:
        for sigma in (.03,.14):
            for shift in (0,1):
                for k in range(6):
                    s,ch,cy=make_world(rng,cls,k,sigma,shift,split);qseed=rng.randrange(2**32)
                    p,sel,var,dis,c=fit_committee(s,cls,ch,qseed)
                    res=[abs(p(q)-y) for q,y in zip(s.validation,s.val_y)];vr=rmse(res[:12],[0]*12);half=quantile(res[12:])
                    try:good,der,roll=evaluate10(p,s)
                    except (OverflowError,ValueError):good,der,roll=0,1e6,1e6
                    if not np.isfinite(roll):good,roll=0,1e6
                    for pol in POLICIES:
                        ix=choose_queries(pol,var,dis,qseed);cr=rmse([p(ch[i]) for i in ix],[cy[i] for i in ix])
                        yield dict(seed=seed,split=split,cls=cls,noise=sigma,shift=shift,kind=k,stress=int(k>=4),policy=pol,
                            score=max(vr/(.1+sigma),half/(.2+2*sigma),cr/(.15+sigma)),iid_rmse=vr,halfwidth=half,challenge_rmse=cr,
                            correct=good,der_rmse=der,roll_rmse=roll,train_selected=";".join(map(str,sel)),
                            query_selected=";".join(map(str,ix)),mean_disagreement=float(np.mean(dis[ix])),mean_leverage=float(np.mean(var[ix])),
                            labels=54,fits=4,score_evaluations=96*4+96+18*8,coefficients=";".join(map(str,c)))
def gate(r,t,kind):
    return dict(**r,threshold=t,gate_type=kind,accepted=int(t is not None and r["score"]<=t))
def choose_threshold(dev):
    scored=[(t,metrics([gate(r,t,"dev") for r in dev])) for t in THRESHOLDS]
    eligible=[(t,m) for t,m in scored if qualify(m)]
    candidates=eligible or [(t,m) for t,m in scored if m["risk"] is not None and m["risk"]<=.05 and m["accept_rate"]>=.1]
    return min(candidates,key=lambda p:(-p[1]["correct_accept"],p[0]))[0] if candidates else None,bool(eligible),{str(t):m for t,m in scored}
def experiment21(output):
    bases={sp:[r for s in seeds for r in base_rows(s,sp)] for sp,seeds in SPLITS.items()}
    ts={};eligible={};sweep={}
    for c in CLASSES:
        for p in POLICIES:
            key=c+"_"+p;ts[key],eligible[key],sweep[key]=choose_threshold([r for r in bases["development"] if r["cls"]==c and r["policy"]==p])
    rows=[];summ={};passed=True;comparisons={}
    for sp,base in bases.items():
        summ[sp]={}
        for c in CLASSES:
            out={}
            for p in POLICIES:
                key=c+"_"+p;q=[r for r in base if r["cls"]==c and r["policy"]==p]
                for kind,t in (("fixed",1.1),("dev",ts[key])):
                    rs=[gate(r,t,kind) for r in q];rows.extend(rs);m=metrics(rs);m["upper"]=upper(rs);m["pass"]=qualify(m) and (sp!="evaluation" or m["upper"]<=.1)
                    m["cells"]={f"{n}_{s}":metrics([r for r in rs if r["noise"]==n and r["shift"]==s]) for n in (.03,.14) for s in (0,1)}
                    out[p+"_"+kind]=m
                    if p=="disagreement" and kind=="dev":passed=passed and m["pass"] and eligible[key]
            summ[sp][c]=out
            if sp=="evaluation":
                a,b=out["disagreement_dev"],out["random_dev"]
                ok=a["risk"] is not None and b["risk"] is not None and a["risk"]<=b["risk"] and a["inlib"]>=b["inlib"]-.05
                comparisons[c]=ok;passed=passed and ok
    return write_run(output,rows,dict(protocol="RRA-021",python=platform.python_version(),summary=dict(thresholds=ts,eligible=eligible,sweeps=sweep,splits=summ,comparison=comparisons,h21=passed)))
