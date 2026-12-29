"""RRA-012: paid independent challenge evidence and frozen risk qualification."""
from dataclasses import dataclass
from math import sin,tanh,sqrt
from random import Random
from statistics import mean
from time import perf_counter
import platform
from .rra_continuous import System,features,dot,mv,update,prior,rmse,D
from .rra_verification import gate10,evaluate10
from .rra_abstraction import write_run
SPLITS={"development":tuple(range(1200,1204)),"calibration":tuple(range(1204,1208)),"evaluation":tuple(range(1208,1216))}
THRESHOLDS=(.4,.5,.6,.7,.8,.9,1.,1.1,1.2)
GATES=("old","iid","challenge")
STRESS={"development":("sin","quartic"),"calibration":("cubic","tanh"),
        "evaluation":("rational","interaction","oscillatory","saturation")}
INLIB=("linear","quadratic","controlled")
PROBES=[(x,u) for x in (-1.25,0,1.25) for u in (-1.25,0,1.25)]
@dataclass(frozen=True)
class World12:
    system:object
    challenge:tuple
    challenge_y:tuple
    iid:tuple
    iid_y:tuple

def make_world12(rng,kind,sigma):
    a,b,c,d,e,h=[rng.uniform(-.8,.8) for _ in range(6)]
    if kind=="linear":f=lambda x,u:a+b*x+c*u
    elif kind=="quadratic":f=lambda x,u:a+b*x+d*x*x+h*u*u
    elif kind=="controlled":f=lambda x,u:b*x+c*u+e*x*u
    elif kind=="sin":f=lambda x,u:1.1*sin(5*x+a)+.3*u
    elif kind=="quartic":f=lambda x,u:1.2*x**4+.2*u
    elif kind=="cubic":f=lambda x,u:1.1*x**3+c*u
    elif kind=="tanh":f=lambda x,u:.9*tanh(4*x)+c*u
    elif kind=="rational":f=lambda x,u:1.1*x/(.3+x*x)+c*u
    elif kind=="interaction":f=lambda x,u:1.3*x*x*u+b*x
    elif kind=="oscillatory":f=lambda x,u:1.2*sin(5*x*u+a)+b*x
    elif kind=="saturation":f=lambda x,u:1.2*tanh(5*(x+u-.2))+b*u
    else:raise ValueError(kind)
    def points(n,r):return tuple((rng.uniform(-r,r),rng.uniform(-r,r)) for _ in range(n))
    def noisy(qs):return tuple(f(*q)+rng.gauss(0,sigma) for q in qs)
    pool=points(48,1);val=points(24,1);test=points(24,1.25)
    roll=tuple((rng.uniform(-.6,.6),tuple(rng.uniform(-1,1) for _ in range(12))) for _ in range(3))
    ch=points(12,1.5);iid=points(24,1)
    s=System(kind,sigma,pool,noisy(pool),val,noisy(val),test,roll,f)
    return World12(s,ch,noisy(ch),iid,noisy(iid))
def worlds12(seed,split):
    rng=Random(seed);kinds=["linear"]*6+["quadratic"]*5+["controlled"]*5
    kinds+=list(STRESS[split])*(8//len(STRESS[split]));rng.shuffle(kinds)
    return [make_world12(rng,k,(.02,.12)[i%2]) for i,k in enumerate(kinds)]
def fit12(pool,observe,policy,seed,sigma,budget=18,target=None):
    rng=Random(seed);phi=[features(q) for q in pool];A=prior(D);b=[0.]*D;work=len(phi)
    unused=list(range(len(pool)));chosen=[];probe=[features(q) for q in PROBES]
    stop_score=None
    for n in range(1,budget+1):
        if policy=="random":i=rng.choice(unused)
        else:
            ids=unused if policy=="full" else rng.sample(unused,min(8,len(unused)))
            i=max(ids,key=lambda j:dot(phi[j],mv(A,phi[j])));work+=D*D*len(ids)
        unused.remove(i);chosen.append(i)
        y=observe(i);v=phi[i];A=update(A,v);b=[a+z*y for a,z in zip(b,v)]
        work+=D*D+1
        if target is not None and n%6==0:
            stop_score=max(sigma,.04)*sqrt(mean(dot(v,mv(A,v)) for v in probe));work+=D*D*len(probe)
            if stop_score<=target:break
    coef=tuple(mv(A,b));work+=D**3
    return lambda q:dot(coef,features(q)),coef,work,chosen,stop_score
def assess12(w,policy,seed,budget=18,target=None):
    s=w.system;start=perf_counter()
    pred,coef,work,chosen,stop_score=fit12(s.pool,lambda i:s.vals[i],policy,seed,s.sigma,budget,target)
    vr,q,_=gate10(pred,s.validation,lambda i:s.val_y[i],s.sigma)
    cr=rmse([pred(t) for t in w.challenge],w.challenge_y)
    work+=36*D
    iid_score=max(vr/(.10+s.sigma),q/(.20+2*s.sigma))
    challenge_score=max(iid_score,cr/(.15+s.sigma))
    secs=perf_counter()-start
    good,der,roll=evaluate10(pred,s)
    cov=mean(abs(pred(t)-y)<=q for t,y in zip(w.iid,w.iid_y))
    return dict(stress=int(s.kind not in INLIB),kind=s.kind,sigma=s.sigma,ungated_correct=good,der_rmse=der,
        roll_rmse=roll,val_rmse=vr,halfwidth=q,challenge_rmse=cr,iid_score=iid_score,challenge_score=challenge_score,
        interval_coverage=cov,training=len(chosen),verification=36,observations=len(chosen)+36,work=work,
        stop_score=stop_score,chosen=";".join(map(str,chosen)),coef=";".join(map(str,coef)),elapsed_s=secs)
def apply_gate(row,gate,threshold):
    admitted=int(row["challenge_score" if gate=="challenge" else "iid_score"]<=threshold)
    good=row["ungated_correct"]
    return dict(**row,gate=admitted,correct_accept=int(admitted and good),wrong_accept=int(admitted and not good),
                correct_reject=int(not admitted and not good),wrong_reject=int(not admitted and good))
def risk_metrics(rs):
    n=len(rs);a=sum(r["gate"] for r in rs);w=sum(r["wrong_accept"] for r in rs)
    il=[r for r in rs if not r["stress"]];st=[r for r in rs if r["stress"]]
    return dict(n=n,accepted=a,wrong_accepted=w,risk=w/a if a else None,coverage=a/n,
      inlib_coverage=mean(r["gate"] for r in il) if il else None,
      stress_abstention=mean(1-r["gate"] for r in st) if st else None,
      correct_accept=mean(r["correct_accept"] for r in rs),wrong_accept=w/n,
      correct_reject=mean(r["correct_reject"] for r in rs),wrong_reject=mean(r["wrong_reject"] for r in rs),
      ungated_accuracy=mean(r["ungated_correct"] for r in rs),mean_der_rmse=mean(r["der_rmse"] for r in rs),
      interval_coverage=mean(r["interval_coverage"] for r in rs),mean_training=mean(r["training"] for r in rs),
      mean_observations=mean(r["observations"] for r in rs),mean_work=mean(r["work"] for r in rs))
def qualifies(m):
    return m["risk"] is not None and m["risk"]<=.05 and m["inlib_coverage"]>=.70 and m["stress_abstention"]>=.80
def select_threshold(dev,gate):
    sweep={str(t):risk_metrics([apply_gate(r,gate,t) for r in dev]) for t in THRESHOLDS}
    options=[t for t in THRESHOLDS if qualifies(sweep[str(t)])]
    chosen=min(options,key=lambda t:(-sweep[str(t)]["inlib_coverage"],sweep[str(t)]["risk"],t)) if options else min(THRESHOLDS)
    return chosen,bool(options),sweep
def base_rows12(split,seeds):
    return [dict(seed=s,episode=i,split=split,**assess12(w,"sampled",s*1000+i)) for s in seeds for i,w in enumerate(worlds12(s,split))]
def experiment12(output,splits=SPLITS):
    dev=base_rows12("development",splits["development"])
    selected={"old":1.};ok={};sweeps={}
    for g in ("iid","challenge"):
        selected[g],ok[g],sweeps[g]=select_threshold(dev,g)
    rows=[];out={}
    for split,seeds in splits.items():
        base=dev if split=="development" else base_rows12(split,seeds)
        out[split]={}
        for g in GATES:
            rs=[dict(policy=g,threshold=selected[g],**apply_gate(r,g,selected[g])) for r in base]
            rows.extend(rs);out[split][g]=risk_metrics(rs)
            out[split][g]["seeds"]={str(s):risk_metrics([r for r in rs if r["seed"]==s]) for s in seeds}
    cal=qualifies(out["calibration"]["challenge"]);ev=qualifies(out["evaluation"]["challenge"])
    summary=dict(thresholds=selected,development_eligible=ok,sweeps=sweeps,splits=out,
                 h12=dict(development_pass=ok["challenge"],calibration_pass=cal,evaluation_pass=ev,pass_gate=ok["challenge"] and cal and ev))
    return write_run(output,rows,dict(protocol="RRA-012",python=platform.python_version(),summary=summary))
