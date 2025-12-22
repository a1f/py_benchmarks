# Python Performance Lab

A small, practical sandbox for learning how to make Python fast in production.

## What this repo is
- A **learning lab**: measurable experiments over opinions.
- A **benchmark suite**: focused micro + macro tests that mirror real workloads.
- A **playground for variants**: CPython versions, PyPy, NumPy, Numba, Cython, Rust/C++ extensions (optional).


## What this repo is not
- Not a universal ranking of languages/runtimes.
- Not a single “best” way to optimize Python.
- Not a substitute for profiling your real system.

## Why Python can be “slow”
Python is often “slow” when the workload is dominated by:
- interpreter dispatch overhead (tiny operations repeated a lot)
- dynamic objects/allocations and cache misses
- the GIL limiting **CPU-bound** multi-thread scaling (in standard CPython)

But Python can be **very fast** when work is moved into optimized native libraries, or when the workload is I/O-bound and concurrency/throughput is handled well.

## Benchmark overview

### CPU microbenchmarks (pure Python pain)
- tight numeric loops (math + transforms)
- string parsing/tokenization (split/regex)
- hash-table heavy workloads (dict/set grouping)

### Big-structure iteration + memory pressure
- iterate ~10M items with different layouts:
  - list-of-tuples (object-heavy)
  - array-of-struct
  - struct-of-arrays
- group-by / aggregation patterns


### Serialization + persistence
- `json` vs `orjson` (and optional binary formats)
- encode/decode throughput and memory

### Network + concurrency
- HTTP client throughput to a local server:
  - sequential vs keep-alive pooling vs async concurrency
  - small vs large payload

### Parallelism patterns
- CPU task farm:
  - single-thread
  - threads (expected: limited for CPU-bound Python on standard CPython)
  - processes
- optional: native code that releases the GIL / free-threaded builds

### End-to-end pipeline
A convincing “production-shaped” pipeline:
`load → transform → serialize → send/store → deserialize`

## Running benchmarks

### Local (no extra deps)
- `python3 -m bench cpu`
- List / filter: `python3 -m bench cpu --list`, `python3 -m bench cpu --filter cpu.math`
- Quick run: `python3 -m bench cpu --repeat 2 --min-time 0.005 --warmup 0`

### Local (with a venv)
- `python3 -m venv .venv && source .venv/bin/activate`
- `pip install -r requirements.txt`
- `python -m bench cpu`
- JSON output path: edit `bench/config.py` (`JSON_PATH`)

### Docker
- `docker compose build`
- `docker compose run --rm bench` (writes `results/cpu.timeit.json`)
- Dev mode (use local code without rebuilding): `docker compose run --rm bench-dev`
- Validation: `docker compose run --rm bench cpu --repeat 2 --min-time 0.005 --warmup 0`
- Change Python version: `PYTHON_IMAGE=python:3.11-slim docker compose build --no-cache`
