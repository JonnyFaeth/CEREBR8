"""Educational synthetic LIF network; NOT a digital human brain model."""
import random


def make_network(n=64, out_degree=6, seed=8):
    if n < 2: raise ValueError('n must be >= 2')
    if out_degree < 0: raise ValueError('out_degree must be >=0')
    rng = random.Random(seed)
    graph = [[] for _ in range(n)]
    for j in range(n):
        targets = sorted(rng.sample([i for i in range(n) if i != j], min(out_degree, n-1)))
        graph[j] = [(i, 0.45 if (i+j) % 9 else -0.2) for i in targets]
    return graph


def simulate(graph, steps=200, backend='sparse'):
    """Discrete-time LIF-like toy. Equal random-free input for dense/sparse backends.

    Potential v(t+1) = 0.91*v(t) + prior_synaptic_current + driven_input.
    Spike if >=1; reset to zero. Presynaptic spikes influence *next* step.
    Units are dimensionless; this is not a validated biophysical model.
    """
    if backend not in ('dense','sparse'): raise ValueError('backend')
    if steps < 1: raise ValueError('steps')
    n = len(graph)
    dense = None
    if backend == 'dense':
        dense = [[0.0]*n for _ in range(n)]
        for j, edges in enumerate(graph):
            for i,w in edges: dense[j][i] = w
    v = [0.0]*n
    currents = [0.0]*n
    spike_counts = [0]*n
    history = []
    for t in range(steps):
        firing=[]
        for i in range(n):
            # Repeated external stimulation keeps the toy simulation active.
            drive = 1.1 if t % 19 == 0 and i % 11 == 0 else 0.0
            v[i] = 0.91*v[i] + currents[i] + drive
            if v[i] >= 1.0:
                firing.append(i)
                spike_counts[i] += 1
                v[i] = 0.0
        history.append(firing)
        nxt=[0.0]*n
        if backend == 'sparse':
            for j in firing:
                for i,w in graph[j]: nxt[i] += w
        else:
            for j in firing:
                for i in range(n): nxt[i] += dense[j][i]
        currents=nxt
    return {'n_neurons':n,'n_steps':steps,'total_spikes':sum(spike_counts),
            'spike_counts':spike_counts,'history':history,'final_potentials':v}
