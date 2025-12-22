from __future__ import annotations

import abc
from typing import Any, Callable

from bench.models import BenchmarkData


class IBenchmark(abc.ABC):
    @abc.abstractmethod
    def run(self, implementation: Callable[..., Any]) -> Any: ...

    @abc.abstractmethod
    def setup(self) -> None: ...

    @abc.abstractmethod
    def get_benchmark_data(self) -> BenchmarkData: ...

