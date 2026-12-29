"""015: prospectively frozen gate, trigonometric and hinge classes."""
from math import pi,sin,cos,tanh
from random import Random
from statistics import mean
from collections import defaultdict
import platform
from .rra_continuous import System,dot,mv,prior,update,rmse
from .rra_verification import gate10,evaluate10
from .rra_challenge import apply_gate,risk_metrics,qualifies
from .rra_abstraction import write_run

SPLITS={"development":range(1500,1506),"calibration":range(1506,1512),"evaluation":range(1512,1528)}
CLASSES=("trig","hinge")
def basis(q,cls):
    x,u=q
    if cls=="trig":return (1,x,u,sin(pi*x),cos(pi*u),x*u)
    if cls=="hinge":return (1,x,u,max(0,x-.25),max(0,-u-.25),x*u)
    raise ValueError(cls)

def world(rng,cls,i):
    a,b,c,d,e,h=[rng.uniform(-.8,.8) for _ in range(6)]
    stress=i>=16;kind=i%4;sigma=(.02,.08,.16)[i%3];shift=i%2
    if stress:
        if kind==0:f=lambda x,u:1.1*sin(5*x*u+a)+.3*u
        elif kind==1:f=lambda x,u:.9*tanh(5*(x+u))+.2*x
        elif kind==2:f=lambda x,u:1.2*x**3/(1+x*x)+.3*u*u
        else:f=lambda x,u:.9*cos(6*u)+.3*x
    elif cls=="trig":
        if kind==0:f=lambda x,u:a+b*x+c*u+d*sin(pi*x)
        elif kind==1:f=lambda x,u:a+b*x+e*cos(pi*u)+h*x*u
        elif kind==2:f=lambda x,u:b*x+c*u+d*sin(pi*x)+e*cos(pi*u)
        else:f=lambda x,u:a+b*x+c*u+d*sin(pi*x)+e*cos(pi*u)+h*x*u
    else:
        if kind==0:f=lambda x,u:a+b*x+c*u+d*(x-.25 if x>.25 else 0)
        elif kind==1:f=lambda x,u:a+b*x+e*(-u-.25 if u<-.25 else 0)+h*x*u
        elif kind==2:f=lambda x,u:b*x+c*u+d*(x-.25 if x>.25 else 0)+e*(-u-.25 if u<-.25 else 0)
        else:f=lambda x,u:a+b*x+c*u+d*(x-.25 if x>.25 else 0)+e*(-u-.25 if u<-.25 else 0)+h*x*u
    def points(n,lo,hi):return tuple((rng.uniform(lo,hi),rng.uniform(lo,hi)) for _ in range(n))
    def noisy(qs):return tuple(f(*q)+rng.gauss(0,sigma) for q in qs)
    pool=points(48,-.8,.8) if not shift else tuple((rng.uniform(-.45,1),rng.uniform(-1,.45)) for _ in range(48))
    val=points(24,-1,1);test=points(24,-1.25,1.25)
    roll=tuple((rng.uniform(-.6,.6),tuple(rng.uniform(-1,1) for _ in range(12))) for _ in range(3))
    challenge=points(12,-1.5,1.5);iid=points(24,-1,1)
    s=System(str(kind),sigma,pool,noisy(pool),val,noisy(val),test,roll,f)
    return s,stress,shift,challenge,noisy(challenge),iid,noisy(iid)

def fit(pool,observe,cls,seed):
    rng=Random(seed);phi=[basis(q,cls) for q in pool];d=len(phi[0])
    A=prior(d);b=[0.]*d;unused=list(range(len(pool)));chosen=[];out={};work=len(phi)
    for n in range(1,19):
        ids=rng.sample(unused,min(8,len(unused)))
        i=max(ids,key=lambda j:dot(phi[j],mv(A,phi[j])))
        work+=d*d*len(ids)+d*d+1;unused.remove(i);chosen.append(i)
        v=phi[i];y=observe(i);A=update(A,v);b=[a+z*y for a,z in zip(b,v)]
        if n in (12,18):
            coef=tuple(mv(A,b))
            out[n]=(lambda q,c=coef:dot(c,basis(q,cls)),coef,tuple(chosen),work+d**3)
    return out

def rows15(seed,split):
    out=[]
    for cidx,cls in enumerate(CLASSES):
        rng=Random(seed*100+cidx)
        for episode in range(24):
            s,stress,shift,ch,cy,iid,iy=world(rng,cls,episode)
            for budget,(pred,coef,chosen,work) in fit(s.pool,lambda i:s.vals[i],cls,seed*1000+episode).items():
                vr,q,_=gate10(pred,s.validation,lambda i:s.val_y[i],s.sigma)
                good,der,roll=evaluate10(pred,s)
                base=dict(seed=seed,split=split,episode=episode,model_class=cls,stress=int(stress),
                    kind=s.kind,sigma=s.sigma,shift=shift,ungated_correct=good,der_rmse=der,
                    roll_rmse=roll,val_rmse=vr,halfwidth=q,iid_score=max(vr/(.10+s.sigma),q/(.20+2*s.sigma)),
                    interval_coverage=mean(abs(pred(t)-y)<=q for t,y in zip(iid,iy)),
                    training=budget,chosen=";".join(map(str,chosen)),coef=";".join(map(str,coef)))
                for k,g,t in ((0,"old",1.),(0,"iid",.7),(6,"challenge",1.1),(12,"challenge",1.1)):
                    cr=rmse([pred(t) for t in ch[:k]],cy[:k]) if k else 0.
                    row=dict(**base,challenge_rmse=cr,challenge_score=max(base["iid_score"],cr/(.15+s.sigma)),
                        verification=24+k,observations=budget+24+k,work=work+(24+k)*6,
                        policy=g,threshold=t,challenge_labels=k)
                    out.append(apply_gate(row,g,t))
    return out

def cluster_upper(rs,seed=15099):
    counts=defaultdict(lambda:[0,0])
    for r in rs:
        counts[r["seed"]][0]+=r["wrong_accept"];counts[r["seed"]][1]+=r["gate"]
    vals=list(counts.values());rng=Random(seed);risks=[]
    for _ in range(2000):
        sample=rng.choices(vals,k=len(vals));a=sum(v[1] for v in sample)
        risks.append(sum(v[0] for v in sample)/a if a else 1.)
    return sorted(risks)[1899]

def summarize15(rows):
    out={};primary=True;secondary=True
    for split in SPLITS:
        out[split]={}
        for cls in CLASSES:
            data={}
            for budget in (12,18):
                for k,g in ((0,"old"),(0,"iid"),(6,"challenge"),(12,"challenge")):
                    rs=[r for r in rows if r["split"]==split and r["model_class"]==cls and r["training"]==budget and r["challenge_labels"]==k and r["policy"]==g]
                    m=risk_metrics(rs)
                    m["risk_upper_seed_bootstrap"]=cluster_upper(rs)
                    m["qualifies"]=qualifies(m) and (split!="evaluation" or m["risk_upper_seed_bootstrap"]<=.10)
                    data[f"{budget}_{k}_{g}"]=m
            p=data["18_12_challenge"];s=data["12_6_challenge"]
            primary=primary and p["qualifies"];secondary=secondary and s["qualifies"]
            if split=="evaluation":secondary=secondary and s["correct_accept"]>=p["correct_accept"]-.02 and s["mean_observations"]<=.8*p["mean_observations"]
            out[split][cls]=data
    return dict(splits=out,h15=dict(primary_pass=primary,secondary_pass=secondary))
def experiment15(output):
    rows=[r for split,seeds in SPLITS.items() for seed in seeds for r in rows15(seed,split)]
    return write_run(output,rows,dict(protocol="RRA-015",python=platform.python_version(),summary=summarize15(rows)))
