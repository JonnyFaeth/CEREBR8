"""Honest performance comparisons: equivalent computations, not measured joules."""
import gc
import json
import platform
import time
import tracemalloc
from .simulator import make_network, simulate


def _run(graph, steps, backend):
    gc.collect()
    tracemalloc.start()
    start = time.perf_counter()
    result = simulate(graph, steps=steps, backend=backend)
    elapsed = time.perf_counter()-start
    _,peak=tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, {'backend':backend,'seconds':round(elapsed,6),'peak_python_alloc_bytes':peak}

def benchmark(n=100, steps=350, out_degree=6, seed=8):
    graph=make_network(n=n,out_degree=out_degree,seed=seed)
    baseline, dense = _run(graph,steps,'dense')
    candidate, sparse = _run(graph,steps,'sparse')
    equivalent = (baseline['history'] == candidate['history'] and
                  all(abs(a-b)<1e-10 for a,b in zip(baseline['final_potentials'],candidate['final_potentials'])))
    if not equivalent: raise AssertionError('Cannot compare performance: outputs differ')
    return {'experiment':'synthetic LIF graph, identical stimulus',
            'seed':seed,'neurons':n,'steps':steps,'edges':sum(map(len,graph)),
            'equivalent_output':equivalent,'spikes':baseline['total_spikes'],
            'dense':dense,'sparse':sparse,
            'ratio_dense_over_sparse':round(dense['seconds']/max(sparse['seconds'],1e-12),3),
            'python_version':platform.python_version(),
            'limitations':'Runtime and tracemalloc allocation only; neither power nor energy measured. Run repeated trials on identical hardware for meaningful statistics.'}
