"""RRA-010: separate acquisition from acceptance and evaluate all fitted models."""
from math import ceil
from dataclasses import dataclass
from random import Random
from statistics import mean
from time import perf_counter
import platform
from .rra_continuous import features,dot,mv,update,prior,make_system,rmse,evaluate7,D
from .rra_abstraction import write_run
SEEDS=tuple(range(1000,1008))
POLICIES=("random","sampled","full","ridge3")
MULTIPLIERS=(.5,.75,1.,1.25,1.5,2.)
@dataclass(frozen=True)
class World10:
    system:object
    iid:tuple
    iid_y:tuple
    audit:tuple
    audit_y:tuple

def new_world(rng,kind,sigma):
    s=make_system(rng,kind,sigma)
    def points(n,r):return tuple((rng.uniform(-r,r),rng.uniform(-r,r)) for _ in range(n))
    iid=points(24,1);audit=points(12,1.25)
    noisy=lambda qs:tuple(s.f(*q)+rng.gauss(0,sigma) for q in qs)
    return World10(s,iid,noisy(iid),audit,noisy(audit))
def quantile(residuals,coverage=.90):
    k=ceil((len(residuals)+1)*coverage)
    return sorted(residuals)[k-1] if k<=len(residuals) else float("inf")
def fit10(pool,observe,policy,seed):
    rng=Random(seed);phi=[features(q) for q in pool];A=prior(D);b=[0.]*D;work=len(phi)
    unused=list(range(len(pool)));chosen=[];ys=[]
    for _ in range(18):
        if policy in ("random","ridge3"):i=rng.choice(unused)
        else:
            ids=unused if policy=="full" else rng.sample(unused,min(8,len(unused)))
            i=max(ids,key=lambda j:dot(phi[j],mv(A,phi[j])));work+=D*D*len(ids)
        unused.remove(i);chosen.append(i);y=observe(i);ys.append(y)
        v=phi[i];A=update(A,v);b=[a+z*y for a,z in zip(b,v)];work+=D*D+1
    if policy=="ridge3":
        from sklearn.linear_model import Ridge
        from sklearn.preprocessing import PolynomialFeatures
        poly=PolynomialFeatures(3,include_bias=True)
        matrix=poly.fit_transform([pool[i] for i in chosen])
        model=Ridge(alpha=.1,fit_intercept=False,solver="cholesky").fit(matrix,ys)
        coef=tuple(map(float,model.coef_))
        # scikit-learn output ordering: 1,x,u,x²,xu,u²,x³,x²u,xu²,u³.
        def predict(q):
            x,u=q;return dot(coef,(1,x,u,x*x,x*u,u*u,x**3,x*x*u,x*u*u,u**3))
        return predict,coef,None,chosen
    coef=tuple(mv(A,b));work+=D**3
    return lambda q:dot(coef,features(q)),coef,work,chosen

def gate10(predict,validation,observe,sigma):
    # Called only after acquisition completes. Separate gate and interval data.
    residuals=[abs(predict(q)-observe(i)) for i,q in enumerate(validation)]
    vr=rmse(residuals[:12],[0.]*12);q=quantile(residuals[12:])
    return vr,q,int(vr<=.10+sigma and q<=.20+2*sigma)
def evaluate10(predict,s):
    der=rmse([predict(q) for q in s.test],[s.f(*q) for q in s.test])
    aa=[];bb=[]
    for x,controls in s.rollout:
        z=x
        for u in controls:
            x+=.05*s.f(x,u);z+=.05*predict((z,u));aa.append(z);bb.append(x)
    roll=rmse(aa,bb)
    return int(der<=.15 and roll<=.10),der,roll
def model10(pool,observe,validation,validate,sigma,policy,seed):
    start=perf_counter()
    predict,coef,work,chosen=fit10(pool,observe,policy,seed)
    vr,q,gate=gate10(predict,validation,validate,sigma)
    if work is not None:work+=24*D
    return predict,dict(gate=gate,val_rmse=vr,halfwidth=q,work=work,training=18,validation=24,
        chosen=";".join(map(str,chosen)),coef=";".join(map(str,coef)),elapsed_s=perf_counter()-start)
def execute10(w,policy,seed):
    s=w.system
    pred,r=model10(s.pool,lambda i:s.vals[i],s.validation,lambda i:s.val_y[i],s.sigma,policy,seed)
    good,der,roll=evaluate10(pred,s)
    cover=mean(abs(pred(q)-y)<=r["halfwidth"] for q,y in zip(w.iid,w.iid_y))
    return dict(ungated_correct=good,der_rmse=der,roll_rmse=roll,interval_coverage=cover,
                correct_accept=int(r["gate"] and good),wrong_accept=int(r["gate"] and not good),
                correct_reject=int(not r["gate"] and not good),wrong_reject=int(not r["gate"] and good),**r)
def rows10(seed):
    rng=Random(seed);kind=["linear","quadratic","controlled"]*6+["sin","quartic"]*3;rng.shuffle(kind)
    worlds=[new_world(rng,k,(.02,.12)[i%2]) for i,k in enumerate(kind)]
    return [dict(seed=seed,episode=i,policy=p,kind=w.system.kind,sigma=w.system.sigma,
            in_library=int(w.system.kind in ("linear","quadratic","controlled")),**execute10(w,p,seed*1000+i)) for p in POLICIES for i,w in enumerate(worlds)]
def metrics10(rs):
    ac=sum(r["gate"] for r in rs)
    return dict(n=len(rs),ungated_accuracy=mean(r["ungated_correct"] for r in rs),der_rmse=mean(r["der_rmse"] for r in rs),
      roll_rmse=mean(r["roll_rmse"] for r in rs),coverage=mean(r["gate"] for r in rs),
      correct_accept=mean(r["correct_accept"] for r in rs),wrong_accept=mean(r["wrong_accept"] for r in rs),
      correct_reject=mean(r["correct_reject"] for r in rs),wrong_reject=mean(r["wrong_reject"] for r in rs),
      selective_risk=sum(r["wrong_accept"] for r in rs)/ac if ac else None,
      interval_coverage=mean(r["interval_coverage"] for r in rs),mean_interval_width=2*mean(r["halfwidth"] for r in rs),
      mean_work=mean(r["work"] for r in rs) if rs[0]["work"] is not None else None)
def summarize10(rows):
    o={}
    for p in POLICIES:
        rs=[r for r in rows if r["policy"]==p]
        o[p]={"all":metrics10(rs),"in_library":metrics10([r for r in rs if r["in_library"]]),
              "stress":metrics10([r for r in rs if not r["in_library"]]),"risk_coverage":{}}
        for m in MULTIPLIERS:
            acc=[r for r in rs if r["val_rmse"]<=.10+r["sigma"] and r["halfwidth"]<=m*(.20+2*r["sigma"])]
            o[p]["risk_coverage"][str(m)]=dict(coverage=len(acc)/len(rs),risk=mean(1-r["ungated_correct"] for r in acc) if acc else None)
    a,b=o["sampled"]["in_library"],o["random"]["in_library"]
    delta=a["ungated_accuracy"]-b["ungated_accuracy"];red=1-a["der_rmse"]/b["der_rmse"]
    abstain=1-o["sampled"]["stress"]["coverage"];wa=o["sampled"]["all"]["wrong_accept"];cov=o["sampled"]["all"]["interval_coverage"]
    return dict(policies=o,h10=dict(delta=delta,rmse_reduction=red,stress_abstention=abstain,wrong_accept=wa,interval_coverage=cov,
      pass_gate=delta>=.15 and red>=.10 and abstain>=.80 and wa<=.10 and cov>=.85),
      seed_deltas={str(s):mean(r["ungated_correct"] for r in rows if r["seed"]==s and r["policy"]=="sampled" and r["in_library"])-mean(r["ungated_correct"] for r in rows if r["seed"]==s and r["policy"]=="random" and r["in_library"]) for s in sorted({r["seed"] for r in rows})})
def experiment10(output,seeds=SEEDS):
    import sklearn
    version=sklearn.__version__
    rows=[r for s in seeds for r in rows10(s)]
    return write_run(output,rows,dict(protocol="RRA-010",seeds=list(seeds),python=platform.python_version(),sklearn=version,summary=summarize10(rows)))
