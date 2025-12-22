# What to benchmark

## CPU microbenchmarks (pure Python pain)

* Tight loop numeric (sum, transforms, small math)
* Parsing/processing strings (split/regex/tokenize)
* Hash/table heavy (dict/set operations, grouping)

Variants: 
  - CPython versions
  - PyPy
  - Numba
  - Cython
  - Rust/C++ implementations


## Big-structure iteration + memory pressure

* Iterate over 10M items: list of tuples vs array-of-struct vs struct-of-arrays
* Build large dict/group-by workload (like log aggregation)

Measure: runtime + peak RSS + allocations (scalene helps).

## Serialization + persistence

* dict/list → JSON (stdlib json vs orjson)
* JSON → objects (and back)
* Save/load big data

## Network + concurrency

* HTTP client throughput to a local test server:
  - sequential vs pooled keep-alive vs async concurrency
  - small payload vs large payload

## Parallelism patterns

* CPU task farm:
  - single-thread
  - thread pool (expected: not great for pure Python CPU)
  - process pool

native code releasing GIL (thread pool becomes real)

## end-to-end

A mini pipeline: load → transform → serialize → send/store (this is the one that convinces people)

# Environment

## Preparation
1. Fix CPU scaling, should be isolate, docker container.
2. Pin versions in a venv; record exact Python version and machine details.
3. Use pyperf (or pytest-benchmark) and run multiple iterations with warmups.

## Build a small benchmark harness

* pyperf for stable microbenchmarks
* pytest-benchmark for easy “benchmark as tests”
* asv (Airspeed Velocity) if you want nice version-to-version comparisons and history/graphs

## Implement the suite with variants

  cpu_loops.py
  iter_structures.py
  serialization.py
  network_client.py
  parallelism.py
  e2e_pipeline.py
variants/
  rust_ext/   (optional)
  cython_mod/ (optional)

## Compare these variants (minimum useful set)

* CPython (your current) vs CPython (newer)
* json vs orjson
* Pure Python loop vs numpy vectorized vs numba (for numeric workload)
* ThreadPool vs ProcessPool (for CPU workload)
* Sync HTTP vs async HTTP (for network workload)

## Report results

* throughput (ops/sec or MB/sec)
* latency p50/p95/p99 (for network/e2e)
* peak RSS
* CPU utilization

