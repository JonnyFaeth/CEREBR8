"""017: external canonical equations and external buck-converter recordings."""
import platform
from pathlib import Path
from statistics import mean
from math import sqrt
import numpy as np
from scipy.integrate import solve_ivp
from sklearn.preprocessing import PolynomialFeatures,StandardScaler
from sklearn.linear_model import Ridge,Lasso
from .rra_abstraction import write_run
SCALE=np.array([20.,20.,30.])
def rms(a,b):return float(np.sqrt(np.mean((np.asarray(a)-np.asarray(b))**2)))
def lorenz(t,state):
    x,y,z=state
    return np.array([10*(y-x),x*(28-z)-y,x*y-8*z/3])

def acquire(X,budget,seed,policy):
    rng=np.random.default_rng(seed)
    if policy=="random":return rng.choice(len(X),budget,replace=False)
    A=10*np.eye(X.shape[1]);remaining=list(range(len(X)));selected=[]
    for _ in range(budget):
        picks=rng.choice(remaining,min(8,len(remaining)),replace=False)
        phi=X[picks];scores=np.einsum("ij,jk,ik->i",phi,A,phi)
        i=int(picks[np.argmax(scores)]);v=X[i];w=A@v
        A-=np.outer(w,w)/(1+v@w);remaining.remove(i);selected.append(i)
    return np.array(selected)

def sparse_stlsq(X,y,threshold=.25):
    """Independent sequential thresholded least-squares implementation."""
    Y=np.asarray(y);coef=np.linalg.lstsq(X,Y,rcond=None)[0]
    for _ in range(10):
        for j in range(Y.shape[1]):
            idx=np.abs(coef[:,j])>=threshold
            coef[:,j]=0
            if idx.any():coef[idx,j]=np.linalg.lstsq(X[:,idx],Y[:,j],rcond=None)[0]
    return coef
def fit(X,y,method):
    if method=="stlsq":return sparse_stlsq(X,y)
    if method=="ridge":m=Ridge(alpha=.1,fit_intercept=False)
    else:m=Lasso(alpha=.02,fit_intercept=False,max_iter=20000,tol=1e-6)
    m.fit(X,y);return np.asarray(m.coef_).T

def trajectory(rng):
    x0=rng.uniform([-12,-12,12],[12,12,35])
    t=np.arange(175)*.01
    y=solve_ivp(lorenz,(t[0],t[-1]),x0,t_eval=t,rtol=1e-10,atol=1e-11).y.T
    return y[50:]
def poly_lorenz(z):
    x,y,z=z/SCALE
    return np.array([1,x,y,z,x*x,x*y,x*z,y*y,y*z,z*z])
def roll_lorenz(paths,coef):
    true=[];pred=[];divergences=0
    def f(x):return poly_lorenz(x)@coef
    for path in paths:
        for i in range(0,len(path)-25,25):
            x=path[i].copy()
            for j in range(1,26):
                # Explicit blow-up penalty, never silently discard.
                if np.max(np.abs(x))<10000:
                    k1=f(x);k2=f(x+.005*k1);k3=f(x+.005*k2);k4=f(x+.01*k3)
                    x=x+.01*(k1+2*k2+2*k3+k4)/6
                    if not np.isfinite(x).all() or np.max(np.abs(x))>=10000:
                        divergences+=1;x=np.full(3,10000.)
                pred.append(x.copy());true.append(path[i+j])
    return rms(pred,true),divergences
def support_f1(coef):
    support=np.zeros((10,3),bool)
    support[1,0]=support[2,0]=support[1,1]=support[2,1]=support[6,1]=support[3,2]=support[5,2]=True
    hits=np.abs(coef)>=.25
    return float(2*np.sum(hits&support)/(np.sum(hits)+np.sum(support)))
def lorenz_rows(seed):
    rng=np.random.default_rng(seed);paths=[trajectory(rng) for _ in range(6)]
    train=np.concatenate(paths[:4]);test=np.concatenate(paths[4:])
    P=PolynomialFeatures(2,include_bias=True)
    X=P.fit_transform(train/SCALE);Z=P.transform(test/SCALE)
    Y=np.array([lorenz(0,s) for s in train]);V=np.array([lorenz(0,s) for s in test])
    for sigma in (.5,2.):
        noisy=Y+rng.normal(0,sigma,Y.shape)
        for policy in ("random","active"):
            ix=acquire(X,48,seed*100+int(sigma*10),policy)
            for method in ("ridge","lasso","stlsq"):
                coef=fit(X[ix],noisy[ix],method);roll,div=roll_lorenz(paths[4:],coef)
                yield dict(benchmark="lorenz",seed=seed,noise=sigma,policy=policy,method=method,
                    labels=len(ix),one_step_rmse=rms(Z@coef,V),rollout_rmse=roll,support_f1=support_f1(coef),
                    divergences=div,selected=";".join(map(str,ix)),coefs=";".join(map(str,coef.ravel())))

def buck_load(root):
    a=np.genfromtxt(root/"buck_id.csv",delimiter=",",names=True)[::12]
    b=np.genfromtxt(root/"buck_valid.csv",delimiter=",",names=True)[::12]
    return a,b
def buck_point(u,y,i):return np.array([y[i-1],y[i-2],u[i],u[i-1],u[i-2]])
def buck_matrices(a):
    u,y=a["input"],a["y"]
    return np.array([buck_point(u,y,i) for i in range(2,len(y))]),y[2:]
def buck_roll(record,transform,coef):
    u,y=record["input"],record["y"];pred=[];actual=[];div=0
    for i in range(2,len(y)-9,10):
        state=y.copy()
        for j in range(i,i+10):
            z=float((transform(buck_point(u,state,j)[None,:])@coef).item()) if abs(state[j-1])<10000 else 10000.
            if not np.isfinite(z) or abs(z)>=10000:div+=1;z=10000.
            state[j]=z;pred.append(z);actual.append(y[j])
    return rms(pred,actual),div
def buck_rows(root):
    a,b=buck_load(root);x,y=buck_matrices(a);z,v=buck_matrices(b)
    sc=StandardScaler().fit(x);P=PolynomialFeatures(2,include_bias=True).fit(sc.transform(x))
    def transform(x):return P.transform(sc.transform(x))
    X=transform(x);Z=transform(z)
    for seed in range(1750,1782):
        for policy in ("random","active","full","persistence"):
            ix=np.arange(len(X)) if policy in ("full","persistence") else acquire(X,24,seed,policy)
            for method in (("ridge","lasso") if policy in ("active","random") else ("ridge",) if policy=="full" else ("persistence",)):
                if method=="persistence":
                    pred=z[:,0];roll=rms([b["y"][i-1] for i in range(2,len(b)-9,10) for _ in range(10)],
                        [b["y"][j] for i in range(2,len(b)-9,10) for j in range(i,i+10)])
                    div=0;coef=[];labels=0;selected=[]
                else:
                    coef=fit(X[ix],y[ix],method);pred=Z@coef;roll,div=buck_roll(b,transform,coef);labels=len(ix);selected=ix
                yield dict(benchmark="buck",seed=seed,noise=None,policy=policy,method=method,labels=labels,
                    one_step_rmse=rms(pred,v),rollout_rmse=roll,support_f1=None,divergences=div,
                    selected=";".join(map(str,selected)),coefs=";".join(map(str,np.asarray(coef).ravel())))
def aggregate(rs):
    return dict(n=len(rs),labels=mean(r["labels"] for r in rs),
        one_step_rmse=mean(r["one_step_rmse"] for r in rs),rollout_rmse=mean(r["rollout_rmse"] for r in rs),
        support_f1=mean(r["support_f1"] for r in rs) if rs[0]["support_f1"] is not None else None,
        divergences=sum(r["divergences"] for r in rs))
def summarize17(rows):
    out={};aok=True
    for noise in (.5,2.):
        data={f"{p}_{m}":aggregate([r for r in rows if r["benchmark"]=="lorenz" and r["noise"]==noise and r["policy"]==p and r["method"]==m])
              for p in ("active","random") for m in ("ridge","lasso","stlsq")}
        a=data["active_ridge"]["one_step_rmse"];b=data["random_ridge"]["one_step_rmse"]
        best=min(v["one_step_rmse"] for k,v in data.items() if not k.endswith("ridge"))
        passed=a<=.9*b and a<=1.1*best;aok=aok and passed
        out[str(noise)]=dict(methods=data,pass_gate=passed)
    buck={f"{p}_{m}":aggregate([r for r in rows if r["benchmark"]=="buck" and r["policy"]==p and r["method"]==m])
          for p,m in (("active","ridge"),("active","lasso"),("random","ridge"),("random","lasso"),("full","ridge"),("persistence","persistence"))}
    bok=all(buck["active_ridge"][k]<=.9*buck["random_ridge"][k] and buck["active_ridge"][k]<=1.1*min(buck[m][k] for m in ("random_ridge","random_lasso","active_lasso")) for k in ("one_step_rmse","rollout_rmse"))
    return dict(lorenz=out,buck=buck,h17a=aok,h17b=bok,h17=aok and bok)
def experiment17(output,root=Path("data/external/buck")):
    rows=[r for seed in range(1700,1716) for r in lorenz_rows(seed)]+list(buck_rows(root))
    return write_run(output,rows,dict(protocol="RRA-017",python=platform.python_version(),summary=summarize17(rows)))
