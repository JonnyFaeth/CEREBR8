"""Small, inspectable epistemic primitives. Only public covariates and acquired labels enter learners.

Counters are defined logical work proxies, not measured CPU instructions or energy.
"""
from dataclasses import dataclass, field
from itertools import combinations, product
import random


@dataclass
class Work:
    coord: int = 0
    conjunction: int = 0
    mask_words: int = 0
    distance: int = 0
    def total(self):
        return self.coord + self.conjunction + self.mask_words + self.distance


def words(width):
    return max(1, (width + 63) // 64)


@dataclass
class BinaryBasis:
    """Incremental echelon basis over GF(2), with optional right hand sides."""
    width: int
    work: Work
    rows: dict = field(default_factory=dict)
    inconsistent: bool = False

    def reduce(self, x, y=0):
        w = words(self.width)
        while x:
            self.work.mask_words += w  # highest-bit lookup
            p = x.bit_length() - 1
            self.work.coord += 1  # pivot dictionary lookup
            if p not in self.rows:
                break
            a,b = self.rows[p]
            self.work.mask_words += w  # row XOR
            self.work.coord += 1  # right-hand-side XOR
            x ^= a
            y ^= b
        return x,y

    def insert(self, x, y=0):
        x,y = self.reduce(x,y)
        if x:
            self.rows[x.bit_length()-1] = (x,y)
        elif y:
            self.inconsistent = True

    def solution(self):
        """Particular solution with all free coordinates zero."""
        x = 0
        for p,(a,b) in sorted(self.rows.items()):
            self.work.mask_words += 2*words(self.width) # AND plus parity
            self.work.coord += 1
            if ((a & x).bit_count() & 1) != b:
                x |= 1 << p
        return x

    def contains(self, x):
        return self.reduce(x)[0] == 0


def fit_support(xs, width, work):
    b = BinaryBasis(width,work)
    for x in xs: b.insert(x)
    return b


def feature(x, coords, work):
    bits = [(x >> i) & 1 for i in coords]
    work.coord += len(coords)
    f = 1
    for j,v in enumerate(bits,1): f |= v << j
    for j,(a,b) in enumerate(combinations(bits,2),1+len(bits)):
        work.conjunction += 1
        f |= (a & b) << j
    return f


def dimension(n):
    return 1 + n + n*(n-1)//2


class RepresentationLearner:
    def __init__(self, policy, width, public_x, rng):
        self.work = Work()
        self.policy = policy
        self.support = None
        if policy != 'raw':
            self.support = fit_support(public_x,width,self.work)
        self.coords = list(range(width))
        if policy == 'adaptive': self.coords = sorted(self.support.rows)
        elif policy == 'random_coords':
            self.coords = sorted(rng.sample(self.coords,len(self.support.rows)))
        self.model = BinaryBasis(dimension(len(self.coords)),self.work)
        self.theta = None

    def fit(self, pairs):
        for x,y in pairs:
            self.model.insert(feature(x,self.coords,self.work),y)
        self.theta = self.model.solution()

    def predict(self, x):
        f = feature(x,self.coords,self.work)
        self.work.mask_words += 2*words(self.model.width)
        prediction = (f & self.theta).bit_count() & 1
        supported = self.support is None or self.support.contains(x)
        identified = self.model.contains(f)
        return prediction, supported and identified and not self.model.inconsistent


def embed(z, columns):
    x = 0
    for i,v in enumerate(columns):
        if z >> i & 1: x ^= v
    return x


def representation_world(seed, family):
    rng = random.Random(seed)
    width = 16
    rank = {'rank6':6,'rank8':8,'full':16,'hash':6,'noisy':6}[family]
    columns=[]
    b=BinaryBasis(width,Work())
    while len(columns)<rank:
        x=rng.randrange(1,1<<width)
        if not b.contains(x):
            b.insert(x);columns.append(x)
    zs=rng.sample(range(1<<rank),64)
    xs=[embed(z,columns) for z in zs]
    theta=rng.randrange(1<<dimension(rank))
    ys=[(feature(z,list(range(rank)),Work()) & theta).bit_count()&1 for z in zs]
    if family=='hash': ys=[rng.randrange(2) for _ in zs]
    observed=ys[:]
    flips=[]
    if family=='noisy':
        flips=sorted(rng.sample(range(48),5))
        for i in flips: observed[i]^=1
    stress=[]
    if rank<width:
        while len(stress)<16:
            x=rng.randrange(1<<width)
            if x not in stress and not b.contains(x): stress.append(x)
    return dict(seed=seed,family=family,rank=rank,width=width,columns=columns,theta=theta,
                xs=xs,ys=ys,observed=observed,flips=flips,stress=stress)


def candidate_library(n=7):
    """Finite, explicitly supplied grammar. Deduplicate truth tables on full intervention domain."""
    domain=range(1<<n)
    literals=[(i,s) for i in range(n) for s in (0,1)]
    seen={}
    def add(name,fn):
        mask=sum(int(bool(fn(x)))<<x for x in domain)
        seen.setdefault(mask,name)
    add('false',lambda x:0); add('true',lambda x:1)
    def lt(x,l): return ((x>>l[0])&1)^l[1]
    for l in literals: add(f'lit{l}',lambda x:lt(x,l))
    for arity in (2,3):
        for dims in combinations(range(n),arity):
            for signs in product((0,1),repeat=arity):
                ls=tuple(zip(dims,signs))
                for op in ('and','or','parity')+(('majority','mux') if arity==3 else ()):
                    def evaluate(x):
                        vs=[lt(x,l) for l in ls]
                        if op=='and': return all(vs)
                        if op=='or': return any(vs)
                        if op=='parity': return sum(vs)%2
                        if op=='majority': return sum(vs)>=2
                        return vs[1] if vs[0] else vs[2]
                    add(f'{op}{ls}',evaluate)
    return [(name,mask) for mask,name in seen.items()]


def candidate_columns(library,n=7):
    return tuple(sum(((mask>>x)&1)<<i for i,(_,mask) in enumerate(library)) for x in range(1<<n))


class VersionSpace:
    def __init__(self,columns,nmodels):
        self.columns=columns
        self.all=(1<<nmodels)-1
        self.alive=self.all
        self.width=words(nmodels)
        self.work=Work()
        self.counts=[0,0]

    def observe(self,x,y):
        self.work.mask_words+=2*self.width
        self.alive &= self.columns[x] if y else self.all^self.columns[x]
        self.counts[y]+=1

    def votes(self,x):
        self.work.mask_words+=3*self.width # AND and two counts
        n=self.alive.bit_count()
        a=(self.alive&self.columns[x]).bit_count()
        return n-a,a

    def predict(self,x):
        n0,n1=self.votes(x)
        if n0+n1==0: return int(self.counts[1]>self.counts[0]),False
        return int(n1>n0),min(n0,n1)==0

    def choose(self,policy,eligible,history,rng):
        """Tie-breaking uses random permutation fixed per world/policy; no target labels."""
        if policy=='random':
            return rng.choice(eligible),None
        order=list(eligible);rng.shuffle(order)
        if policy=='spacefill':
            scores=[]
            for x in order:
                self.work.distance+=len(history)
                scores.append(min((x^h).bit_count() for h in history))
            m=max(scores);return order[scores.index(m)],m
        if not self.alive:
            return rng.choice(order),None
        scores=[]
        for x in order: scores.append(min(self.votes(x)))
        if policy=='random_disagree':
            choices=[x for x,s in zip(order,scores) if s>0]
            return rng.choice(choices or order),None
        if policy=='balance':
            m=max(scores);return order[scores.index(m)],m
        raise ValueError(policy)


def query_world(seed,family,library,n=7):
    rng=random.Random(seed); states=list(range(1<<n));rng.shuffle(states)
    if family=='skewed':
        allowed=[i for i,(name,_) in enumerate(library) if name.startswith(('lit','and','or'))]
        idx=rng.choice(allowed)
    else: idx=rng.randrange(len(library))
    truth=library[idx][1]
    if family=='out_of_library':
        known={m for _,m in library}
        while truth in known: truth=rng.getrandbits(1<<n)
        idx=None
    observed=truth
    flips=[]
    if family=='noisy':
        flips=sorted(rng.sample(states[:64],8))
        for x in flips: observed^=1<<x
    return dict(seed=seed,family=family,pool=states[:64],test=states[64:],truth=hex(truth),
                observed=hex(observed),truth_index=idx,flips=flips)
