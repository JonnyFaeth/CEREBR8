"""RRA v0.2: bounded symbolic invention with an evidence-gated memory.

The target-program generator is deliberately separate (rra_benchmark2).
This module sees only train/validation observations, never test labels.
"""
from dataclasses import dataclass
from itertools import product
from time import perf_counter
from typing import Tuple
from .rra import Observations

X = ("x",)
UNARY = {
    "square": lambda x: x*x, "cube": lambda x: x*x*x,
    "mod5": lambda x: x % 5, "mod7": lambda x: x % 7,
    "div3": lambda x: x // 3, "popcount": lambda x: x.bit_count(),
}
BINARY = {"add": lambda x,y: x+y, "mul": lambda x,y: x*y,
          "sub": lambda x,y: x-y}
MAX_NODES, MAX_TRIALS, MEMORY_LIMIT, WARMUP = 5, 2400, 12, 8
POLICIES = ("scratch", "frozen", "adaptive")


def size(expr):
    return 1 + sum(size(child) for child in expr[1:])


def combine(op, *args):
    if op in ("add", "mul"):
        args = tuple(sorted(args))
    return (op, *args)


def render(expr):
    return expr[0] if expr == X else expr[0]+"("+",".join(render(c) for c in expr[1:])+")"


def scalar(expr, x):
    if expr == X:
        return x
    args = [scalar(c, x) for c in expr[1:]]
    return (UNARY if len(args) == 1 else BINARY)[expr[0]](*args)


def is_new_syntax(expr):
    """Outside v0.1's single/unary-depth-two representation menu."""
    return any(n[0] in BINARY for n in subtrees(expr)) or size(expr) > 3


def subtrees(expr):
    yield expr
    for child in expr[1:]:
        yield from subtrees(child)


def enumerate_expr(max_nodes=MAX_NODES):
    """Generate ASTs on demand, using only primitive grammar and smaller ASTs."""
    layers = {1:[X]}
    yield X
    for k in range(2,max_nodes+1):
        built = []
        emitted = set()
        def candidates():
            for op, child in product(UNARY, layers[k-1]):
                yield combine(op,child)
            for a in range(1,k-1):
                b = k-1-a
                for op,left,right in product(BINARY, layers[a], layers[b]):
                    yield combine(op,left,right)
        for expr in candidates():
            if expr not in emitted:
                emitted.add(expr)
                built.append(expr)
                yield expr
        layers[k] = built


def memory_expr(archive, max_nodes):
    """Construct new one-step programs from remembered roots/subtrees."""
    # Ordered uniqueness, retaining most recent roots first.
    parts = list(dict.fromkeys([X, *(p for root in archive for p in subtrees(root))]))
    new = set()
    for op,a in product(UNARY,parts):
        e=combine(op,a)
        if size(e)<=max_nodes:
            new.add(e)
    for op,a,b in product(BINARY,parts,parts):
        e=combine(op,a,b)
        if size(e)<=max_nodes:
            new.add(e)
    # Smaller program first. No labels/target family are used to order edits.
    yield from sorted(new, key=lambda x:(size(x),x))


class VectorWorkspace:
    """Cache observed-coordinate vectors only; count elementwise op evaluations."""
    def __init__(self, xs):
        self.cache = {X:tuple(xs)}
        self.ops=0

    def vector(self, expr):
        if expr not in self.cache:
            arguments = [self.vector(c) for c in expr[1:]]
            fn=(UNARY if len(arguments)==1 else BINARY)[expr[0]]
            result=tuple(fn(*vals) for vals in zip(*arguments))
            self.ops+=len(result)
            self.cache[expr]=result
        return self.cache[expr]


@dataclass(frozen=True)
class SynthesisFit:
    expr: Tuple
    a: int
    b: int
    den: int

    def matches(self, x, y):
        return self.a*scalar(self.expr,x)+self.b == self.den*y


def fit_vector(expr, vec, ntrain, labels):
    z0,y0=vec[0],labels[0]
    second=next(((z,y) for z,y in zip(vec[1:ntrain],labels[1:ntrain]) if z!=z0),None)
    if second is None:
        return None
    z1,y1=second
    den=z1-z0
    a=y1-y0
    b=y0*den-a*z0
    if not all(a*z+b==den*y for z,y in zip(vec[:ntrain],labels[:ntrain])):
        return None
    if not all(a*z+b==den*y for z,y in zip(vec[ntrain:],labels[ntrain:])):
        return None
    return SynthesisFit(expr,a,b,den)


@dataclass(frozen=True)
class SearchResult:
    fit: object
    attempts: int
    primitive_ops: int
    stage: str
    elapsed_s: float
    archive_size: int


class Synthesizer:
    def __init__(self, policy="adaptive", max_nodes=MAX_NODES, max_trials=MAX_TRIALS):
        if policy not in POLICIES or not 1<=max_nodes<=MAX_NODES or max_trials<1:
            raise ValueError("invalid synthesis settings")
        self.policy=policy
        self.max_nodes=max_nodes
        self.max_trials=max_trials
        self.archive=[]
        self.episodes=0

    def proposals(self):
        if self.policy!="scratch" and self.archive:
            for expr in self.archive:
                if size(expr)<=self.max_nodes:
                    yield "archive",expr
            for expr in memory_expr(self.archive,self.max_nodes):
                yield "compose",expr
        for expr in enumerate_expr(self.max_nodes):
            yield "enumeration",expr

    def solve(self, data: Observations, learn=True):
        begin=perf_counter()
        visible=data.train+data.validation
        if not data.train or not data.validation:
            raise ValueError("training and validation are required")
        labels=tuple(y for _,y in visible)
        ntrain=len(data.train)
        ws=VectorWorkspace([x for x,_ in visible])
        seen=set()
        fit=None
        stage="abstain"
        for source,expr in self.proposals():
            if expr in seen:
                continue
            if len(seen)>=self.max_trials:
                break
            seen.add(expr)
            trial=fit_vector(expr,ws.vector(expr),ntrain,labels)
            if trial is not None:
                fit=trial
                stage=source
                break
        if learn:
            if fit and (self.policy=="adaptive" or
                        (self.policy=="frozen" and self.episodes<WARMUP)):
                if fit.expr in self.archive:
                    self.archive.remove(fit.expr)
                self.archive.insert(0,fit.expr)
                del self.archive[MEMORY_LIMIT:]
            self.episodes+=1
        return SearchResult(fit,len(seen),ws.ops,stage,perf_counter()-begin,len(self.archive))
