"""016: chronological, prequential calibration on measured public datasets."""
import csv,platform
from collections import defaultdict
from pathlib import Path
from statistics import mean
from math import sqrt
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from .rra_verification import quantile
from .rra_abstraction import write_run

def month_key(year,month):return year*12+month-1
def month_name(m):return f"{m//12:04d}-{m%12+1:02d}"
def read_monthly(root):
    with (root/"elnino.csv").open() as f:
        table=list(csv.reader(f));nino={month_key(int(r[0]),i):float(y) for r in table[1:] for i,y in enumerate(r[1:],1) if y}
    groups=defaultdict(list)
    with (root/"co2.csv").open() as f:
        for date,y in list(csv.reader(f))[1:]:
            if y:groups[month_key(int(date[:4]),int(date[4:6]))].append(float(y))
    co2={m:mean(v) for m,v in groups.items() if len(v)>=2}
    return {"elnino":(nino,month_key(1950,1),month_key(2010,12)),
            "co2":(co2,month_key(1958,3),month_key(2001,12))}

def prepare(series,start,end):
    rows=[];n=end-start+1;train_end=start+int(.6*n);cal_end=start+int(.8*n)
    for m in range(start+12,end+1):
        if all(k in series for k in range(m-12,m+1)):
            split="train" if m<train_end else "calibration" if m<cal_end else "test"
            rows.append((m,split,[series[m-j] for j in range(1,13)],series[m]))
    return rows

def temporal_rows(name,series,start,end):
    points=prepare(series,start,end);train=[r for r in points if r[1]=="train"]
    cal=[r for r in points if r[1]=="calibration"];test=[r for r in points if r[1]=="test"]
    scaler=StandardScaler().fit([r[2] for r in train])
    model=Ridge(alpha=1).fit(scaler.transform([r[2] for r in train]),[r[3] for r in train])
    def pred(x):return float(model.predict(scaler.transform([x]))[0])
    history=[abs(pred(r[2])-r[3]) for r in cal];n=len(history);fixed=quantile(history)
    result=[]
    for m,_,x,y in test:
        p=pred(x);rolling=quantile(history[-n:]);err=abs(p-y)
        for method,estimate,q in (("fixed",p,fixed),("rolling",p,rolling),("seasonal",x[-1],None),("last",x[0],None)):
            result.append(dict(dataset=name,month=month_name(m),method=method,actual=y,pred=estimate,
                 error=estimate-y,halfwidth=q,covered=int(abs(estimate-y)<=q) if q is not None else None,
                 train_n=len(train),cal_n=n))
        history.append(err) # outcome only observed after predictions and intervals issued
    return result,dict(train=[month_name(train[0][0]),month_name(train[-1][0])],calibration=[month_name(cal[0][0]),month_name(cal[-1][0])],
                       test=[month_name(test[0][0]),month_name(test[-1][0])],n_train=len(train),n_cal=n,n_test=len(test))

def temporal_metrics(rs):
    def coverage(xs):return mean(r["covered"] for r in xs) if xs[0]["covered"] is not None else None
    return dict(n=len(rs),rmse=sqrt(mean(r["error"]**2 for r in rs)),coverage=coverage(rs),
      width=mean(2*r["halfwidth"] for r in rs) if rs[0]["halfwidth"] is not None else None,
      half1=coverage(rs[:len(rs)//2]),half2=coverage(rs[len(rs)//2:]))
def experiment16(output,root=Path("data/external")):
    allrows=[];out={};ok=True
    for name,(series,start,end) in read_monthly(root).items():
        rows,dates=temporal_rows(name,series,start,end);allrows+=rows
        m={method:temporal_metrics([r for r in rows if r["method"]==method]) for method in ("fixed","rolling","seasonal","last")}
        a,b=m["rolling"],m["fixed"];passed=a["coverage"]>=.85 and a["width"]<=1.1*b["width"] and a["rmse"]==b["rmse"]
        ok=ok and passed;out[name]=dict(dates=dates,methods=m,pass_gate=passed)
    return write_run(output,allrows,dict(protocol="RRA-016",python=platform.python_version(),summary=dict(datasets=out,h16=ok)))
