"""019: active sparse discovery and independent numerical stability gate."""
import platform,warnings
from pathlib import Path
from statistics import mean
import numpy as np
from scipy.integrate import solve_ivp
from sklearn.linear_model import Ridge,Lasso,OrthogonalMatchingPursuit
from sklearn.preprocessing import PolynomialFeatures,StandardScaler
from .rra_sysid import acquire,sparse_stlsq,rms
from .rra_abstraction import write_run
METHODS=("ridge","lasso","omp","stlsq")
def law(name,t,s):
    x,y=s
    if name=="vdp":return np.array([y,2*(1-x*x)*y-x])
    return np.array([1.5*x-x*y,x*y-y])
def path(name,rng):
    x=rng.uniform(-2,2,2) if name=="vdp" else rng.uniform(.5,2,2)
    t=np.arange(125)*.02
    return solve_ivp(lambda t,q:law(name,t,q),(t[0],t[-1]),x,t_eval=t,rtol=1e-10,atol=1e-11).y.T
def fit19(X,Y,method):
    Y=np.asarray(Y);Y=Y[:,None] if Y.ndim==1 else Y
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        if method=="stlsq":c=sparse_stlsq(X,Y,.05)
        else:
            out=[]
            for y in Y.T:
                if method=="ridge":m=Ridge(alpha=.1,fit_intercept=False,solver="cholesky")
                elif method=="lasso":m=Lasso(alpha=.005,fit_intercept=False,max_iter=20000,tol=1e-6)
                elif method=="omp":m=OrthogonalMatchingPursuit(n_nonzero_coefs=4,fit_intercept=False)
                else:raise ValueError(method)
                m.fit(X,y);out.append(m.coef_)
            c=np.array(out).T
    return c,len(w)
def support(name,P,c):
    powers=[tuple(x) for x in P.powers_];truth=np.zeros(c.shape,dtype=bool)
    if name=="vdp":terms=[((0,1),0),((1,0),1),((0,1),1),((2,1),1)]
    else:terms=[((1,0),0),((1,1),0),((1,1),1),((0,1),1)]
    for p,i in terms:truth[powers.index(p),i]=True
    hit=abs(c)>=.05;tp=int(np.sum(truth&hit));pr=tp/int(hit.sum()) if hit.any() else 0.;re=tp/int(truth.sum())
    return (2*pr*re/(pr+re) if pr+re else 0.),pr,re
def roll_sim(paths,P,c):
    starts=np.array([p[i] for p in paths for i in range(0,len(p)-20,20)])
    truth=np.array([p[i+1:i+21] for p in paths for i in range(0,len(p)-20,20)])
    def f(x):
        invalid=(~np.isfinite(x).all(axis=1))|(abs(x/2).max(axis=1)>100)
        safe=np.where(invalid[:,None],0,x)
        out=P.transform(safe/2)@c
        out[invalid]=np.nan
        return out
    x=starts.copy();bad=np.zeros(len(x),bool);pred=[]
    for _ in range(20):
        good=~bad
        with np.errstate(over="ignore",invalid="ignore"):
            if good.any():
                a=x[good];k1=f(a);k2=f(a+.01*k1);k3=f(a+.01*k2);k4=f(a+.02*k3);x[good]=a+.02*(k1+2*k2+2*k3+k4)/6
        bad|=(~np.isfinite(x).all(axis=1))|(abs(x/2).max(axis=1)>100);x[bad]=200
        pred.append(x.copy())
    z=np.stack(pred,axis=1)
    return rms(z[:,:5],truth[:,:5]),rms(z,truth),int(bad.sum()),len(starts)
def sim_rows():
    for name in ("vdp","lotka"):
        for seed in range(1900,1916):
            rng=np.random.default_rng(seed);ps=[path(name,rng) for _ in range(8)]
            train,val,test=map(np.concatenate,(ps[:4],ps[4:6],ps[6:]))
            P=PolynomialFeatures(3).fit(train/2)
            X,V,Z=map(lambda a:P.transform(a/2),(train,val,test))
            Y,vy,ty=map(lambda a:np.array([law(name,0,x) for x in a]),(train,val,test))
            for noise in (.03,.12):
                yn=Y+rng.normal(0,noise,Y.shape)
                for policy in ("random","active","full","persistence"):
                    ix=np.arange(len(X)) if policy in ("full","persistence") else acquire(X,64,seed,policy)
                    for method in METHODS if policy in ("random","active") else ("ridge",) if policy=="full" else ("persistence",):
                        if method=="persistence":c=np.zeros((X.shape[1],2));w=0;labels=0
                        else:c,w=fit19(X[ix],yn[ix],method);labels=len(ix)
                        vder=rms(V@c,vy);tder=rms(Z@c,ty)
                        _,vroll,vd,vn=roll_sim(ps[4:6],P,c);r5,r20,td,tn=roll_sim(ps[6:],P,c)
                        f1,pr,re=support(name,P,c)
                        yield dict(benchmark=name,seed=seed,noise=noise,policy=policy,method=method,labels=labels,
                            coordinate_rows=len(X),validation_rows=len(V),test_rows=len(Z),feature_count=X.shape[1],
                            score_evaluations=64*8 if policy=="active" else 0,fit_count=0 if policy=="persistence" else 1,
                            accepted=int(vd==0 and vroll<=.15 and vder<=.15),val_one=vder,val_roll=vroll,val_div=vd,val_windows=vn,
                            test_one=tder,test_roll5=r5,test_roll20=r20,test_div=td,test_windows=tn,
                            support_f1=f1,support_precision=pr,support_recall=re,warnings=w,
                            selected=";".join(map(str,ix)) if labels else "",coefficients=";".join(map(str,c.ravel())))
def sensor_base(a):
    # output and both input lags, plus current inputs.
    return np.array([[a[i-1,2],a[i-2,2],a[i-3,2],a[i-4,2],
        *a[i-4:i,:2].ravel(),*a[i,:2]] for i in range(4,len(a))]),a[4:,2]
def roll_sensor(a,sc,P,c,ym,ys,persistence=False):
    ix=np.arange(4,len(a)-19,20);truth=np.array([a[i:i+20,2] for i in ix]);past=np.stack([a[ix-j,2] for j in range(1,5)],axis=1)
    bad=np.zeros(len(ix),bool);pred=[]
    for h in range(20):
        i=ix+h;feat=np.column_stack([past,*[a[i-j,k] for j in range(4,0,-1) for k in range(2)],a[i,0],a[i,1]])
        scaled=np.full(len(i),100.);good=~bad
        if persistence:scaled[good]=(past[good,0]-ym)/ys
        elif good.any():
            with np.errstate(over="ignore",invalid="ignore"):
                scaled[good]=(P.transform(sc.transform(feat[good]))@c).ravel()
        bad|=~np.isfinite(scaled)|(abs(scaled)>100);scaled[bad]=100
        new=scaled*ys+ym;pred.append(new);past=np.column_stack([new,past[:,:3]])
    zz=(np.stack(pred,axis=1)-ym)/ys;tt=(truth-ym)/ys
    return rms(zz[:,:5],tt[:,:5]),rms(zz,tt),int(bad.sum()),len(ix)
def measured_rows(root):
    a,b,d=[np.loadtxt(root/f"{p}.csv",delimiter=",") for p in ("identification","calibration","evaluation")]
    x,y=sensor_base(a);v,vy=sensor_base(b);z,zy=sensor_base(d)
    sc=StandardScaler().fit(x);P=PolynomialFeatures(2).fit(sc.transform(x))
    # Physical signal history is available as coordinate; derive target scale from observed lag, not unselected future labels.
    ym=float(x[:,0].mean());ys=float(x[:,0].std());Y=(y-ym)/ys;VY=(vy-ym)/ys;ZY=(zy-ym)/ys
    X,V,Z=map(lambda t:P.transform(sc.transform(t)),(x,v,z))
    for seed in range(1950,1966):
        for policy in ("random","active","full","persistence"):
            ix=np.arange(len(X)) if policy in ("full","persistence") else acquire(X,128,seed,policy)
            for method in METHODS if policy in ("random","active") else ("ridge",) if policy=="full" else ("persistence",):
                if method=="persistence":c=np.zeros((X.shape[1],1));w=0;labels=0;pv=(v[:,0]-ym)/ys;pz=(z[:,0]-ym)/ys
                else:c,w=fit19(X[ix],Y[ix],method);labels=len(ix);pv=(V@c).ravel();pz=(Z@c).ravel()
                vder=rms(pv,VY);tder=rms(pz,ZY)
                _,vroll,vd,vn=roll_sensor(b,sc,P,c,ym,ys,method=="persistence")
                r5,r20,td,tn=roll_sensor(d,sc,P,c,ym,ys,method=="persistence")
                yield dict(benchmark="vibration",seed=seed,noise=None,policy=policy,method=method,labels=labels,
                    coordinate_rows=len(X),validation_rows=len(V),test_rows=len(Z),feature_count=X.shape[1],
                    score_evaluations=128*8 if policy=="active" else 0,fit_count=0 if policy=="persistence" else 1,
                    accepted=int(vd==0 and vroll<=1 and vder<=1),val_one=vder,val_roll=vroll,val_div=vd,val_windows=vn,
                    test_one=tder,test_roll5=r5,test_roll20=r20,test_div=td,test_windows=tn,
                    support_f1=None,support_precision=None,support_recall=None,warnings=w,
                    selected=";".join(map(str,ix)) if labels else "",coefficients=";".join(map(str,c.ravel())))
def agg(rs):
    out={k:mean(r[k] for r in rs) for k in ("test_one","test_roll5","test_roll20","val_one","val_roll","accepted","labels","coordinate_rows","validation_rows","test_rows","score_evaluations","feature_count")}
    out.update(n=len(rs),test_div=sum(r["test_div"] for r in rs),warnings=sum(r["warnings"] for r in rs))
    for k in ("support_f1","support_precision","support_recall"):out[k]=mean(r[k] for r in rs) if rs[0][k] is not None else None
    return out
def summarize19(rows):
    out={};passed=True
    for name in ("vdp","lotka","vibration"):
        for noise in ((None,) if name=="vibration" else (.03,.12)):
            rs=[r for r in rows if r["benchmark"]==name and r["noise"]==noise]
            m={p+"_"+k:agg([r for r in rs if r["policy"]==p and r["method"]==k]) for p in ("random","active","full","persistence") for k in METHODS if p in ("random","active")}
            m.update(full_ridge=agg([r for r in rs if r["policy"]=="full"]),persistence=agg([r for r in rs if r["policy"]=="persistence"]))
            a=m["active_lasso"];b={k:min(m["random_"+p][k] for p in ("lasso","omp","stlsq")) for k in ("test_one","test_roll20")}
            ok=all(a[k]<=.9*b[k] for k in b) and a["accepted"]>=.8 and a["test_div"]==0 and (a["support_f1"] is None or a["support_f1"]>=.8);passed=passed and ok
            out[f"{name}_{noise}"]=dict(methods=m,best_random=b,pass_gate=ok)
    return dict(groups=out,h19=passed)
def experiment19(output,root=Path("data/external/vibration")):
    rows=list(sim_rows())+list(measured_rows(root))
    return write_run(output,rows,dict(protocol="RRA-019",python=platform.python_version(),summary=summarize19(rows)))
