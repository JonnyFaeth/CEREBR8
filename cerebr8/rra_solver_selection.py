"""022: evidence-selected sparse solver with an independent rollout gate."""
import platform
from pathlib import Path
from statistics import mean
import numpy as np
from scipy.integrate import solve_ivp
from sklearn.preprocessing import PolynomialFeatures,StandardScaler
from .rra_stable_sparse import fit19,roll_sim,METHODS
from .rra_sysid import acquire,rms
from .rra_abstraction import write_run
def law(name,t,s):
    x,y=s
    if name=="duffing":return np.array([y,-.25*y-x-.6*x**3])
    if name=="fhn":return np.array([x-x**3/3-y+.5,.08*(x+.7-.8*y)])
    raise ValueError(name)
def path(name,rng):
    t=np.arange(125)*.02;a=rng.uniform(-2,2,2)
    return solve_ivp(lambda t,x:law(name,t,x),(t[0],t[-1]),a,t_eval=t,rtol=1e-10,atol=1e-11).y.T
def support(name,P,c):
    powers=[tuple(x) for x in P.powers_];truth=np.zeros(c.shape,dtype=bool)
    terms=[((0,1),0),((1,0),1),((0,1),1),((3,0),1)] if name=="duffing" else [((0,0),0),((1,0),0),((3,0),0),((0,1),0),((0,0),1),((1,0),1),((0,1),1)]
    for p,i in terms:truth[powers.index(p),i]=True
    hit=abs(c)>=.05;tp=int(np.sum(truth&hit));pr=tp/int(hit.sum()) if hit.any() else 0.;re=tp/int(truth.sum())
    return 2*pr*re/(pr+re) if pr+re else 0.,pr,re
def score(m,scale):
    return max(m["select_one"],m["select_roll5"],m["select_roll20"])/scale+1000*bool(m["select_div"])
def rows_for_fit(c,method,policy,labels,warning,sel,base,measure,support_fn,scale):
    out={}
    for sp in ("select","gate","test"):
        one,r5,r20,div,n=measure(c,sp,method)
        out.update({sp+"_one":one,sp+"_roll5":r5,sp+"_roll20":r20,sp+"_div":div,sp+"_windows":n})
    f1,pr,re=support_fn(c)
    return dict(**dict(base,acquisition_score_evals=base["acquisition_score_evals"] if policy=="fixed" else 0),method=method,policy=policy,labels=labels,fit_count=int(method!="persistence"),warning=warning,
        accepted=int(out["gate_div"]==0 and out["gate_one"]<=scale and out["gate_roll20"]<=scale),
        selection_score=score(out,scale),support_f1=f1,precision=pr,recall=re,
        selected=";".join(map(str,sel)) if labels else "",coefficients=";".join(map(str,c.ravel())),**out)
def pick(scores):return min(scores,key=lambda r:(r["selection_score"],METHODS.index(r["method"])))["method"]
def model_rows(X,Y,base,measure,support_fn,scale,budget,seed):
    ix=acquire(X,budget,seed,"active");fitted=[]
    for method in METHODS:
        c,w=fit19(X[ix],Y[ix],method)
        fitted.append(rows_for_fit(c,method,"fixed",len(ix),w,ix,base,measure,support_fn,scale))
    yield from fitted
    chosen_method=pick([{"method":r["method"],"selection_score":r["selection_score"]} for r in fitted]);chosen=next(r for r in fitted if r["method"]==chosen_method);yield dict(chosen,policy="adaptive",fit_count=4,warning=sum(r["warning"] for r in fitted))
    c,w=fit19(X,Y,"ridge");yield rows_for_fit(c,"ridge","full",len(X),w,np.arange(len(X)),base,measure,support_fn,scale)
    c=np.zeros((X.shape[1],Y.shape[1] if Y.ndim>1 else 1));yield rows_for_fit(c,"persistence","persistence",0,0,[],base,measure,support_fn,scale)
def simulated():
    for name in ("duffing","fhn"):
        for seed in range(2200,2216):
            rng=np.random.default_rng(seed);ps=[path(name,rng) for _ in range(10)]
            paths={"train":ps[:4],"select":ps[4:6],"gate":ps[6:8],"test":ps[8:]};states={k:np.concatenate(v) for k,v in paths.items()}
            P=PolynomialFeatures(3).fit(states["train"]/2);Xs={k:P.transform(v/2) for k,v in states.items()};ys={k:np.array([law(name,0,x) for x in v]) for k,v in states.items()}
            def measure(c,sp,method):
                r5,r20,d,n=roll_sim(paths[sp],P,c);return rms(Xs[sp]@c,ys[sp]),r5,r20,d,n
            for noise in (.03,.12):
                y=ys["train"]+rng.normal(0,noise,ys["train"].shape)
                base=dict(benchmark=name,seed=seed,noise=noise,coordinate_rows=len(Xs["train"]),select_rows=len(Xs["select"]),gate_rows=len(Xs["gate"]),test_rows=len(Xs["test"]),feature_count=Xs["train"].shape[1],acquisition_score_evals=64*8)
                yield from model_rows(Xs["train"],y,base,measure,lambda c:support(name,P,c),.15,64,seed)
def lag(a):
    x,y=a[:,0],a[:,1];return np.array([[y[i-1],y[i-2],x[i-1],x[i-2]] for i in range(2,len(a))]),y[2:]
def roll_sensor(a,sc,P,coef,ym,ys,persistence=False):
    ix=np.arange(2,len(a)-19,20);truth=np.array([a[i:i+20,1] for i in ix]);past=np.stack([a[ix-1,1],a[ix-2,1]],axis=1)
    bad=np.zeros(len(ix),bool);pred=[]
    for h in range(20):
        i=ix+h;features=np.column_stack([past,a[i-1,0],a[i-2,0]]);scaled=np.full(len(i),100.);good=~bad
        if persistence:scaled[good]=(past[good,0]-ym)/ys
        elif good.any():
            with np.errstate(over="ignore",invalid="ignore"):
                scaled[good]=(P.transform(sc.transform(features[good]))@coef).ravel()
        bad|=~np.isfinite(scaled)|(abs(scaled)>100);scaled[bad]=100
        new=scaled*ys+ym;pred.append(new);past=np.column_stack([new,past[:,0]])
    z=(np.stack(pred,axis=1)-ym)/ys;t=(truth-ym)/ys
    return rms(z[:,:5],t[:,:5]),rms(z,t),int(bad.sum()),len(ix)
def measured(root):
    a=np.loadtxt(root/"decimated.csv",delimiter=",",skiprows=1)[:,1:]
    blocks={"train":a[:500],"select":a[500:625],"gate":a[625:750],"test":a[750:]}
    raw={k:lag(b) for k,b in blocks.items()};train=raw["train"][0];sc=StandardScaler().fit(train);P=PolynomialFeatures(2).fit(sc.transform(train))
    ym=float(train[:,0].mean());ys=float(train[:,0].std())
    Xs={k:P.transform(sc.transform(v[0])) for k,v in raw.items()};Y={k:(v[1]-ym)/ys for k,v in raw.items()}
    def measure(c,sp,method):
        z=(raw[sp][0][:,0]-ym)/ys if method=="persistence" else (Xs[sp]@c).ravel()
        r5,r20,div,n=roll_sensor(blocks[sp],sc,P,c,ym,ys,method=="persistence");return rms(z,Y[sp]),r5,r20,div,n
    for seed in range(2250,2266):
        base=dict(benchmark="generator",seed=seed,noise=None,coordinate_rows=len(Xs["train"]),select_rows=len(Xs["select"]),gate_rows=len(Xs["gate"]),test_rows=len(Xs["test"]),feature_count=Xs["train"].shape[1],acquisition_score_evals=96*8)
        yield from model_rows(Xs["train"],Y["train"],base,measure,lambda _: (None,None,None),1.,96,seed)
def agg(rs,scale):
    m={k:mean(r[k] for r in rs) for k in ("select_one","select_roll20","gate_one","gate_roll20","test_one","test_roll5","test_roll20","accepted","labels","fit_count","coordinate_rows","select_rows","gate_rows","test_rows")}
    m.update(test_div=sum(r["test_div"] for r in rs),warnings=sum(r["warning"] for r in rs),n=len(rs),methods={method:sum(r["method"]==method for r in rs) for method in (*METHODS,"persistence")})
    for k in ("support_f1","precision","recall"):m[k]=mean(r[k] for r in rs) if rs[0][k] is not None else None
    m["normalized_error"]=max(m[k] for k in ("test_one","test_roll5","test_roll20"))/scale
    return m
def experiment22(output,root=Path("data/external/generator")):
    rows=list(simulated())+list(measured(root));groups={};ok=True
    for name in ("duffing","fhn","generator"):
        for noise in ((None,) if name=="generator" else (.03,.12)):
            rs=[r for r in rows if r["benchmark"]==name and r["noise"]==noise];scale=1. if name=="generator" else .15
            g={m:agg([r for r in rs if r["policy"]=="fixed" and r["method"]==m],scale) for m in METHODS}
            g.update({p:agg([r for r in rs if r["policy"]==p],scale) for p in ("adaptive","full","persistence")})
            a=g["adaptive"];qual=a["accepted"]>=.8 and a["test_div"]==0 and (a["support_f1"] is None or a["support_f1"]>=.8);ok=ok and qual
            groups[f"{name}_{noise}"]=dict(methods=g,coverage_stability_support_pass=qual)
    worst={m:max(g["methods"][m]["normalized_error"] for g in groups.values()) for m in (*METHODS,"adaptive","full","persistence")}
    best=min(worst[m] for m in METHODS);errpass=worst["adaptive"]<=.9*best
    return write_run(output,rows,dict(protocol="RRA-022",python=platform.python_version(),summary=dict(groups=groups,worst=worst,best_fixed=best,error_pass=errpass,h22=ok and errpass)))
