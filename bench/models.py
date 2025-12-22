from __future__ import annotations

import statistics
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(eq=True, frozen=True, slots=True)
class BenchmarkData:
    name: str
    description: str
    params: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()
    seed: int = 0


@dataclass(frozen=True, slots=True)
class RunnerConfig:
    repeat: int = 9
    min_time_s: float = 0.2
    warmup: int = 1


@dataclass(frozen=True, slots=True)
class BenchmarkResult:
    data: BenchmarkData
    implementation: str
    loops: int
    per_op_s: list[float]

    def stats(self) -> dict[str, float]:
        best: float = min(self.per_op_s) if self.per_op_s else float("nan")
        mean: float = statistics.mean(self.per_op_s) if self.per_op_s else float("nan")
        stdev: float = statistics.stdev(self.per_op_s) if len(self.per_op_s) > 1 else 0.0
        median: float = statistics.median(self.per_op_s) if self.per_op_s else float("nan")
        return {
            "best_per_op_s": best,
            "mean_per_op_s": mean,
            "stdev_per_op_s": stdev,
            "median_per_op_s": median,
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.data.name,
            "implementation": self.implementation,
            "case": asdict(self.data),
            "loops": self.loops,
            "per_op_s": self.per_op_s,
            "stats": self.stats(),
        }

