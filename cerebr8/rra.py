"""RRA-001: deterministic representation search and verification.

Only the evaluator obtains held-out labels. No external data or model service.
The adapter is a bounded policy over a predefined grammar, not a claim of
consciousness or an autonomous system capable of rewriting its own code.
"""
from collections import Counter
from dataclasses import dataclass
from itertools import product
from random import Random
from statistics import mean
from time import perf_counter
import csv
import json
import platform
from pathlib import Path

PRIMITIVES = {
    "identity": lambda x: x,
    "square": lambda x: x*x,
    "cube": lambda x: x*x*x,
    "mod5": lambda x: x % 5,
    "mod7": lambda x: x % 7,
    "div3": lambda x: x // 3,
    "popcount": lambda x: x.bit_count(),
}
# Composition order is execution order (inner then outer).
GRAMMAR = tuple((x,) for x in PRIMITIVES) + tuple(
    product(tuple(k for k in PRIMITIVES if k != "identity"), repeat=2)
)
WORLD_MAPS = (
    ("identity",), ("square",), ("mod5",), ("popcount",),
    ("mod7", "square"), ("square", "popcount"), ("cube", "mod5"),
)
POLICIES = ("fixed", "random", "exhaustive", "frozen", "adaptive")
SEEDS = tuple(range(100, 112))
DECAY = .85
WARMUP = 20


def transform(rep, x):
    for key in rep:
        x = PRIMITIVES[key](x)
    return x


@dataclass(frozen=True)
class Observations:
    train: tuple
    validation: tuple


@dataclass(frozen=True)
class World:
    kind: str
    family: str
    observations: Observations
    test: tuple


@dataclass(frozen=True)
class Fit:
    representation: tuple
    slope_numerator: int
    intercept_numerator: int
    denominator: int

    def matches(self, x, y):
        z = transform(self.representation, x)
        return self.slope_numerator*z+self.intercept_numerator == self.denominator*y


def make_world(rng, rep=None, kind="positive"):
    all_x = rng.sample(range(128), 28) + rng.sample(range(128, 256), 24)
    a = rng.choice((-5, -3, -2, -1, 1, 2, 3, 5))
    b = rng.randint(-20, 20)
    if kind == "random_labels":
        pairs = [(x, rng.randint(-1_000_000, 1_000_000)) for x in all_x]
    elif kind == "out_of_dictionary":
        pairs = [(x, a*(x*x+x)+b) for x in all_x]
    elif kind == "positive" and rep is not None:
        pairs = [(x, a*transform(rep, x)+b) for x in all_x]
    else:
        raise ValueError("Invalid world kind or missing generating representation")
    return World(kind, ">".join(rep or (kind,)),
                 Observations(tuple(pairs[:16]), tuple(pairs[16:28])),
                 tuple(pairs[28:]))


def stream(seed, scenario):
    rng = Random(seed + {"shift": 0, "iid": 10_000, "controls": 20_000}[scenario])
    if scenario == "controls":
        return [make_world(rng, kind=k)
                for k in ("random_labels", "out_of_dictionary") for _ in range(20)]
    dominant = rng.sample(WORLD_MAPS, 6)
    return [make_world(rng, dominant[i//20] if scenario == "shift" and rng.random() < .8
                       else rng.choice(WORLD_MAPS)) for i in range(120)]


def candidate(rep, data):
    """Return (fit or None, primitive-transform evaluation count).
    Only fitting and validation observations are available here.
    """
    tz = [(transform(rep, x), y) for x, y in data.train]
    cost = len(rep)*len(tz)
    z0, y0 = tz[0]
    second = next(((z, y) for z, y in tz[1:] if z != z0), None)
    if second is None:
        return None, cost
    z1, y1 = second
    d = z1-z0
    slope = y1-y0
    intercept = y0*d-slope*z0
    if not all(slope*z+intercept == d*y for z, y in tz):
        return None, cost
    fit = Fit(rep, slope, intercept, d)
    # Evaluate all validation points even on a mismatch to keep accounting exact.
    matches = [fit.matches(x, y) for x, y in data.validation]
    cost += len(rep)*len(matches)
    return (fit if all(matches) else None), cost


class Adapter:
    """Bounded online adaptation; external test scores cannot update state."""
    def __init__(self, policy="adaptive", seed=0):
        if policy not in POLICIES:
            raise ValueError(policy)
        self.policy = policy
        self.rng = Random(seed)
        self.scores = dict.fromkeys(GRAMMAR, 0.0)
        self.episodes = 0

    def order(self):
        reps = list(GRAMMAR)
        if self.policy == "random":
            self.rng.shuffle(reps)
        elif self.policy in ("adaptive", "frozen"):
            reps.sort(key=lambda rep: -self.scores[rep])  # stable ties
        return reps

    def solve(self, data, learn=True):
        begin = perf_counter()
        fit = None
        attempts = evals = 0
        for rep in self.order():
            trial, cost = candidate(rep, data)
            attempts += 1
            evals += cost
            if trial is not None and fit is None:
                fit = trial
                if self.policy != "exhaustive":
                    break
        if learn:
            if self.policy == "adaptive" or (self.policy == "frozen" and self.episodes < WARMUP):
                for rep in GRAMMAR:
                    self.scores[rep] *= DECAY
                if fit:
                    self.scores[fit.representation] += 1
            self.episodes += 1
        return fit, attempts, evals, perf_counter()-begin


def run_seed(seed, scenario):
    worlds = stream(seed, scenario)
    rows = []
    for policy in POLICIES:
        adapter = Adapter(policy, seed+750_000)
        for ix, w in enumerate(worlds):
            fit, attempts, evals, elapsed = adapter.solve(w.observations, learn=scenario != "controls")
            # Independent evaluator: test labels never reach Adapter.solve.
            correct = bool(fit and all(fit.matches(x, y) for x, y in w.test))
            rows.append(dict(seed=seed, scenario=scenario, episode=ix,
                             kind=w.kind, true_family=w.family, policy=policy,
                             selected=">".join(fit.representation) if fit else "",
                             accepted=int(fit is not None), exact=int(correct),
                             attempts=attempts, primitive_evals=evals, elapsed_s=elapsed))
    return rows


def bootstrap(values):
    rng = Random(314159)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(2000))
    return [draws[50], draws[1949]]


def summarize(rows):
    summary = {}
    for scenario in ("shift", "iid", "controls"):
        block = [r for r in rows if r["scenario"] == scenario]
        table = {}
        for policy in POLICIES:
            rs = [r for r in block if r["policy"] == policy]
            if not rs:
                continue
            item = {
                "worlds": len(rs),
                "accuracy": mean(r["exact"] for r in rs),
                "acceptance": mean(r["accepted"] for r in rs),
                "mean_attempts": mean(r["attempts"] for r in rs),
                "mean_primitive_evals": mean(r["primitive_evals"] for r in rs),
                "mean_search_ms": 1000*mean(r["elapsed_s"] for r in rs),
            }
            if scenario == "controls":
                item["accepted_random"] = sum(r["accepted"] for r in rs if r["kind"] == "random_labels")
                item["accepted_ood"] = sum(r["accepted"] for r in rs if r["kind"] == "out_of_dictionary")
            table[policy] = item
        if not table:
            continue
        if scenario != "controls":
            seed_reductions, seed_accuracy = [], []
            for seed in sorted({r["seed"] for r in block}):
                f = [r for r in block if r["seed"] == seed and r["policy"] == "fixed"]
                a = [r for r in block if r["seed"] == seed and r["policy"] == "adaptive"]
                seed_reductions.append(1-mean(r["primitive_evals"] for r in a)/mean(r["primitive_evals"] for r in f))
                seed_accuracy.append(mean(r["exact"] for r in a)-mean(r["exact"] for r in f))
            reduction = 1-table["adaptive"]["mean_primitive_evals"]/table["fixed"]["mean_primitive_evals"]
            delta = table["adaptive"]["accuracy"]-table["fixed"]["accuracy"]
            table["adaptive_vs_fixed"] = {
                "relative_reduction": reduction, "accuracy_delta": delta,
                "seed_mean_relative_reduction": mean(seed_reductions),
                "seed_mean_reduction_bootstrap_95": bootstrap(seed_reductions),
                "seed_accuracy_delta_bootstrap_95": bootstrap(seed_accuracy),
                "meets_joint_threshold": reduction >= .20 and delta >= -.01,
            }
        summary[scenario] = table
    return summary


def experiment(output, seeds=SEEDS):
    if not seeds:
        raise ValueError("At least one seed required")
    rows = [r for scenario in ("shift", "iid", "controls")
            for seed in seeds for r in run_seed(seed, scenario)]
    result = dict(protocol="RRA-001 v0.1", seeds=list(seeds), grammar_size=len(GRAMMAR),
                  machine=dict(python=platform.python_version(), platform=platform.platform(),
                               processor=platform.processor()),
                  summary=summarize(rows), status="synthetic; not independently replicated")
    out = Path(output)
    out.mkdir(parents=True, exist_ok=True)
    (out/"summary.json").write_text(json.dumps(result, indent=2)+"\n")
    with (out/"worlds.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return result
