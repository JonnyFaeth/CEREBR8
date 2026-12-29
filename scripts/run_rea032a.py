"""REA-032A externally authored packaged dataset transfer check; no network/download."""
import argparse,csv,gzip,hashlib,json,platform,time
from pathlib import Path
from statistics import median
import numpy as np
import scipy, sklearn
from sklearn.datasets import load_digits, load_wine, load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.linear_model import RidgeClassifier, LogisticRegression
from threadpoolctl import threadpool_limits, threadpool_info

DATA={'digits':load_digits,'wine':load_wine,'iris':load_iris}
POLICIES=('raw_ridge','pca_ridge','random_projection','raw_logistic')
REPEATS=3
def sha(x,y):
    h=hashlib.sha256()
    for a in (np.asarray(x,dtype='<f8'),np.asarray(y,dtype='<i8')):
        h.update(str(a.shape).encode());h.update(a.tobytes())
    return h.hexdigest()
def fit_transform(x,policy,seed):
    s=StandardScaler().fit(x);z=s.transform(x)
    if policy in ('raw_ridge','raw_logistic'):return z,(s,None),z.shape[1]
    p=PCA(n_components=.95,svd_solver='full').fit(z)
    k=p.n_components_
    if policy=='pca_ridge':return p.transform(z),(s,p),k
    q=np.linalg.qr(np.random.default_rng(seed).normal(size=(z.shape[1],k)))[0]
    return z@q,(s,q),k
def transform(x,obj):
    s,p=obj;z=s.transform(x)
    if p is None:return z
    if isinstance(p,np.ndarray):return z@p
    return p.transform(z)
def estimator(policy,a):
    if policy=='raw_logistic':return LogisticRegression(C=a,max_iter=1000,solver='lbfgs')
    return RidgeClassifier(alpha=a)
def one(x,y,train,inner,val,test,stress,policy,seed):
    start=time.perf_counter()
    zv,tr,k=fit_transform(x[inner],policy,seed);v=transform(x[val],tr)
    scores=[]
    for a in (.1,1.,10.):
        m=estimator(policy,a).fit(zv,y[inner]);scores.append(float(np.mean(m.predict(v)==y[val])))
    best=(.1,1.,10.)[int(np.argmax(scores))]
    z,tr,k=fit_transform(x[train],policy,seed);m=estimator(policy,best).fit(z,y[train])
    fitted=time.perf_counter();pred=m.predict(transform(x[test],tr));end=time.perf_counter()
    sp=m.predict(transform(stress,tr))
    return (pred,sp,k,best,scores),fitted-start,end-fitted
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();out=a.output;out.mkdir(parents=True,exist_ok=False)
    rows=[];details=[];sources={}
    with threadpool_limits(limits=1):
        info=threadpool_info()
        for di,(name,loader) in enumerate(DATA.items()):
            x,y=loader(return_X_y=True);x=np.asarray(x,dtype=np.float64);y=np.asarray(y,dtype=int);sources[name]={'n':len(y),'d':x.shape[1],'classes':len(np.unique(y)),'sha256':sha(x,y)}
            for i in range(10):
                seed=320000+di*1000+i
                train0,test=train_test_split(np.arange(len(y)),test_size=.25,stratify=y,random_state=seed)
                for budget in ('half','full'):
                    if budget=='half':train,_=train_test_split(train0,train_size=.5,stratify=y[train0],random_state=seed+1)
                    else:train=train0
                    inner,val=train_test_split(train,test_size=.25,stratify=y[train],random_state=seed+2)
                    stress=x[test]+np.random.default_rng(seed+3).normal(size=x[test].shape)*np.std(x[train],axis=0)*.5
                    details.append({'dataset':name,'seed':seed,'budget':budget,'train':train.tolist(),'inner':inner.tolist(),'validation':val.tolist(),'test':test.tolist(),'truth':y[test].tolist()})
                    # Rotate execution order independently of outcomes to mitigate warm-up bias.
                    order=list(POLICIES);np.random.default_rng(seed+4).shuffle(order)
                    for policy in order:
                        times=[];fits=[];predtimes=[];last=None
                        for j in range(REPEATS):
                            res,ft,pt=one(x,y,train,inner,val,test,stress,policy,seed+5)
                            if last is not None:assert np.array_equal(last[0],res[0]) and np.array_equal(last[1],res[1]) and last[2:]==res[2:]
                            last=res;times.append(ft+pt);fits.append(ft);predtimes.append(pt)
                        pred,sp,k,best,scores=last
                        rows.append(dict(dataset=name,seed=seed,budget=budget,policy=policy,train_n=len(train),n=len(test),dim=int(k),param=best,inner_scores=scores,
                                         correct=int(np.sum(pred==y[test])),stress_correct=int(np.sum(sp==y[test])),pred=pred.tolist(),stress_pred=sp.tolist(),
                                         fit_s=median(fits),predict_s=median(predtimes),total_s=median(times),time_repeats=times))
    dump(out/'sources.json',sources);dump(out/'environment.json',{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'platform':platform.platform(),'threadpools':info})
    for name,arr in [('runs',rows),('splits',details)]:
        with (out/(name+'.jsonl.gz')).open('wb') as f:
            with gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as z:
                for row in arr:z.write((json.dumps(row,sort_keys=True,separators=(',',':'))+'\n').encode())
    summary={}
    for d in DATA:
        summary[d]={}
        for p in POLICIES:
            t=[r for r in rows if r['dataset']==d and r['policy']==p]
            summary[d][p]=dict(n=sum(r['n'] for r in t),accuracy=sum(r['correct'] for r in t)/sum(r['n'] for r in t),
                  stress_accuracy=sum(r['stress_correct'] for r in t)/sum(r['n'] for r in t),median_time=median(r['total_s'] for r in t),median_dim=median(r['dim'] for r in t))
    keyed={(r['dataset'],r['seed'],r['budget'],r['policy']):r for r in rows}
    ratios=[r['total_s']/keyed[(r['dataset'],r['seed'],r['budget'],'raw_ridge')]['total_s'] for r in rows if r['policy']=='pca_ridge']
    gates={'clean_noninferiority':all(m['pca_ridge']['accuracy']>=m['raw_ridge']['accuracy']-.01 for m in summary.values()),
           'stress_noninferiority':all(m['pca_ridge']['stress_accuracy']>=m['raw_ridge']['stress_accuracy']-.02 for m in summary.values()),
           'latency_reduction':median(ratios)<=.8,
           'learned_vs_random':all(m['pca_ridge']['accuracy']>=m['random_projection']['accuracy']-.01 for m in summary.values())}
    dump(out/'summary.json',{'rows':len(rows),'datasets':summary,'median_paired_time_ratio':median(ratios),'gates':gates,'full_gate':all(gates.values())})
    print(gates)
if __name__=='__main__':main()
