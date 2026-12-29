"""018: class-aware threshold selection on development worlds only."""
from collections import defaultdict
from math import exp,sin,cos,tanh,sqrt
from random import Random
from statistics import mean,median
import platform
import numpy as np
from .rra_continuous import System,rmse
from .rra_verification import evaluate10,quantile
from .rra_abstraction import write_run

SPLITS={"development":range(1800,1812),"calibration":range(1812,1824),"evaluation":range(1824,1848)}
CLASSES=("rbf","rational")
THRESHOLDS=[i/10 for i in range(4,17)]
def basis(q,cls):
    x,u=q
    if cls=="rbf":return np.array([1,x,u,exp(-3*(x-.35)**2),exp(-3*(u+.35)**2),x*u])
    if cls=="rational":return np.array([1,x,u,x/(.4+x*x),1/(1+2*u*u),x*u])
    raise ValueError(cls)
def make_world(rng,cls,k,sigma,shift,split):
    a,b,c,d,e,h=[rng.uniform(-.8,.8) for _ in range(6)]
    if k<4:
        if cls=="rbf":
            z=lambda x:exp(-3*(x-.35)**2);w=lambda u:exp(-3*(u+.35)**2)
        else:
            z=lambda x:x/(.4+x*x);w=lambda u:1/(1+2*u*u)
        if k==0:f=lambda x,u:a+b*x+c*u+d*z(x)
        elif k==1:f=lambda x,u:b*x+c*u+e*w(u)+h*x*u
        elif k==2:f=lambda x,u:a+d*z(x)+e*w(u)+h*x*u
        else:f=lambda x,u:a+b*x+c*u+d*z(x)+e*w(u)+h*x*u
    elif split=="development":
        if k==4:f=lambda x,u:sin(5*x*u+a)+.3*u
        else:f=lambda x,u:tanh(5*(x-u))+.2*x
    elif split=="calibration":
        if k==4:f=lambda x,u:cos(5*u+x)+.2*x
        else:f=lambda x,u:1.4*x**3/(1+x*x)+.4*u*u
    else:
        if k==4:f=lambda x,u:1.2*sin(5*x+2*u)+.2*u
        else:f=lambda x,u:1.1*exp(-4*(x+u)**2)+.4*x*u*u
    def pts(n,r):return tuple((rng.uniform(-r,r),rng.uniform(-r,r)) for _ in range(n))
    def noisy(qs):return tuple(f(*q)+rng.gauss(0,sigma) for q in qs)
    pool=pts(48,1) if not shift else tuple((rng.uniform(-.45,1),rng.uniform(-1,.45)) for _ in range(48))
    val=pts(24,1);ch=pts(12,1.5);test=pts(24,1.25)
    roll=tuple((rng.uniform(-.5,.5),tuple(rng.uniform(-1,1) for _ in range(12))) for _ in range(3))
    return System(str(k),sigma,pool,noisy(pool),val,noisy(val),test,roll,f),ch,noisy(ch)
def fit(s,cls,seed):
    rng=Random(seed);X=np.array([basis(q,cls) for q in s.pool]);A=10*np.eye(6);b=np.zeros(6);remaining=list(range(48));selected=[]
    for _ in range(18):
        ids=rng.sample(remaining,8);v=X[ids];i=ids[int(np.argmax(np.einsum("ij,jk,ik->i",v,A,v)))]
        q=X[i];w=A@q;A-=np.outer(w,w)/(1+q@w);b+=q*s.vals[i];remaining.remove(i);selected.append(i)
    c=A@b
    return lambda q:float(basis(q,cls)@c),A,selected,c
def base_rows(seed,split):
    rng=Random(seed)
    for cls in CLASSES:
        for sigma in (.03,.14):
            for shift in (0,1):
                for k in range(6):
                    s,ch,cy=make_world(rng,cls,k,sigma,shift,split);p,A,chosen,c=fit(s,cls,rng.randrange(2**32))
                    res=[abs(p(q)-y) for q,y in zip(s.validation,s.val_y)]
                    vr=rmse(res[:12],[0]*12);half=quantile(res[12:]);iid=max(vr/(.10+sigma),half/(.20+2*sigma))
                    good,der,roll=evaluate10(p,s)
                    for n in (6,12):
                        cr=rmse([p(q) for q in ch[:n]],cy[:n])
                        lev=max(float(v@A@v) for v in [basis(q,cls) for q in ch[:n]])
                        aware=max(median(res[:12])/(.05+sigma),half/(.20+2*sigma),cr/(.15+sigma),sigma*sqrt(lev)/(.08+sigma))
                        yield dict(seed=seed,split=split,cls=cls,noise=sigma,shift=shift,kind=k,stress=int(k>=4),challenge=n,
                          iid_score=iid,challenge_score=max(iid,cr/(.15+sigma)),aware_score=aware,der_rmse=der,roll_rmse=roll,correct=good,
                          median_res=median(res[:12]),iid_rmse=vr,halfwidth=half,challenge_rmse=cr,leverage=lev,
                          selected=";".join(map(str,chosen)),coefficients=";".join(map(str,c)))
def metrics(rs):
    n=len(rs);ad=[r for r in rs if r["accepted"]];il=[r for r in rs if not r["stress"]];st=[r for r in rs if r["stress"]]
    return dict(n=n,accepted=len(ad),wrong=sum(not r["correct"] for r in ad),risk=sum(not r["correct"] for r in ad)/len(ad) if ad else None,
      inlib=mean(r["accepted"] for r in il) if il else None,stress_reject=mean(not r["accepted"] for r in st) if st else None,
      correct_accept=sum(r["correct"] for r in ad)/n,accept_rate=len(ad)/n)
def qualify(m):
    return m["risk"] is not None and m["risk"]<=.05 and m["inlib"] is not None and m["inlib"]>=.7 and m["stress_reject"] is not None and m["stress_reject"]>=.8
def gate(row,policy,t):
    accepted=0 if policy=="abstain" or t is None else int(row["aware_score" if policy=="aware" else "challenge_score" if policy=="challenge" else "iid_score"]<=t)
    return dict(**row,policy=policy,threshold=t,accepted=accepted,paid_labels=42+(row["challenge"] if policy in ("aware","challenge") else 0) if policy!="abstain" else 0)
def threshold(dev):
    scored=[]
    for t in THRESHOLDS:
        m=metrics([gate(r,"aware",t) for r in dev]);scored.append((t,m))
    eligible=[(t,m) for t,m in scored if qualify(m)]
    candidates=eligible or [(t,m) for t,m in scored if m["risk"] is not None and m["risk"]<=.05 and m["accept_rate"]>=.1]
    return (min(candidates,key=lambda p:(-p[1]["correct_accept"],p[0]))[0] if candidates else None),bool(eligible),{str(t):m for t,m in scored}
def upper(rs):
    by=defaultdict(lambda:[0,0])
    for r in rs:
        by[r["seed"]][0]+=int(r["accepted"] and not r["correct"]);by[r["seed"]][1]+=r["accepted"]
    a=list(by.values());rng=Random(18999);z=[]
    for _ in range(2000):
        v=rng.choices(a,k=len(a));den=sum(x[1] for x in v);z.append(sum(x[0] for x in v)/den if den else 1)
    return sorted(z)[1899]
def experiment18(output):
    bases={split:[r for s in seeds for r in base_rows(s,split)] for split,seeds in SPLITS.items()}
    thresholds={};sweeps={};eligible={}
    for cls in CLASSES:
        for n in (6,12):
            key=f"{cls}_{n}";thresholds[key],eligible[key],sweeps[key]=threshold([r for r in bases["development"] if r["cls"]==cls and r["challenge"]==n])
    rows=[];summ={};passed=True
    for split,base in bases.items():
        summ[split]={}
        for cls in CLASSES:
            for n in (6,12):
                key=f"{cls}_{n}";group=[r for r in base if r["cls"]==cls and r["challenge"]==n];out={}
                for p,t in (("old",1.),("strict",.7),("challenge",1.1),("aware",thresholds[key]),("abstain",None)):
                    rs=[gate(r,p,t) for r in group];rows.extend(rs);m=metrics(rs);m["upper"]=upper(rs);m["qualifies"]=qualify(m) and (split!="evaluation" or m["upper"]<=.1)
                    m["cells"]={f"{sig}_{shift}":metrics([r for r in rs if r["noise"]==sig and r["shift"]==shift]) for sig in (.03,.14) for shift in (0,1)}
                    out[p]=m
                    if n==12 and p=="aware":passed=passed and m["qualifies"] and eligible[key]
                summ[split][key]=out
    return write_run(output,rows,dict(protocol="RRA-018",python=platform.python_version(),summary=dict(thresholds=thresholds,eligible=eligible,sweeps=sweeps,splits=summ,h18=passed)))
