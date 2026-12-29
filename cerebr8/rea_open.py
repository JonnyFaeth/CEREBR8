"""Open-world model adequacy primitives: bounded compositional search and reserved validation."""
from math import exp,log
from itertools import combinations
import random
from cerebr8.rea import candidate_library

DOMAIN=128
ALL=(1<<DOMAIN)-1
OPS=('xor','and','or')
def compose(a,b,op):
    if op=='xor':return a^b
    if op=='and':return a&b
    if op=='or':return a|b
    raise ValueError(op)
def make_library():
    lib=candidate_library(7)
    base=sorted(m for _,m in lib)
    # Explicit signed two-variable AND/OR/parity primitives, deduplicated semantically.
    primitive=set()
    for i,j in combinations(range(7),2):
        for si in (0,1):
            for sj in (0,1):
                a=sum((((x>>i)&1)^si)<<x for x in range(DOMAIN))
                b=sum((((x>>j)&1)^sj)<<x for x in range(DOMAIN))
                primitive.update(compose(a,b,op) for op in OPS)
    primitive=sorted(primitive)
    broad=set();base_set=set(base)
    for a,b in combinations(primitive,2):
        for op in OPS:broad.add(compose(a,b,op))
    broad=sorted(broad-base_set)
    return base,primitive,broad,3*len(primitive)*(len(primitive)-1)//2

def world(seed,family,base,primitive):
    rng=random.Random(seed);xs=list(range(DOMAIN));rng.shuffle(xs)
    train,verify,test=xs[:24],xs[24:32],xs[64:]
    if family in ('known','noisy'):truth=rng.choice(base)
    elif family=='novel':
        truth=rng.choice(base);known=set(base)
        while truth in known:
            a,b=rng.sample(primitive,2);truth=compose(a,b,rng.choice(OPS))
    else:
        known=set(base);truth=rng.getrandbits(DOMAIN)
        while truth in known:truth=rng.getrandbits(DOMAIN)
    flips=sorted(rng.sample(train+verify,4)) if family=='noisy' else []
    observed=truth
    for x in flips:observed^=1<<x
    return dict(seed=seed,family=family,train=train,verify=verify,test=test,truth=hex(truth),observed=hex(observed),flips=flips)

def score(m,mask,obs):return ((m^obs)&mask).bit_count()
def rank_masks(masks,mask,obs):return sorted((score(m,mask,obs),m) for m in masks)
def propose(base,ranke,mask,obs):
    anchors=[m for _,m in ranke[:12]];known=set(base);grown=set();attempts=0
    for a in anchors:
        for b in base:
            for op in OPS:
                attempts+=1
                m=compose(a,b,op)
                if m not in known:grown.add(m)
    ranked=rank_masks(grown,mask,obs)
    return ranked,attempts,len(grown)
def posterior(base_rank,extra_rank):
    # Equal prior mass for groups, uniform within retained candidate sets, truncated list
    # (data-dependent and thus a scoring ensemble rather than calibrated Bayesian posterior).
    groups=[base_rank[:256]]
    if extra_rank:groups.append(extra_rank[:256])
    best=min(e for group in groups for e,_ in group)
    vals=[]
    for g in groups:
        vals.extend((m,exp(-log(9)*(e-best))/len(g)) for e,m in g)
    norm=sum(v for _,v in vals)
    return [(m,v/norm) for m,v in vals],best
def predictions(ensemble,xs):
    return [round(sum(v for m,v in ensemble if m>>x&1),12) for x in xs]
def verification(probs,ys):
    hard=sum((p>=.5)!=bool(y) for p,y in zip(probs,ys))
    loss=sum(-log(max(1e-12,p if y else 1-p)) for p,y in zip(probs,ys))/len(ys)
    return hard,loss
def admissions(probs,unknown):
    return [not unknown and max(p,1-p)>=.9 for p in probs]
