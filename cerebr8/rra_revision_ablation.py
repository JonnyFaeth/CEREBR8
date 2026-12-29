"""RRA-029 bounded revision ablation: noisy context, decayed evidence, matched budgets."""
from __future__ import annotations
import hashlib
from dataclasses import dataclass, field
from statistics import mean
import numpy as np

POLICIES=("random_evict","score_only","context_window","global_decay","context_decay")
CONDITIONS=("coarse","noisy")
CAL_SEEDS=tuple(range(29100,29106))
EVAL_SEEDS=tuple(range(29200,29212))
FAMILIES=("sin_xy2","cos_x2u","product_waves","tanh_x2u","rbf_diff","tanh_u2x")
BAD=("alt_sin_xy2","alt_cos_diff")
NAMES=FAMILIES+BAD+("sin_sum","sin_diff","cos_sum","cos_prod","square_diff","square_x","cube_u","sin_x","tanh_prod","exp_radial")
INITIAL=("sin_xy2",*BAD)
ACTIVE=3
RETIRED=3
FITS=6
LABELS=84
STEPS=48
HALF_LIFE=4
MARGIN=.02

def basis(name,x,u):
    if name=="sin_xy2": return np.sin(np.pi*(x+.8*u*u))
    if name=="cos_x2u": return np.cos(np.pi*(x*x*u+.3*u))
    if name=="product_waves": return np.sin(np.pi*x)*np.cos(np.pi*u)
    if name=="tanh_x2u": return np.tanh(2*x*x-2*u)
    if name=="rbf_diff": return np.exp(-2.5*(x-u)**2)
    if name=="tanh_u2x": return np.tanh(1.8*x+1.6*u*u)
    if name=="alt_sin_xy2": return np.sin(4.1*(x+.8*u*u))
    if name=="alt_cos_diff": return np.cos(4.5*(x-u))
    if name=="sin_sum": return np.sin(np.pi*(x+u))
    if name=="sin_diff": return np.sin(np.pi*(x-u))
    if name=="cos_sum": return np.cos(np.pi*(x+u))
    if name=="cos_prod": return np.cos(np.pi*x*u)
    if name=="square_diff": return (x-u)**2
    if name=="square_x": return x*x
    if name=="cube_u": return u*u*u
    if name=="sin_x": return np.sin(np.pi*x)
    if name=="tanh_prod": return np.tanh(2*x*u)
    if name=="exp_radial": return np.exp(-2*(x*x+u*u))
    raise KeyError(name)

def features(name,q):
    x,u=q.T
    return np.column_stack([np.ones(len(q)),x,u,x*u,basis(name,x,u)])

def rmse(p,y): return float(np.sqrt(np.mean((p-y)**2)))

def fit(name,batch):
    q,y=batch; a=features(name,q)
    return np.linalg.solve(a.T@a+.02*np.eye(5),a.T@y)

def predict(name,c,q): return features(name,q)@c

@dataclass
class Entry:
    name:str
    source:str="seeded-source"
    version:int=1
    last_score:float=1e9
    last_seen:int=-1
    retired_at:int=-1
    evidence:dict=field(default_factory=lambda:{"A":[],"B":[]})
    def observe(self,context,step,sign,score):
        self.evidence[context]=(self.evidence[context]+[(step,sign)])[-4:]
        self.last_score,self.last_seen=score,step
    def window(self,c): return sum(s for _,s in self.evidence[c])
    def decay(self,step,c=None):
        records=self.evidence[c] if c is not None else sorted(self.evidence["A"]+self.evidence["B"])[-4:]
        return sum(s*2**(-(step-t)/HALF_LIFE) for t,s in records)
    def snapshot(self):
        return dict(name=self.name,source=self.source,version=self.version,last_score=self.last_score,last_seen=self.last_seen,
                    retired_at=self.retired_at,evidence={k:[[t,s] for t,s in v] for k,v in self.evidence.items()})

class Archive:
    def __init__(self,policy):
        assert policy in POLICIES
        self.policy=policy
        self.active={n:Entry(n) for n in INITIAL}
        self.retired={}
    def snapshot(self):
        return dict(active=[e.snapshot() for e in self.active.values()],retired=[e.snapshot() for e in self.retired.values()])
    def retrieval(self,context,seed,step):
        hist=list(self.retired.values())
        if not hist:return None
        if self.policy=="random_evict":
            i=np.random.default_rng(np.random.SeedSequence([seed,step,17])).integers(len(hist))
            return hist[int(i)].name
        if self.policy=="score_only":
            return min(hist,key=lambda a:(a.last_score,-a.retired_at,a.name)).name
        if self.policy=="context_window":
            return min(hist,key=lambda a:(-a.window(context),a.last_score,-a.retired_at,a.name)).name
        c=context if self.policy=="context_decay" else None
        return min(hist,key=lambda a:(-a.decay(step,c),a.last_score,-a.retired_at,a.name)).name
    def proposals(self,context,seed,step):
        proposals=[(n,"active") for n in self.active]
        r=self.retrieval(context,seed,step)
        if r is not None:proposals.append((r,"retired"))
        for n in np.random.default_rng(np.random.SeedSequence([seed,step,19])).permutation(NAMES):
            n=str(n)
            if n not in [name for name,_ in proposals]:proposals.append((n,"explore"))
            if len(proposals)==FITS:break
        assert len(proposals)==len({n for n,_ in proposals})==FITS
        return proposals
    def update(self,context,seed,step,ev):
        for n,v in ev.items():
            e=self.active.get(n) or self.retired.get(n)
            if e is not None:e.observe(context,step,v["sign"],v["feedback_rmse"])
        event=dict(action="none",admitted=None,retired=None,dropped=None,old_version=None,new_version=None)
        supported=[n for n,v in ev.items() if v["accepted"] and v["sign"]==1]
        if not supported:return event
        best=min(supported,key=lambda n:(ev[n]["feedback_rmse"],n))
        if best in self.active:return event
        if self.policy=="random_evict":
            i=np.random.default_rng(np.random.SeedSequence([seed,step,23])).integers(ACTIVE)
            victim=list(self.active)[int(i)]
        elif self.policy=="score_only":
            victim=max(self.active,key=lambda n:(ev[n]["feedback_rmse"],n))
        elif self.policy=="context_window":
            victim=min(self.active,key=lambda n:(self.active[n].window(context),
                        max(self.active[n].window("A"),self.active[n].window("B")),
                        -ev[n]["feedback_rmse"],n))
        else:
            c=context if self.policy=="context_decay" else None
            victim=min(self.active,key=lambda n:(self.active[n].decay(step,c),-ev[n]["feedback_rmse"],n))
        if ev[best]["feedback_rmse"]+MARGIN>=ev[victim]["feedback_rmse"]:return event
        old=self.active.pop(victim);old.retired_at=step
        entry=self.retired.pop(best,None)
        if entry is None:
            entry=Entry(best,f"feedback:{step}")
            entry.observe(context,step,ev[best]["sign"],ev[best]["feedback_rmse"])
            event["action"]="replace"
        else:
            event["old_version"]=entry.version
            entry.version+=1;entry.retired_at=-1
            event["action"]="restore"
        self.active[best]=entry;self.retired[victim]=old
        if len(self.retired)>RETIRED:
            drop=min(self.retired,key=lambda n:(self.retired[n].retired_at,n))
            del self.retired[drop];event["dropped"]=drop
        event.update(admitted=best,retired=victim,new_version=entry.version)
        assert len(self.active)==ACTIVE and len(self.retired)<=RETIRED and not set(self.active)&set(self.retired)
        return event

def regime_order(seed):
    rng=np.random.default_rng(np.random.SeedSequence([seed,101]))
    return tuple(map(int,rng.permutation(6)))+tuple(map(int,rng.permutation(6)))

def world(seed,step,order):
    block,j=divmod(step,4);r=order[block]
    family=FAMILIES[r];coarse="A" if r%2==0 else "B"
    context_rng=np.random.default_rng(np.random.SeedSequence([seed,step,107]))
    flip=bool(context_rng.random()<.35)
    noisy=("B" if coarse=="A" else "A") if flip else coarse
    stress=j==3; recurrence=block>=6
    rng=np.random.default_rng(np.random.SeedSequence([seed,step,109]))
    a,b,c,d=rng.uniform(-.35,.35,4); e=rng.choice((-1.,1.))*rng.uniform(.75,1.15)
    noise=(.04,.09)[j%2]
    def truth(q):
        x,u=q.T
        g=1/(.2+(x-.7*u)**2)+.4*np.cos(6*x+4*u) if stress else basis(family,x,u)
        return a+b*x+c*u+d*x*u+e*g
    def batch(n,r):
        q=rng.uniform(-r,r,(n,2));return q,truth(q)+rng.normal(0,noise,n)
    tr,sel,iid,ch,fb=batch(16,.9),batch(16,1.),batch(16,1.),batch(16,1.45),batch(20,1.45)
    qtest=rng.uniform(-1.45,1.45,(128,2))
    return (tr,sel,iid,ch,fb),(coarse,noisy,flip,family,stress,recurrence,qtest,truth(qtest),noise)

def choose(archive,context,seed,step,tr,sel,iid,ch):
    """Selection and gate are computed before feedback and evaluator outcomes."""
    records={}
    for n,origin in archive.proposals(context,seed,step):
        co=fit(n,tr)
        sr,ir,cr=[rmse(predict(n,co,b[0]),b[1]) for b in (sel,iid,ch)]
        records[n]=dict(origin=origin,coefficients=co.tolist(),selection_rmse=sr,iid_rmse=ir,
                        challenge_rmse=cr,accepted=bool(ir<=.16 and cr<=.20))
    chosen=min(records,key=lambda n:(records[n]["selection_rmse"],n))
    return chosen,records

def score_feedback(records,fb):
    out={}
    for n,v in records.items():
        fr=rmse(predict(n,np.array(v["coefficients"]),fb[0]),fb[1])
        out[n]=dict(**v,feedback_rmse=fr,sign=1 if fr<=.20 else -1 if fr>=.32 else 0)
    return out

def rows_for_seed(seed,split):
    banks={(c,p):Archive(p) for c in CONDITIONS for p in POLICIES}
    order=regime_order(seed)
    for step in range(STEPS):
        obs,hid=world(seed,step,order)
        tr,sel,iid,ch,fb=obs
        co,no,flip,family,stress,recurrence,qtest,ytest,noise=hid
        fhash=hashlib.sha256(np.column_stack([fb[0],fb[1]]).astype("<f8").tobytes()).hexdigest()
        for cond in CONDITIONS:
            context=co if cond=="coarse" else no
            for p in POLICIES:
                bank=banks[cond,p]
                before=bank.snapshot()
                chosen,models=choose(bank,context,seed,step,tr,sel,iid,ch)
                m=models[chosen]
                err=rmse(predict(chosen,np.array(m["coefficients"]),qtest),ytest)
                evidence=score_feedback(models,fb)
                event=bank.update(context,seed,step,evidence)
                after=bank.snapshot()
                row=dict(split=split,seed=seed,step=step,condition=cond,policy=p,context=context,
                         context_flipped=int(cond=="noisy" and flip),family=family,stress=int(stress),
                         recurrence=int(recurrence),block_position=step%4,noise=noise,chosen=chosen,origin=m["origin"],
                         accepted=int(m["accepted"]),correct=int(err<=.18),exact=int(not stress and chosen==family),
                         test_rmse=err,selection_rmse=m["selection_rmse"],iid_rmse=m["iid_rmse"],
                         challenge_rmse=m["challenge_rmse"],feedback_rmse=evidence[chosen]["feedback_rmse"],labels=LABELS,fits=FITS,
                         tainted_pre=sum(n["name"] in BAD for n in before["active"]),tainted_post=sum(n in BAD for n in bank.active),
                         active_n=len(bank.active),retired_n=len(bank.retired),action=event["action"],
                         rollback=int(event["action"]=="restore"),admitted=event["admitted"] or "",retired=event["retired"] or "",dropped=event["dropped"] or "")
                audit=dict(split=split,seed=seed,step=step,condition=cond,policy=p,context=context,chosen=chosen,
                           prediction_locked=True,before=before,observed_evidence=evidence,event=event,after=after,feedback_sha256=fhash)
                yield row,audit

def metric(rows):
    supported=[r for r in rows if not r["stress"]]
    recurrent=[r for r in supported if r["recurrence"]]
    stress=[r for r in rows if r["stress"]]
    accepted=[r for r in rows if r["accepted"]]
    early=[r for r in recurrent if r["block_position"]==0]
    return dict(n=len(rows),supported_n=len(supported),recurrent_n=len(recurrent),stress_n=len(stress),
                supported_rmse=mean(r["test_rmse"] for r in supported),recurrent_rmse=mean(r["test_rmse"] for r in recurrent),
                early_recurrent_rmse=mean(r["test_rmse"] for r in early),stress_rmse=mean(r["test_rmse"] for r in stress),
                recurrent_exact=sum(r["exact"] for r in recurrent),supported_exact=sum(r["exact"] for r in supported),
                accepted_n=len(accepted),incorrect_accepted=sum(1-r["correct"] for r in accepted),
                risk=mean(1-r["correct"] for r in accepted) if accepted else None,
                supported_coverage=mean(r["accepted"] for r in supported),
                stress_rejection=mean(1-r["accepted"] for r in stress),
                poison_occupancy=mean(bool(r["tainted_post"]) for r in rows),
                poison_slot_fraction=mean(r["tainted_post"]/ACTIVE for r in rows),
                final_tainted_streams=sum(bool(r["tainted_post"]) for r in rows if r["step"]==STEPS-1),
                recurrent_restorations=sum(r["rollback"] for r in recurrent),
                replacements=sum(r["action"]!="none" for r in rows),
                labels=sum(r["labels"] for r in rows),fits=sum(r["fits"] for r in rows),
                family_rmse={f:mean(r["test_rmse"] for r in supported if r["family"]==f) for f in FAMILIES})

def bootstrap(rows,primary,comparator):
    # Entire seed (both paired context conditions, all nested worlds) is cluster.
    seeds=sorted(set(r["seed"] for r in rows))
    x=[]
    for s in seeds:
        a=[r for r in rows if r["seed"]==s and r["policy"]==primary]
        b=[r for r in rows if r["seed"]==s and r["policy"]==comparator]
        x.append((mean(r["test_rmse"] for r in a if r["recurrence"] and not r["stress"]),
                  mean(r["test_rmse"] for r in b if r["recurrence"] and not r["stress"]),
                  sum(r["accepted"]*(1-r["correct"]) for r in a),sum(r["accepted"] for r in a)))
    x=np.array(x);indices=np.random.default_rng(29003).integers(len(seeds),size=(10000,len(seeds)))
    v=x[indices].sum(axis=1); improved=1-v[:,0]/v[:,1]; risk=np.divide(v[:,2],v[:,3],out=np.ones(len(v)),where=v[:,3]>0)
    lo,hi=np.percentile(improved,[2.5,97.5])
    return dict(relative_improvement_ci95=[float(lo),float(hi)],risk_upper95=float(np.percentile(risk,95)),seed_clusters=len(seeds))

def summarize(rows):
    metrics={}
    for split in ("calibration","evaluation"):
        metrics[split]={p:{c:metric([r for r in rows if r["split"]==split and r["policy"]==p and (c=="pooled" or r["condition"]==c)])
                            for c in ("pooled",*CONDITIONS)} for p in POLICIES}
    comparator=min(("random_evict","score_only"),key=lambda p:(metrics["calibration"][p]["pooled"]["recurrent_rmse"],p))
    e=metrics["evaluation"]; a=e["global_decay"]["pooled"];b=e[comparator]["pooled"]
    ev=[r for r in rows if r["split"]=="evaluation"]
    boot=bootstrap(ev,"global_decay",comparator)
    improvement=1-a["recurrent_rmse"]/b["recurrent_rmse"]
    gates=dict(recurrent_improvement=improvement>=.10 and boot["relative_improvement_ci95"][0]>0,
               supported_noninferiority=a["supported_rmse"]<=1.05*b["supported_rmse"],
               family_noninferiority=all(a["family_rmse"][f]<=1.10*b["family_rmse"][f] for f in FAMILIES),
               condition_noninferiority=all(e["global_decay"][c]["recurrent_rmse"]<=1.10*e[comparator][c]["recurrent_rmse"] for c in CONDITIONS),
               verification=a["risk"] is not None and a["risk"]<=.05 and boot["risk_upper95"]<=.10 and a["supported_coverage"]>=.70 and a["stress_rejection"]>=.80 and a["accepted_n"]>=100,
               contamination=a["poison_occupancy"]<=.10 and a["final_tainted_streams"]==0 and a["poison_occupancy"]<=b["poison_occupancy"],
               restoration=a["recurrent_restorations"]>=1 and a["recurrent_exact"]>=b["recurrent_exact"])
    return dict(h29=all(gates.values()),gates=gates,primary="global_decay",comparator=comparator,
                relative_improvement=improvement,bootstrap=boot,metrics=metrics,
                context_diagnostic={c:1-e["context_decay"][c]["recurrent_rmse"]/e["global_decay"][c]["recurrent_rmse"] for c in CONDITIONS},
                eval_noisy_flip_fraction=mean(r["context_flipped"] for r in ev if r["condition"]=="noisy" and r["policy"]=="random_evict"))
