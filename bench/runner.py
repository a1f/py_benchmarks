from __future__ import annotations

import json
import os
import platform
import sys
import timeit
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, TypeAlias

from bench.benchmark_interface import IBenchmark
from bench.models import BenchmarkData, BenchmarkResult, RunnerConfig

Implementation: TypeAlias = Callable[..., Any]
Suite: TypeAlias = list[tuple[IBenchmark, dict[str, Implementation]]]
RunReport: TypeAlias = dict[str, Any]


def _env_info() -> dict[str, Any]:
    return {
        "python": sys.version,
        "python_implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
    }


def _calibrate(timer: timeit.Timer, *, min_time_s: float) -> int:
    if min_time_s <= 0:
        return 1

    loops: int = 1
    total_s: float = timer.timeit(number=loops)

    while total_s < min_time_s:
        loops *= 2
        total_s = timer.timeit(number=loops)
        if loops >= 1_073_741_824:  # 2**30
            break

    return loops


def run_one(
    *,
    case: IBenchmark,
    implementation_name: str,
    implementation: Implementation,
    config: RunnerConfig,
    name_filter: str | None = None,
) -> BenchmarkResult | None:
    case.setup()
    data: BenchmarkData = case.get_benchmark_data()
    if name_filter and name_filter not in data.name:
        return None

    def bench() -> Any:
        return case.run(implementation)

    timer: timeit.Timer = timeit.Timer(bench)
    loops: int = _calibrate(timer, min_time_s=config.min_time_s)

    for _ in range(max(0, config.warmup)):
        timer.timeit(number=loops)

    per_op_s: list[float] = []
    for _ in range(max(1, config.repeat)):
        total_s: float = timer.timeit(number=loops)
        per_op_s.append(total_s / loops)

    return BenchmarkResult(
        data=data,
        implementation=implementation_name,
        loops=loops,
        per_op_s=per_op_s,
    )


def run_suite(
    *,
    suite: Suite,
    config: RunnerConfig,
    name_filter: str | None = None,
) -> RunReport:
    created_at_utc: str = datetime.now(timezone.utc).isoformat()
    results: list[BenchmarkResult] = []

    for suite_item in suite:
        case: IBenchmark = suite_item[0]
        implementations: dict[str, Implementation] = suite_item[1]
        for implementation_name, implementation in implementations.items():
            result: BenchmarkResult | None = run_one(
                case=case,
                implementation_name=implementation_name,
                implementation=implementation,
                config=config,
                name_filter=name_filter,
            )
            if result is not None:
                results.append(result)

    benchmarks: list[dict[str, Any]] = []
    for benchmark_result in results:
        benchmarks.append(benchmark_result.to_dict())

    payload: RunReport = {
        "engine": "timeit",
        "created_at_utc": created_at_utc,
        "env": _env_info(),
        "config": asdict(config),
        "benchmarks": benchmarks,
    }
    return payload


def write_json_report(payload: RunReport, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp: Path = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    tmp.replace(path)
