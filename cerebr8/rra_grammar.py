"""020: bounded feedback-guided expression search, no self-modifying code."""
from math import pi
from random import Random
from statistics import mean
import json,platform
import numpy as np
from .rra_verification import quantile
from .rra_aware_verification import metrics,qualify,upper
from .rra_abstraction import write_run

SPLITS={"grammar_dev":range(2000,2008),"model_selection":range(2008,2016),"evaluation":range(2016,2032)}
UNARY=("sq","sin","cos","tanh","rbf","abs")
BINARY=("add","mul")
TERMINALS=("x","u")
POLICIES=("static","random_grammar","feedback")
def depth(t):return 0 if isinstance(t,str) else 1+max(depth(x) for x in t[1:])
def nodes(t):return 1 if isinstance(t,str) else 1+sum(nodes(x) for x in t[1:])
def expr(t):return t if isinstance(t,str) else t[0]+"("+",".join(expr(x) for x in t[1:])+")"
def eval_ast(t,q):
    if isinstance(t,str):return q[...,0 if t=="x" else 1]
    op=t[0];x=eval_ast(t[1],q)
    if op=="sq":return x*x
    if op=="sin":return np.sin(pi*x)
    if op=="cos":return np.cos(pi*x)
    if op=="tanh":return np.tanh(2*x)
    if op=="rbf":return np.exp(-x*x)
    if op=="abs":return abs(x)
    y=eval_ast(t[2],q)
    return x+y if op=="add" else x*y
def random_ast(rng,d):
    if d<=0 or rng.random()<.2:return rng.choice(TERMINALS)
    op=rng.choice(UNARY+BINARY)
    return (op,random_ast(rng,d-1)) if op in UNARY else (op,random_ast(rng,d-1),random_ast(rng,d-1))
def mutate(rng,t):
    op=rng.choice(UNARY+BINARY)
    return (op,t) if op in UNARY else (op,t,random_ast(rng,rng.choice((0,1,2)))) if rng.random()<.5 else (op,random_ast(rng,rng.choice((0,1,2))),t)
def monomials():
    out=[]
    for d in range(2,20):
        for i in range(d+1):
            j=d-i
            if (i,j)!=(1,1):out.append((i,j))
            if len(out)==32:return out
def featurize(q,t,is_poly=False):
    q=np.atleast_2d(q);x,u=q[:,0],q[:,1]
    cand=x**t[0]*u**t[1] if is_poly else eval_ast(t,q)
    return np.column_stack([np.ones(len(q)),x,u,x*u,cand])
def search(train,ty,selection,sy,policy,seed):
    rng=Random(seed);seen=set();history=[];best=None
    for i in range(32):
        if i%8==0:parent=best[1] if best is not None else None
        if policy=="static":t=monomials()[i];s=f"mono({t[0]},{t[1]})";complexity=2*(t[0]+t[1])-1;dep=0
        else:
            while True:
                t=(mutate(rng,parent) if policy=="feedback" and i>=8 and rng.random()<.8 else random_ast(rng,rng.choice((1,2,3,4))))
                s=expr(t)
                if s not in seen and depth(t)<=4 and depth(t)>0:break
            complexity=nodes(t);dep=depth(t)
        seen.add(s);X=featurize(train,t,policy=="static");Z=featurize(selection,t,policy=="static")
        c=np.linalg.solve(X.T@X+.05*np.eye(5),X.T@ty);mse=float(np.mean((Z@c-sy)**2))
        order=(mse,complexity,s)
        history.append(dict(expression=s,mse=mse,nodes=complexity,depth=dep))
        if best is None or order<best[0]:best=(order,t,c,dep,i)
    order,t,c,dep,idx=best
    def predict(q):return featurize(q,t,policy=="static")@c
    return predict,dict(chosen=order[2],selection_mse=order[0],depth=dep,nodes=order[1],chosen_index=idx,
         coefficient=";".join(map(str,c)),feature_cost=sum(h["nodes"] for h in history),
         fits=len(history),history=json.dumps(history,separators=(",",":")))
def truth(split,k,rng):
    a,b,c,d=[rng.uniform(-.4,.4) for _ in range(4)]
    e=rng.choice((-1,1))*rng.uniform(.6,1.2)
    if split=="grammar_dev":
        if k==0:g=lambda x,u:(np.sin(pi*x)+u)**2
        elif k==1:g=lambda x,u:np.tanh(2*(x*u+u))
        else:g=lambda x,u:1/(.4+(x-u)**2)
    elif split=="model_selection":
        if k==0:g=lambda x,u:np.sin(pi*(x+u))*np.cos(pi*x)
        elif k==1:g=lambda x,u:np.exp(-(x*u)**2)
        else:g=lambda x,u:np.where(x*u>.15,.8,-.8)
    else:
        if k==0:g=lambda x,u:np.sin(pi*(x*u+x))
        elif k==1:g=lambda x,u:np.tanh(2*(np.sin(pi*x)+u))
        else:g=lambda x,u:x/(.3+(x-u)**2)
    return lambda x,u:a+b*x+c*u+d*x*u+e*g(x,u)
def world(split,seed,k,i):
    rng=np.random.default_rng(seed*100+i);f=truth(split,k,rng);sigma=(.03,.10)[i%2]
    def pts(n,r):return rng.uniform(-r,r,(n,2))
    def labels(q):return np.array(f(q[:,0],q[:,1]))+rng.normal(0,sigma,len(q))
    tr=pts(24,.8);se=pts(24,1);iid=pts(24,1);ch=pts(12,1.5);test=pts(48,1.25)
    roll=[(rng.uniform(-.5,.5),rng.uniform(-1,1,12)) for _ in range(3)]
    return tr,labels(tr),se,labels(se),iid,labels(iid),ch,labels(ch),test,f,roll,sigma
def rollout(p,f,roll):
    aa=[];bb=[];div=0
    for x,us in roll:
        z=x;bad=False
        for u in us:
            x+=.05*float(f(x,u))
            if not bad:
                with np.errstate(over="ignore",invalid="ignore"):z+=.05*float(p(np.array([[z,u]]))[0])
                if not np.isfinite(z) or abs(z)>1e3:bad=True;z=1e3;div+=1
            aa.append(z);bb.append(x)
    return float(np.sqrt(np.mean((np.array(aa)-bb)**2))),div
def rows20(split,seed):
    for i in range(12):
        k=i//4;tr,ty,se,sy,iid,iy,ch,cy,te,f,ro,sigma=world(split,seed,k,i)
        for policy in POLICIES:
            p,r=search(tr,ty,se,sy,policy,seed*100+i)
            res=abs(p(iid)-iy);vr=float(np.sqrt(np.mean(res[:12]**2)));q=quantile(res[12:]);cr=float(np.sqrt(np.mean((p(ch)-cy)**2)))
            score=max(vr/(.10+sigma),q/(.20+2*sigma),cr/(.15+sigma))
            der=float(np.sqrt(np.mean((p(te)-f(te[:,0],te[:,1]))**2)));roll,div=rollout(p,f,ro)
            yield dict(split=split,seed=seed,episode=i,family=k,stress=int(k==2),noise=sigma,policy=policy,
                      accepted=int(score<=1.1),correct=int(der<=.15 and roll<=.1 and div==0),test_rmse=der,roll_rmse=roll,divergences=div,
                      iid_rmse=vr,halfwidth=q,challenge_rmse=cr,gate_score=score,labels=84,**r)
def summary20(rows):
    out={};ok=True
    for split in SPLITS:
        out[split]={}
        for p in POLICIES:
            rs=[r for r in rows if r["split"]==split and r["policy"]==p];m=metrics(rs);m["upper"]=upper(rs)
            m["mean_test_rmse"]=mean(r["test_rmse"] for r in rs if not r["stress"])
            m["nested_fraction"]=mean(r["depth"]>=2 for r in rs if not r["stress"])
            m["mean_feature_cost"]=mean(r["feature_cost"] for r in rs);m["mean_roll_rmse"]=mean(r["roll_rmse"] for r in rs if not r["stress"])
            m["families"]={str(k):dict(n=sum(r["family"]==k for r in rs),mean_test_rmse=mean(r["test_rmse"] for r in rs if r["family"]==k),
                                      mean_roll=mean(r["roll_rmse"] for r in rs if r["family"]==k)) for k in range(3)}
            out[split][p]=m
    z=out["evaluation"];a,b,c=z["feedback"],z["static"],z["random_grammar"]
    invention=all(a["families"][str(k)]["mean_test_rmse"]<=.9*b["families"][str(k)]["mean_test_rmse"] for k in (0,1)) and a["mean_test_rmse"]<=c["mean_test_rmse"] and a["nested_fraction"]>=.5
    verification=qualify(a) and a["upper"]<=.1
    return dict(splits=out,h20_invention=invention,h20_verification=verification,h20=invention and verification)
def experiment20(output):
    rows=[r for split,seeds in SPLITS.items() for seed in seeds for r in rows20(split,seed)]
    return write_run(output,rows,dict(protocol="RRA-020",python=platform.python_version(),summary=summary20(rows)))
