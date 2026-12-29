"""RRA-007: controlled continuous dynamics, noisy and out-of-library."""
from dataclasses import dataclass
from math import sqrt,sin,tanh
from random import Random
from statistics import mean
from time import perf_counter
import platform
from .rra_abstraction import write_run
SEEDS=tuple(range(700,706))
POLICIES=("passive","random","sampled","full","sparse")
D=6
def features(q):
    x,u=q;return (1.,x,u,x*x,x*u,u*u)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def mv(A,v):return [dot(row,v) for row in A]
def update(A,v):
    w=mv(A,v);den=1+dot(v,w)
    return [[A[i][j]-w[i]*w[j]/den for j in range(len(v))] for i in range(len(v))]
def prior(n):return [[10. if i==j else 0. for j in range(n)] for i in range(n)]
def rmse(pred,truth):return sqrt(mean((a-b)**2 for a,b in zip(pred,truth)))
@dataclass(frozen=True)
class System:
    kind:str
    sigma:float
    pool:tuple
    vals:tuple
    validation:tuple
    val_y:tuple
    test:tuple
    rollout:tuple
    f:object
def make_system(rng,kind,sigma):
    a,b,c,d,e,h=[rng.uniform(-.8,.8) for _ in range(6)]
    # Truth functions explicitly independent from feature vector implementation.
    if kind=="linear":f=lambda x,u:a+b*x+c*u
    elif kind=="quadratic":f=lambda x,u:a+b*x+d*x*x+h*u*u
    elif kind=="controlled":f=lambda x,u:b*x+c*u+e*x*u
    elif kind=="sin":f=lambda x,u:1.1*sin(5*x)+.3*u
    elif kind=="quartic":f=lambda x,u:1.2*x**4+.2*u
    elif kind=="cubic":f=lambda x,u:1.1*x**3+c*u
    elif kind=="tanh":f=lambda x,u:.9*tanh(4*x)+c*u
    else:raise ValueError(kind)
    def coords(n,r=1):return tuple((rng.uniform(-r,r),rng.uniform(-r,r)) for _ in range(n))
    pool=coords(48);validation=coords(24);test=coords(24,1.25)
    vals=tuple(f(*q)+rng.gauss(0,sigma) for q in pool)
    val=tuple(f(*q)+rng.gauss(0,sigma) for q in validation)
    roll=tuple((rng.uniform(-.6,.6),tuple(rng.uniform(-1,1) for _ in range(12))) for _ in range(3))
    return System(kind,sigma,pool,vals,validation,val,test,roll,f)
def solve7(pool,observe,validation,validate,sigma,policy,seed):
    begin=perf_counter();rng=Random(seed)
    phi=[features(q) for q in pool];vphi=[features(q) for q in validation]
    A=prior(D);b=[0.]*D;work=len(phi)+len(vphi);unused=list(range(len(pool)))
    chosen=[];ys=[];vcount=0;scorecount=0;fits=0;gate=False;coef=None;vr=None;lev=None
    for n in range(1,19):
        if policy=="passive":i=unused[0]
        elif policy in ("random","sparse"):i=rng.choice(unused)
        else:
            ids=unused if policy=="full" else rng.sample(unused,min(8,len(unused)))
            i=max(ids,key=lambda j:dot(phi[j],mv(A,phi[j])))
            scorecount+=len(ids);work+=D*D*len(ids)
        unused.remove(i);chosen.append(i)
        y=observe(i);ys.append(y);v=phi[i]
        A=update(A,v);b=[a+z*y for a,z in zip(b,v)];work+=D*D+1
        if n not in (6,12,18):continue
        coef=mv(A,b);fits+=1;work+=D**3
        if policy=="sparse":
            ids=[j for j,c in enumerate(coef) if abs(c)>=.10]
            As=prior(len(ids));bs=[0.]*len(ids)
            for j,y0 in zip(chosen,ys):
                v=[phi[j][k] for k in ids];As=update(As,v);bs=[a+e*y0 for a,e in zip(bs,v)]
                work+=D*D
            c=mv(As,bs);coef=[0.]*D
            for j,w in zip(ids,c):coef[j]=w
            fits+=1;work+=D**3
        batch=range(vcount,vcount+8);targets=[validate(j) for j in batch]
        vr=rmse([dot(coef,vphi[j]) for j in batch],targets)
        lev=mean(dot(vphi[j],mv(A,vphi[j])) for j in batch)
        vcount+=8;work+=8*(D+D*D);scorecount+=8
        if vr<=max(.10,1.5*sigma) and lev<=.35:
            gate=True;break
    return dict(coef=coef if gate else None,gate=int(gate),acquired=len(chosen),validation=vcount,
                observations=len(chosen)+vcount,work=work,score_evals=scorecount,fits=fits,
                val_rmse=vr,leverage=lev,chosen=";".join(map(str,chosen)),elapsed_s=perf_counter()-begin)
def evaluate7(coef,s):
    if coef is None:return 0,None,None
    der=rmse([dot(coef,features(q)) for q in s.test],[s.f(*q) for q in s.test])
    a=[];b=[]
    for x,controls in s.rollout:
        est=x
        for u in controls:
            x+=.05*s.f(x,u);est+=.05*dot(coef,features((est,u)))
            a.append(est);b.append(x)
    roll=rmse(a,b)
    return int(der<=.15 and roll<=.10),der,roll
def execute(s,policy,seed):
    r=solve7(s.pool,lambda i:s.vals[i],s.validation,lambda i:s.val_y[i],s.sigma,policy,seed)
    ok,der,roll=evaluate7(r["coef"],s)
    return dict(correct=ok,der_rmse=der,roll_rmse=roll,
                coefficients=";".join(map(str,r["coef"])) if r["coef"] is not None else "",
                **{k:v for k,v in r.items() if k!="coef"})
def rows7(seed):
    rng=Random(seed);kinds=["linear","quadratic","controlled"]*6+["sin","quartic"]*3;rng.shuffle(kinds)
    worlds=[make_system(rng,k,(.02,.12)[i%2]) for i,k in enumerate(kinds)]
    return [dict(seed=seed,episode=i,policy=p,kind=s.kind,sigma=s.sigma,
            in_library=int(s.kind in ("linear","quadratic","controlled")),**execute(s,p,seed*1000+i)) for p in POLICIES for i,s in enumerate(worlds)]
def metrics7(rs):
    return dict(n=len(rs),accuracy=mean(r["correct"] for r in rs),coverage=mean(r["gate"] for r in rs),
     observations=mean(r["observations"] for r in rs),work=mean(r["work"] for r in rs),
     accepted_wrong=sum(r["gate"] and not r["correct"] for r in rs))
def summarize7(rows):
    out={}
    for p in POLICIES:
        rs=[r for r in rows if r["policy"]==p]
        out[p]={"in_library":metrics7([r for r in rs if r["in_library"]]),
                "stress":metrics7([r for r in rs if not r["in_library"]]),
                "all":metrics7(rs),"noise":{str(s):metrics7([r for r in rs if r["sigma"]==s]) for s in (.02,.12)}}
    a,b=out["sampled"]["in_library"],out["random"]["in_library"]
    delta=a["accuracy"]-b["accuracy"];reduction=1-a["observations"]/b["observations"];abstain=1-out["sampled"]["stress"]["coverage"]
    return dict(policies=out,h7=dict(delta=delta,observation_reduction=reduction,stress_abstention=abstain,
      pass_gate=a["accuracy"]>=.8 and (delta>=.1 or (reduction>=.15 and delta>=-.02)) and abstain>=.8),
      seed_accuracy_deltas={str(s):mean(r["correct"] for r in rows if r["seed"]==s and r["policy"]=="sampled" and r["in_library"])-mean(r["correct"] for r in rows if r["seed"]==s and r["policy"]=="random" and r["in_library"]) for s in sorted({r["seed"] for r in rows})})
def experiment7(output,seeds=SEEDS):
    rows=[r for s in seeds for r in rows7(s)]
    return write_run(output,rows,dict(protocol="RRA-007",seeds=list(seeds),python=platform.python_version(),summary=summarize7(rows)))
