"""Finite Bayesian-style active learning with a random-table alternative.

Structured models have deterministic latent functions and discrete label flip rates.
Null has an independent fair latent bit for each state conditional on flip rate.
All methods share inference; only acquisition score differs.
"""
import itertools,math,random
import numpy as np

DOMAIN=64
NOISE=np.array([.01,.10,.20,.35],dtype=float)
FAMILIES=('base_clean','base_noisy','broad_clean','broad_noisy','beyond_broad','random','heterogeneous')
OPS=('and','or','xor')
def op(a,b,name):
    if name=='and':return a&b
    if name=='or':return a|b
    if name=='xor':return a^b
    raise ValueError(name)

def library():
    full=(1<<DOMAIN)-1
    literals=[sum((((x>>i)&1)^s)<<x for x in range(DOMAIN)) for i in range(6) for s in (0,1)]
    primitive=set();base={0,full,*literals}
    for i,j in itertools.combinations(range(6),2):
        for a,b in itertools.product((0,1),repeat=2):
            l,r=literals[2*i+a],literals[2*j+b]
            primitive.add(l&r)
            base.update(op(l,r,n) for n in OPS)
    broad=set()
    for a,b in itertools.combinations(sorted(primitive),2):broad.update(op(a,b,n) for n in OPS)
    return sorted(base),sorted(primitive),sorted(broad-base)

def make_world(seed,family,base,prim,broad):
    rng=random.Random(seed);states=list(range(DOMAIN));rng.shuffle(states)
    allm=set(base)|set(broad)
    if family.startswith('base') or family=='heterogeneous':truth=rng.choice(base)
    elif family.startswith('broad'):truth=rng.choice(broad)
    elif family=='beyond_broad':
        truth=0
        while truth in allm:
            a,b,c=rng.sample(prim,3);truth=op(op(a,b,rng.choice(OPS)),c,rng.choice(OPS))
    elif family=='random':
        truth=rng.getrandbits(DOMAIN)
        while truth in allm:truth=rng.getrandbits(DOMAIN)
    else:raise ValueError(family)
    p=rng.choice((.10,.20,.35)) if family.endswith('noisy') else .0
    h=rng.randrange(6) if family=='heterogeneous' else None
    def probability(x):return (.35 if (x>>h&1) else .02) if h is not None else p
    def observed(x):return int((truth>>x&1)^(rng.random()<probability(x)))
    # Common conditional noise draws: same world/state/visit for every method.
    pool,verify,test=states[:32],states[32:40],states[40:]
    return dict(seed=seed,family=family,truth=hex(truth),p=p,heterogeneous_bit=h,
                pool=pool,verify=verify,test=test,obs={str(x):[observed(x) for _ in range(3)] for x in pool},
                verify_obs=[observed(x) for x in verify])

def entropy(p):
    p=np.clip(np.asarray(p,dtype=float),1e-15,1-1e-15)
    return -(p*np.log2(p)+(1-p)*np.log2(1-p))

class Inference:
    def __init__(self,table,nbase,include_null=True):
        self.T=table;self.nbase=nbase;self.K=len(NOISE);self.counts=np.zeros(DOMAIN,dtype=np.int64)
        self.total_evals=0
        mass=1/3 if include_null else 1/2
        self.W=np.vstack([np.full((nbase,self.K),mass/nbase/self.K),
                          np.full((len(table)-nbase,self.K),mass/(len(table)-nbase)/self.K)])
        self.z=np.full(self.K,mass/self.K if include_null else 0.)
        self.q=np.full((DOMAIN,self.K),.5)

    def observe(self,x,y):
        t=self.T[:,x,None]
        p=NOISE+(1-2*NOISE)*t
        r=NOISE+(1-2*NOISE)*self.q[x]
        self.W*=p if y else 1-p
        self.z*=r if y else 1-r
        self.q[x]*=(1-NOISE)/r if y else NOISE/(1-r)
        norm=self.W.sum()+self.z.sum()
        self.W/=norm;self.z/=norm
        self.counts[x]+=1
        self.total_evals+=len(self.T)*self.K+self.K

    def group_weights(self):
        return np.stack([self.W[:self.nbase].sum(axis=0),self.W[self.nbase:].sum(axis=0),self.z])

    def posterior_predict(self,xs):
        T=self.T[:,xs]
        latent=T.T@self.W.sum(axis=1)+self.q[xs]@self.z
        obs=T.T@(self.W@(1-2*NOISE)) + float(np.sum(self.W*NOISE)) + (NOISE+(1-2*NOISE)*self.q[xs])@self.z
        return np.clip(latent,0,1),np.clip(obs,0,1)

    def scores(self,eligible,unobserved,need_brier=True):
        X=self.T[:,eligible];q=self.q[eligible]
        gw=self.group_weights();_,obs=self.posterior_predict(eligible)
        h=entropy(obs)
        # Joint model+noise information, conditioning on exact latent truth and p.
        irreduc=float(np.sum(gw*entropy(NOISE)))
        bald=h-irreduc
        conditional=np.zeros((3,len(eligible),self.K))
        left=self.W[:self.nbase];right=self.W[self.nbase:]
        conditional[0]=X[:self.nbase].T@left*(1-2*NOISE)+left.sum(axis=0)*NOISE
        conditional[1]=X[self.nbase:].T@right*(1-2*NOISE)+right.sum(axis=0)*NOISE
        conditional[2]=(NOISE+(1-2*NOISE)*q)*self.z
        cp=np.divide(conditional,gw[:,None,:],out=np.full_like(conditional,.5),where=gw[:,None,:]>0)
        diagnostic=np.maximum(0,h-np.sum(gw[:,None,:]*entropy(cp),axis=(0,2)))
        brier=np.zeros(len(eligible))
        if need_brier and len(unobserved):
            # One-step expected latent Brier reduction on currently unseen acquisition-pool states.
            # E[Y_t Z_x]-E[Y_t]E[Z_x], for t!=x; null conditional independent given noise.
            Y=self.T[:,unobserved]
            qy=self.q[unobserved];qobs=NOISE+(1-2*NOISE)*q
            latent,_=self.posterior_predict(unobserved)
            cov=(Y.T@((self.W@(1-2*NOISE))[:,None]*X) +
                 (Y.T@(self.W@NOISE))[:,None] + (qy*self.z)@qobs.T -
                 latent[:,None]*obs[None,:])
            mask=np.asarray(unobserved)[:,None]!=np.asarray(eligible)[None,:]
            # Exclude x itself; this removes the trivial gain of predicting an acquired target.
            gain=cov*cov/np.maximum(obs*(1-obs),1e-12)[None,:]
            brier=np.sum(gain*mask,axis=0)/np.maximum(mask.sum(axis=0),1)
        return dict(entropy=h,bald=np.maximum(0,bald),diagnostic=diagnostic,brier=brier)

def choose(model,policy,pool,alpha,rng,step):
    eligible=[x for x in pool if model.counts[x]<3]
    unseen=[x for x in pool if model.counts[x]==0]
    if policy=='random_distinct':return rng.choice(unseen),None
    if policy=='random_pairs':
        # After 4 distinct shared initial labels, repeat a singly observed state,
        # or obtain a new state. Ending 12 unique, two labels each.
        single=[x for x in pool if model.counts[x]==1]
        return rng.choice(single if single else unseen),None
    if policy=='random_mixed':return rng.choice(eligible),None
    sc=model.scores(eligible,unseen,need_brier=policy in ('brier_voi','hybrid'))
    if policy=='hybrid':value=sc['brier']+alpha*sc['diagnostic']
    elif policy=='brier_voi':value=sc['brier']
    else:value=sc[policy]
    # Stable ties with common pool order; tolerate tiny BLAS rounding.
    i=int(np.argmax(np.round(value,12)))
    return eligible[i],dict(value=float(value[i]),entropy=float(sc['entropy'][i]),
                            bald=float(sc['bald'][i]),diagnostic=float(sc['diagnostic'][i]),
                            brier=float(sc['brier'][i]),eligible=len(eligible),unseen=len(unseen))

def predict_and_verify(model,verify,verify_labels,test):
    latent,obs=model.posterior_predict(test)
    _,vp=model.posterior_predict(verify)
    loss=float(np.mean(-np.log(np.maximum(1e-12,np.where(verify_labels,vp,1-vp)))))
    group=model.group_weights().sum(axis=1)
    unknown=bool(group[2]>=.5 or loss>math.log(2))
    pp=np.round(latent,12)
    admit=np.logical_and(np.maximum(pp,1-pp)>=.9,not unknown)
    return dict(probs=pp.tolist(),verify_probs=np.round(vp,12).tolist(),verify_loss=loss,
                groups=group.tolist(),noise_probs=model.group_weights().sum(axis=0).tolist(),
                unknown=unknown,admission=admit.tolist(),update_evals=model.total_evals)
