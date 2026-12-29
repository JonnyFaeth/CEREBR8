# Benchmark rules

- Define the scientific task, input network, stimuli, exact output or tolerance, random seed, solver settings and numerical precision before measuring.
- Require equivalence checks before comparing runtime or memory.
- Separate empirical neural data from synthetic stimuli. This repo currently uses only synthetic examples.
- Record CPU, GPU, RAM, operating system, interpreter/compiler, tool versions, power instrumentation, trial count and warmup settings.
- Use median across repeated trials and confidence intervals; current starter demonstrates **one trial only** for educational purposes.
- `tracemalloc` measures Python allocator peaks, **not** system RSS or GPU memory.
- CodeCarbon can use hardware energy counters when available, but may estimate power in other environments; clearly mark measured vs estimated.
- Never derive joules/task from wall-clock time alone.
