from __future__ import annotations

from bench.benchmark_interface import IBenchmark
from bench.models import BenchmarkData
from bench.runner import Implementation, Suite

MOD: int = 1_000_000_007


def math_simple_implementation(*, size: int, x: int) -> int:
    """Generate ((x^2 + 1) ^ 2 + 1)^2 ... MOD 1000000007 size times"""
    mod: int = MOD
    result: int = x
    for _ in range(size):
        result = (result * result + 1) % mod
    return result


def strings_csv_split_ints(*, lines: list[str], numeric_fields: int) -> int:
    total: int = 0
    for line in lines:
        parts: list[str] = line.split(",")
        for value in parts[-numeric_fields:]:
            total += int(value)
    return total



class MathCalculationsBenchmark(IBenchmark):
    def run(self, implementation: Implementation) -> int:
        return int(implementation(size=self._size, x=self._x))

    def setup(self) -> None:
        self._size: int = 3_000_000
        self._x: int = 5

    def get_benchmark_data(self) -> BenchmarkData:
        return BenchmarkData(
            name="benchmark.cpu.math",
            description="Tight-loop modular arithmetic recurrence.",
            params=(f"size={self._size}", f"x={self._x}"),
            tags=("cpu",),
            seed=0,
        )


class StringsCsvSplitIntsBenchmark(IBenchmark):
    def run(self, implementation: Implementation) -> int:
        return int(implementation(lines=self._lines, numeric_fields=self._numeric_fields))

    def setup(self) -> None:
        self._rows: int = 5_000
        self._fields: int = 16

        numeric_fields: int = max(1, self._fields // 2)
        non_numeric_fields: int = self._fields - numeric_fields

        words: list[str] = []
        for i in range(non_numeric_fields):
            words.append(f"word{i}")

        template_fields: list[str] = words + (["12345"] * numeric_fields)
        template: str = ",".join(template_fields)
        self._lines: list[str] = [template] * self._rows
        self._numeric_fields: int = numeric_fields

    def get_benchmark_data(self) -> BenchmarkData:
        return BenchmarkData(
            name="benchmark.cpu.strings.csv_split_ints",
            description="Split CSV lines and sum trailing integers.",
            params=(
                f"rows={self._rows}",
                f"fields={self._fields}",
                f"numeric_fields={self._numeric_fields}",
            ),
            tags=("cpu", "strings"),
            seed=0,
        )


def get_suite() -> Suite:
    return [
        (
            MathCalculationsBenchmark(),
            {
                "simple": math_simple_implementation,
            },
        ),
        (
            StringsCsvSplitIntsBenchmark(),
            {
                "simple": strings_csv_split_ints,
            },
        ),
    ]
