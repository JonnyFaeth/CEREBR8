"""Cost-sensitive staged hypothesis selection with repeated noisy measurements.

A finite scoring ensemble; not a calibrated posterior or unbounded inference.
"""
import heapq, math, random
from cerebr8.rea_open import compose, OPS, DOMAIN

FAMILIES=('base_clean','base_noisy','broad_clean','broad_noisy','beyond_broad','random','heterogeneous')

def make_world(seed,family,base,primitive,broad):
    rng=random.Random(seed);xs=list(range(DOMAIN));rng.shuffle(xs)
    bset=set(base);whole=bset|set(broad)
    if family.startswith('base') or family=='heterogeneous': truth=rng.choice(base)
    elif family.startswith('broad'): truth=rng.choice(broad)
    elif family=='beyond_broad':
        truth=0
        while truth in whole:
            a,b,c=rng.sample(primitive,3)
            truth=compose(compose(a,b,rng.choice(OPS)),c,rng.choice(OPS))
    elif family=='random':
        truth=rng.getrandbits(DOMAIN)
        while truth in whole:truth=rng.getrandbits(DOMAIN)
    else:raise ValueError(family)
    p=rng.choice((.10,.20,.30)) if family in ('base_noisy','broad_noisy') else 0.
    # Heterogeneous observation quality conditional on an independently selected coordinate.
    noisy_bit=rng.randrange(7) if family=='heterogeneous' else None
    def observe(x):
        q=(.35 if x>>noisy_bit&1 else .03) if noisy_bit is not None else p
        return [(int(x)),int((truth>>x&1)^(rng.random()<q))]
    pairs=[[observe(x),observe(x)] for x in xs[:16]]
    triage=[observe(x) for x in xs[16:24]]
    verify=[observe(x) for x in xs[24:32]]
    return dict(seed=seed,family=family,truth=hex(truth),p=p,heterogeneous_bit=noisy_bit,pairs=pairs,
                triage=triage,verify=verify,test=xs[64:])

def noise_estimate(pairs):
    conflicts=sum(a[1]!=b[1] for a,b in pairs)
    # Shrink a pair-disagreement frequency; convert d=2p(1-p) for p<1/2.
    d=min(.455,(conflicts+.5)/(len(pairs)+2))
    return min(.35,max(.02,(1-math.sqrt(1-2*d))/2)),conflicts

def evidence_masks(labels):
    # Separate first, second and distinct observed input masks so duplicate labels count twice.
    masks=[0,0];observed=[0,0]
    for x,y in labels:
        bit=1<<x;i=int(bool(masks[0]&bit))
        if masks[i]&bit:raise ValueError('more than two observations at one state')
        masks[i]|=bit
        if y:observed[i]|=bit
    return tuple(zip(masks,observed))

def rank(candidates,labels):
    masks=evidence_masks(labels)
    return heapq.nsmallest(256, ( (sum(((m^y)&x).bit_count() for x,y in masks),m) for m in candidates))

def ensemble(ranks,p):
    groups=[g for g in ranks if g];best=min(e for g in groups for e,_ in g)
    odds=p/(1-p)
    weights=[(m,odds**(e-best)/len(g)) for g in groups for e,m in g]
    total=sum(w for _,w in weights)
    return [(m,w/total) for m,w in weights],best

def predict(ens,xs):
    # Exact same rounding for reproducibility, confidence thresholds use this value.
    return [min(1.,max(0.,round(sum(w for m,w in ens if m>>x&1),12))) for x in xs]

def initial_diagnostic(base,pairs,triage,p,conflicts):
    training=[a for pair in pairs for a in pair]
    br=rank(base,training);ens,best=ensemble([br],p)
    pp=predict(ens,[x for x,_ in triage])
    # Error among agreed duplicate pairs, discount expected agreeing-but-wrong pairs.
    agreement_misfit=(best-conflicts)/max(1,2*(len(pairs)-conflicts))
    expected_agree_wrong=p*p/((1-p)**2+p*p)
    # Compare triage forced error to its noise-adjusted expected error.
    triage_error=sum((q>=.5)!=bool(y) for q,(_,y) in zip(pp,triage))/len(triage)
    expected_error=sum(p+(1-2*p)*min(q,1-q) for q in pp)/len(pp)
    score=max(0.,agreement_misfit-expected_agree_wrong)+max(0.,triage_error-expected_error)
    return dict(initial_best=best,score=round(score,12),agreement_misfit=agreement_misfit,
                triage_error=triage_error,triage_expected_error=expected_error,
                initial_candidate_evals=len(base),initial_vote_evals=len(ens)*len(triage),
                triage_probs=pp)

def solve(base,broad,pairs,triage,verify,test,p,expand,guard):
    # Triage labels may train the FINAL model; verification is never refitted.
    labels=[a for pair in pairs for a in pair]+triage
    br=rank(base,labels);extra=rank(broad,labels) if expand else []
    ens,best=ensemble([br,extra],p)
    pp=predict(ens,test);vp=predict(ens,[x for x,_ in verify])
    observed_v=[p+(1-2*p)*q for q in vp]
    loss=sum(-math.log(max(1e-12,q if y else 1-q)) for q,(_,y) in zip(observed_v,verify))/len(verify)
    train_unknown=best/len(labels)>p+.15
    check_unknown=loss>math.log(2)
    unknown=guard and (train_unknown or check_unknown)
    ad=[not unknown and max(q,1-q)>=.9 for q in pp]
    return dict(probs=pp,verify_probs=vp,validation_loss=loss,train_unknown=train_unknown,check_unknown=check_unknown,
                unknown=unknown,admitted=ad,best_mismatch=best,candidate_evals=len(base)+(len(broad) if expand else 0),
                vote_evals=len(ens)*(len(test)+len(verify)),candidate_count=len(ens),retained=[m for m,_ in ens])
