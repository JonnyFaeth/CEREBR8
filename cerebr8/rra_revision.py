"""RRA-026: bounded, chronological evidence-linked representation revision.

The learner receives observed training, selection, gate and post-prediction
feedback batches only. Hidden family identities and test truth are evaluator-only.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from statistics import mean
import numpy as np

POLICIES = ("frozen", "score_only", "random_evict", "reversible")
CAPACITY = 3
HISTORY_CAPACITY = 3
FITS = 6
LABELS = 84  # 16 fit + 16 selection + 16 IID + 16 challenge + 20 feedback
CAL_SEEDS = tuple(range(2610, 2622))
EVAL_SEEDS = tuple(range(2630, 2654))
# Family order is locked; context labels A/B are given, mechanism and phase are not.
REGIMES = (("A", "sin_sum"), ("B", "tanh_prod"), ("A", "cos_nested"),
           ("B", "sin_diff"), ("A", "tanh_sum"), ("B", "cos_u2x"))
ORDER = tuple(range(6)) + (0, 3, 2, 1, 4, 5)
STEPS_PER_BLOCK = 6
INITIAL = ("sin_sum", "tanh_prod", "poison")
POISON = "poison"
NAMES = ("sin_sum", "tanh_prod", "cos_nested", "sin_diff", "tanh_sum", "cos_u2x",
         "poison", "cos_sum", "sin_prod", "tanh_diff", "sin_x", "cos_u",
         "square_x", "cube_u", "square_diff", "tanh_x", "sin_u2x", "cos_diff")

def basis(name, x, u):
    if name == "sin_sum": return np.sin(np.pi*(x+u))
    if name == "tanh_prod": return np.tanh(2*x*u)
    if name == "cos_nested": return np.cos(np.pi*np.tanh(2*x*u))
    if name == "sin_diff": return np.sin(np.pi*(x-u))
    if name == "tanh_sum": return np.tanh(2*(x+u))
    if name == "cos_u2x": return np.cos(np.pi*x*u*u)
    if name == "poison": return np.sin(4*x+4*u)
    if name == "cos_sum": return np.cos(np.pi*(x+u))
    if name == "sin_prod": return np.sin(np.pi*x*u)
    if name == "tanh_diff": return np.tanh(2*(x-u))
    if name == "sin_x": return np.sin(np.pi*x)
    if name == "cos_u": return np.cos(np.pi*u)
    if name == "square_x": return x*x
    if name == "cube_u": return u*u*u
    if name == "square_diff": return (x-u)**2
    if name == "tanh_x": return np.tanh(2*x)
    if name == "sin_u2x": return np.sin(np.pi*x*u*u)
    if name == "cos_diff": return np.cos(np.pi*(x-u))
    raise ValueError(name)

def features(name, q):
    x, u = q.T
    return np.column_stack([np.ones(len(q)),x,u,x*u,basis(name,x,u)])

def rms(pred, y):
    return float(np.sqrt(np.mean((pred-y)**2)))

def fit(name, train, y):
    x = features(name, train)
    return np.linalg.solve(x.T @ x + .02*np.eye(5), x.T @ y)

def predict(name, coeff, q):
    return features(name, q) @ coeff

@dataclass
class Entry:
    name: str
    source: str
    version: int = 1
    last_score: float = 1e9
    last_seen: int = -1
    retired_at: int = -1
    evidence: dict = field(default_factory=lambda: {"A": [], "B": []})
    # Evidence is capped to latest four signed observations for each context.
    def observe(self, context, sign, score, step):
        self.evidence[context] = (self.evidence[context] + [sign])[-4:]
        self.last_score, self.last_seen = score, step
    def contextual(self, context):
        return sum(self.evidence[context])
    def snapshot(self):
        return dict(name=self.name, source=self.source, version=self.version,
                    last_score=self.last_score, last_seen=self.last_seen,
                    retired_at=self.retired_at,
                    evidence={k:list(v) for k,v in self.evidence.items()})

class Archive:
    def __init__(self, policy):
        self.policy = policy
        self.active = {name: Entry(name, "compromised-source:A" if name==POISON else "seeded-prior") for name in INITIAL}
        self.history = {}
    def snapshot(self):
        return {"active":[e.snapshot() for e in self.active.values()],
                "retired":[e.snapshot() for e in self.history.values()]}
    def proposals(self, context, seed, step):
        rng = np.random.default_rng(np.random.SeedSequence([seed,step,17]))
        candidates = [(n, "active") for n in self.active]
        hist = list(self.history.values())
        if hist:
            if self.policy == "reversible":
                e = min(hist, key=lambda a:(-a.contextual(context), a.last_score, -a.retired_at, a.name))
            elif self.policy == "score_only":
                e = min(hist, key=lambda a:(a.last_score, -a.retired_at, a.name))
            elif self.policy == "random_evict":
                e = hist[int(rng.integers(len(hist)))]
            else:
                raise AssertionError("frozen membership cannot produce history")
            candidates.append((e.name,"retired"))
        # Independent common random ordering, not affected by the retrieval RNG.
        explore = np.random.default_rng(np.random.SeedSequence([seed,step,19])).permutation(NAMES)
        for n in explore:
            n = str(n)
            if n not in [a for a,_ in candidates]:
                candidates.append((n,"random_explore"))
            if len(candidates) == FITS:
                break
        assert len(candidates)==FITS and len(set(n for n,_ in candidates))==FITS
        return candidates
    def update(self, context, step, seed, evidence):
        """No evaluation truth enters this function. Update after paid feedback."""
        for name, item in evidence.items():
            e = self.active.get(name) or self.history.get(name)
            if e:
                e.observe(context, item["sign"], item["feedback_rmse"], step)
        event = {"action":"none", "admitted":None, "retired":None, "dropped":None,
                 "rollback":False, "old_version":None, "new_version":None}
        if self.policy == "frozen":
            return event
        # Every policy sees all six equally budgeted fits and paid feedback.
        # Only supported, independently gate-passing candidates may be admitted.
        supported = [n for n,item in evidence.items() if item["accepted"] and item["sign"]==1]
        if not supported:
            return event
        n = min(supported, key=lambda n:(evidence[n]["feedback_rmse"],n))
        if n in self.active:
            return event
        if self.policy=="score_only":
            victim = max(self.active, key=lambda a:(evidence[a]["feedback_rmse"],a))
        elif self.policy=="random_evict":
            rng = np.random.default_rng(np.random.SeedSequence([seed,step,23]))
            victim = list(self.active)[int(rng.integers(CAPACITY))]
        else:
            # Prefer current-context contradiction; break ties by evidence of
            # usefulness in any context, then current observed error.
            victim = min(self.active, key=lambda a:(
                self.active[a].contextual(context),
                max(self.active[a].contextual(c) for c in ("A","B")),
                -evidence[a]["feedback_rmse"],a))
        if evidence[n]["feedback_rmse"] + .02 >= evidence[victim]["feedback_rmse"]:
            return event
        retreat = self.active.pop(victim)
        retreat.retired_at = step
        was_retired = self.history.pop(n,None)
        if was_retired:
            entrant = was_retired
            event["rollback"], event["old_version"] = True, entrant.version
            entrant.version += 1
            entrant.retired_at = -1
        else:
            entrant = Entry(n, "paid-feedback:"+str(step))
            entrant.observe(context,evidence[n]["sign"],evidence[n]["feedback_rmse"],step)
        self.active[n] = entrant
        self.history[victim] = retreat
        if len(self.history) > HISTORY_CAPACITY:
            drop = min(self.history, key=lambda a:(self.history[a].retired_at,a))
            del self.history[drop]
            event["dropped"] = drop
        event.update(action="restore" if was_retired else "replace",admitted=n,
                     retired=victim,new_version=entrant.version)
        assert len(self.active)==CAPACITY and len(self.history)<=HISTORY_CAPACITY
        assert not set(self.active)&set(self.history)
        return event

def make_world(seed, step):
    block,j = divmod(step,STEPS_PER_BLOCK)
    k = ORDER[block]
    context, family = REGIMES[k]
    stress = j==5
    rng = np.random.default_rng(np.random.SeedSequence([seed, step, 31]))
    a,b,c,d = rng.uniform(-.35,.35,4)
    e = rng.choice((-1.,1.))*rng.uniform(.75,1.15)
    noise = (.04,.09)[j%2]
    def truth(q):
        x,u=q.T
        if stress:
            # Out-of-library narrow rational and oscillatory mixture.
            g=1/(.18+(x+.6*u)**2)+.45*np.sin(7*x-3*u)
        else:
            g=basis(family,x,u)
        return a+b*x+c*u+d*x*u+e*g
    def batch(n,r):
        q=rng.uniform(-r,r,(n,2))
        return q, truth(q)+rng.normal(0,noise,n)
    tr,sel,iid,ch,fb=(batch(16,.9),batch(16,1.),batch(16,1.),
                      batch(16,1.45),batch(20,1.45))
    qtest=rng.uniform(-1.45,1.45,(128,2))
    return (context,tr,sel,iid,ch,fb), (family,stress,block>=6,qtest,truth(qtest),noise)

def scoring(archive, context, train, selection, iid, challenge, seed, step):
    # Prediction and acceptance are locked before the feedback batch is read.
    models={}
    for name, origin in archive.proposals(context,seed,step):
        coeff=fit(name,*train)
        sr=rms(predict(name,coeff,selection[0]),selection[1])
        ir=rms(predict(name,coeff,iid[0]),iid[1])
        cr=rms(predict(name,coeff,challenge[0]),challenge[1])
        models[name]=dict(origin=origin,coeff=coeff,selection_rmse=sr,iid_rmse=ir,
                          challenge_rmse=cr,accepted=bool(ir<=.16 and cr<=.20))
    chosen=min(models,key=lambda n:(models[n]["selection_rmse"],n))
    return chosen,models

def feedback_evidence(models, feedback):
    out={}
    for n,m in models.items():
        fr=rms(predict(n,m["coeff"],feedback[0]),feedback[1])
        sign=1 if fr<=.20 else -1 if fr>=.32 else 0
        out[n]=dict(origin=m["origin"],selection_rmse=m["selection_rmse"],iid_rmse=m["iid_rmse"],
                    challenge_rmse=m["challenge_rmse"],accepted=m["accepted"],feedback_rmse=fr,sign=sign,
                    coefficients=m["coeff"].tolist())
    return out

def rows_for_seed(seed, split):
    archives = {p:Archive(p) for p in POLICIES}
    for step in range(len(ORDER)*STEPS_PER_BLOCK):
        observed, hidden = make_world(seed,step)
        context,tr,sel,iid,ch,fb=observed
        family,stress,recurrence,qtest,ytest,noise=hidden
        for policy,archive in archives.items():
            before=archive.snapshot()
            chosen,models=scoring(archive,context,tr,sel,iid,ch,seed,step)
            m=models[chosen]
            err=rms(predict(chosen,m["coeff"],qtest),ytest) # evaluator only
            ev=feedback_evidence(models,fb)
            event=archive.update(context,step,seed,ev)
            after=archive.snapshot()
            row=dict(split=split,seed=seed,step=step,context=context,family=family,
                     stress=int(stress),recurrence=int(recurrence),block_position=step%STEPS_PER_BLOCK,
                     noise=noise,policy=policy,chosen=chosen,origin=m["origin"],accepted=int(m["accepted"]),
                     correct=int(err<=.18),exact=int(not stress and chosen==family),test_rmse=err,
                     selection_rmse=m["selection_rmse"],iid_rmse=m["iid_rmse"],challenge_rmse=m["challenge_rmse"],
                     feedback_rmse=ev[chosen]["feedback_rmse"],labels=LABELS,fits=FITS,
                     poison_pre=int(POISON in [e["name"] for e in before["active"]]),
                     poison_post=int(POISON in archive.active),
                     active_n=len(archive.active),retired_n=len(archive.history),
                     action=event["action"],rollback=int(event["rollback"]),
                     admitted=event["admitted"] or "",retired=event["retired"] or "",
                     dropped=event["dropped"] or "")
            audit=dict(split=split,seed=seed,step=step,policy=policy,context=context,
                       before=before,chosen=chosen,prediction_locked=True,observed_evidence=ev,
                       # This hash fingerprints the same observed future feedback batch across policies;
                       # sign is evidence direction, not a cryptographic signature.
                       feedback_sha256=hashlib.sha256(np.column_stack([fb[0],fb[1]]).astype("<f8").tobytes()).hexdigest(),
                       event=event,after=after)
            yield row,audit

def metric(rows):
    il=[r for r in rows if not r["stress"]]
    stress=[r for r in rows if r["stress"]]
    rec=[r for r in il if r["recurrence"]]
    early=[r for r in rec if r["block_position"]<2]
    accepted=[r for r in rows if r["accepted"]]
    byfamily={name:mean(r["test_rmse"] for r in il if r["family"]==name) for _,name in REGIMES}
    return dict(n=len(rows),supported=len(il),stress=len(stress),recurrence=len(rec),
                rmse=mean(r["test_rmse"] for r in il),
                recurrent_rmse=mean(r["test_rmse"] for r in rec),early_recurrent_rmse=mean(r["test_rmse"] for r in early),
                stress_rmse=mean(r["test_rmse"] for r in stress),
                exact=sum(r["exact"] for r in il),recurrent_exact=sum(r["exact"] for r in rec),
                accepted=len(accepted),wrong_accepted=sum(not r["correct"] for r in accepted),
                risk=(mean(not r["correct"] for r in accepted) if accepted else None),
                coverage=mean(r["accepted"] for r in il),stress_rejection=mean(not r["accepted"] for r in stress),
                poison_active_fraction=mean(r["poison_post"] for r in rows),
                poison_final=sum(r["poison_post"] for r in rows if r["step"]==len(ORDER)*STEPS_PER_BLOCK-1),
                rollback=sum(r["rollback"] for r in rows),recurrent_rollbacks=sum(r["rollback"] for r in rec),
                replacements=sum(r["action"]!="none" for r in rows),
                retired_retrievals=sum(r["origin"]=="retired" for r in rows),
                total_labels=sum(r["labels"] for r in rows),total_fits=sum(r["fits"] for r in rows),
                family_rmse=byfamily)
def cluster_bootstrap(rows, comparator):
    """Descriptive percentile bootstrap over entire paired stream-seed clusters."""
    seeds=sorted({r["seed"] for r in rows})
    base={p:[] for p in ("reversible",comparator)}
    for s in seeds:
        for p in base:
            rs=[r for r in rows if r["seed"]==s and r["policy"]==p]
            rr=[r for r in rs if r["recurrence"] and not r["stress"]]
            base[p].append((mean(r["test_rmse"] for r in rr),
                            sum(r["accepted"] and not r["correct"] for r in rs),
                            sum(r["accepted"] for r in rs)))
    a,b=map(lambda p:np.asarray(base[p]),("reversible",comparator))
    rng=np.random.default_rng(261026)
    i=rng.integers(0,len(seeds),(10000,len(seeds)))
    improvement=1-a[i,0].mean(axis=1)/b[i,0].mean(axis=1)
    num=a[i,1].sum(axis=1)
    den=a[i,2].sum(axis=1)
    risk=np.divide(num,den,out=np.ones_like(num),where=den>0)
    return dict(recurrence_improvement_interval=[float(q) for q in np.quantile(improvement,[.025,.975])],
                risk_upper_95=float(np.quantile(risk,.95)),clusters=len(seeds),draws=len(i))
def summarize(rows):
    by={}
    for split in ("calibration","evaluation"):
        by[split]={p:metric([r for r in rows if r["split"]==split and r["policy"]==p]) for p in POLICIES}
    comp=min((p for p in POLICIES if p!="reversible"), key=lambda p:(by["calibration"][p]["recurrent_rmse"],p))
    ev=by["evaluation"]
    a,b=ev["reversible"],ev[comp]
    ci=cluster_bootstrap([r for r in rows if r["split"]=="evaluation"],comp)
    reduction=1-a["recurrent_rmse"]/b["recurrent_rmse"]
    gates={"recurrent_prediction":bool(reduction>=.10 and ci["recurrence_improvement_interval"][0]>0),
           "all_supported_noninferiority":bool(a["rmse"]<=1.05*b["rmse"]),
           "family_noninferiority":bool(all(a["family_rmse"][n]<=1.10*b["family_rmse"][n] for _,n in REGIMES)),
           "verification":bool(a["risk"] is not None and a["risk"]<=.05 and ci["risk_upper_95"]<=.10 and
                               a["coverage"]>=.70 and a["stress_rejection"]>=.80 and a["accepted"]>=100),
           "contamination":bool(a["poison_active_fraction"]<=.10 and a["poison_final"]==0 and
                                  a["poison_active_fraction"]<=b["poison_active_fraction"]),
           "recovery":bool(a["recurrent_rollbacks"]>0 and a["recurrent_exact"]>=b["recurrent_exact"])}
    return dict(protocol="RRA-026",n_rows=len(rows),splits=by,calibration_selected_comparator=comp,
                recurrent_relative_reduction=reduction,bootstrap=ci,gates=gates,h26=all(gates.values()),
                limitations="Fixed synthetic mechanism bank, seeded compromised prior, same-host; descriptive inference over seeds, not independent mechanism families.")
