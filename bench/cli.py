from __future__ import annotations

from pathlib import Path
from typing import Any

import click
from prettytable import PrettyTable

from bench.benchmark_interface import IBenchmark
from bench.config import JSON_PATH
from bench.models import RunnerConfig
from bench.runner import Implementation, RunReport, Suite, run_suite, write_json_report
from bench.suites.cpu import get_suite as get_cpu_suite


def _print_table(payload: RunReport) -> None:
    benchmarks: list[dict[str, Any]] = payload.get("benchmarks", [])
    headers: list[str] = ["benchmark", "impl", "best_s", "mean_s", "stdev_s", "loops", "samples"]

    table: PrettyTable = PrettyTable()
    table.field_names = headers
    table.align["benchmark"] = "l"
    table.align["impl"] = "l"
    table.align["best_s"] = "r"
    table.align["mean_s"] = "r"
    table.align["stdev_s"] = "r"
    table.align["loops"] = "r"
    table.align["samples"] = "r"

    for item_dict in benchmarks:
        stats: dict[str, Any] = item_dict.get("stats") or {}
        best_s: float = float(stats.get("best_per_op_s", float("nan")))
        mean_s: float = float(stats.get("mean_per_op_s", float("nan")))
        stdev_s: float = float(stats.get("stdev_per_op_s", float("nan")))

        loops_raw: Any = item_dict.get("loops", 0)
        loops: int = int(loops_raw) if isinstance(loops_raw, int) else 0
        per_op_s: Any = item_dict.get("per_op_s", [])
        samples: int = len(per_op_s) if isinstance(per_op_s, list) else 0

        table.add_row(
            [
                str(item_dict.get("name", "n/a")),
                str(item_dict.get("implementation", "n/a")),
                f"{best_s:.9f}",
                f"{mean_s:.9f}",
                f"{stdev_s:.9f}",
                str(loops),
                str(samples),
            ]
        )

    click.echo(table.get_string())


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
def cli() -> None:
    """Run Python benchmarks."""


@cli.command()
@click.option("--filter", "name_filter", default=None, help="Run only benchmarks whose name contains this substring.")
@click.option("--list", "list_only", is_flag=True, help="List benchmarks in the suite and exit.")
@click.option("--engine", type=click.Choice(["timeit"]), default="timeit", show_default=True, help="Benchmark engine.")
@click.option("--repeat", type=int, default=9, show_default=True, help="Number of measurement repeats.")
@click.option("--min-time", "min_time_s", type=float, default=0.2, show_default=True, help="Target minimum seconds per repeat.")
@click.option("--warmup", type=int, default=1, show_default=True, help="Warmup repeats before measuring.")
def cpu(
    *,
    name_filter: str | None,
    list_only: bool,
    engine: str,
    repeat: int,
    min_time_s: float,
    warmup: int,
) -> None:
    suite: Suite = get_cpu_suite()

    if list_only:
        suite_item: tuple[IBenchmark, dict[str, Implementation]]
        case: IBenchmark
        for suite_item in suite:
            case = suite_item[0]
            case.setup()
            name: str = case.get_benchmark_data().name
            if name_filter and name_filter not in name:
                continue
            click.echo(name)
        return

    if engine != "timeit":
        raise SystemExit(2)

    config: RunnerConfig = RunnerConfig(
        repeat=max(1, repeat),
        min_time_s=max(0.0, min_time_s),
        warmup=max(0, warmup),
    )

    payload: RunReport = run_suite(suite=suite, config=config, name_filter=name_filter)
    benchmarks: list[dict[str, Any]] = payload.get("benchmarks", [])
    if not benchmarks:
        raise SystemExit(2)

    _print_table(payload)
    write_json_report(payload, Path(JSON_PATH))
