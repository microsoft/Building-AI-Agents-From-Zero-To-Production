"""Run the Lesson 12 KQL queries against the Application Insights resource connected to your project.

Run from the repository root (Reader on the resource plus Log Analytics Reader are enough):

    python lesson-12-production-monitoring/query_traces.py runs
    python lesson-12-production-monitoring/query_traces.py trace <trace-id>
    python lesson-12-production-monitoring/query_traces.py latency --hours 24
    python lesson-12-production-monitoring/query_traces.py errors
    python lesson-12-production-monitoring/query_traces.py tokens --input-price 1.25 --output-price 10
    python lesson-12-production-monitoring/query_traces.py volume

The resource is found from the project's Application Insights connection. Set
APPINSIGHTS_RESOURCE_ID to override it. Output never includes prompts or answers.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
from typing import Any, Sequence

import kql_queries as kql
import monitoring_common as common

MAX_CELL_WIDTH = 44


def format_cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, dt.datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, float):
        return f"{value:.2f}".rstrip("0").rstrip(".")
    text = str(value).replace("\n", " ")
    return text if len(text) <= MAX_CELL_WIDTH else text[: MAX_CELL_WIDTH - 3] + "..."


def format_table(columns: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    """Render query rows as a fixed-width text table."""
    cells = [[format_cell(value) for value in row] for row in rows]
    widths = [max([len(column)] + [len(row[index]) for row in cells]) for index, column in enumerate(columns)]
    lines = ["  ".join(column.ljust(width) for column, width in zip(columns, widths)), "  ".join("-" * width for width in widths)]
    lines += ["  ".join(value.ljust(width) for value, width in zip(row, widths)).rstrip() for row in cells]
    return "\n".join(lines)


def estimate_cost(columns: Sequence[str], rows: Sequence[Sequence[Any]], input_price: float, output_price: float) -> float:
    """Estimated spend for the ``token_usage`` rows; prices are US dollars per million tokens."""
    index = {name: position for position, name in enumerate(columns)}
    total = 0.0
    for row in rows:
        total += (row[index["input_tokens"]] or 0) / 1_000_000 * input_price
        total += (row[index["output_tokens"]] or 0) / 1_000_000 * output_price
    return round(total, 4)


def run_query(resource_id: str, query: str, hours: int) -> tuple[list[str], list[list[Any]]]:
    from azure.monitor.query import LogsQueryClient, LogsQueryStatus

    with common.credential() as credential, LogsQueryClient(credential) as client:
        result = client.query_resource(resource_id, query, timespan=dt.timedelta(hours=hours))
        if result.status == LogsQueryStatus.SUCCESS:
            tables = result.tables
        else:
            print(f"Warning: partial result ({result.partial_error})")
            tables = result.partial_data
    table = tables[0]
    return list(table.columns), [list(row) for row in table.rows]


def resolve_resource_id() -> str:
    if os.getenv("APPINSIGHTS_RESOURCE_ID", "").strip():
        return os.environ["APPINSIGHTS_RESOURCE_ID"].strip()
    with common.project_client() as project:
        return common.application_insights_resource_id(project)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)

    def add_hours(command: argparse.ArgumentParser, default: int) -> None:
        command.add_argument("--hours", type=int, default=default, help=f"look-back window in hours (default {default})")

    runs = commands.add_parser("runs", help="newest agent runs with their trace IDs")
    add_hours(runs, 24)
    runs.add_argument("--limit", type=int, default=20)
    trace = commands.add_parser("trace", help="all spans of one trace, oldest first")
    trace.add_argument("trace_id", help="32-character trace ID (operation_Id)")
    add_hours(trace, 24)
    for name, text, hours in (
        ("latency", "p50/p95/p99 latency per operation", 24),
        ("errors", "failed spans grouped by cause", 24),
        ("volume", "agent runs per hour", 24 * 7),
    ):
        add_hours(commands.add_parser(name, help=text), hours)
    tokens = commands.add_parser("tokens", help="tokens per day and model, with an optional cost estimate")
    add_hours(tokens, 24 * 7)
    tokens.add_argument("--input-price", type=float, help="US dollars per million input tokens (from the pricing page)")
    tokens.add_argument("--output-price", type=float, help="US dollars per million output tokens")
    return parser.parse_args(argv)


def build_query(args: argparse.Namespace) -> str:
    if args.command == "trace":
        return kql.trace_spans(args.trace_id)
    builder = kql.QUERIES[args.command]
    if args.command == "runs":
        return builder(common.agent_name(), args.hours, args.limit)
    return builder(common.agent_name(), args.hours)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    common.load_environment()
    try:
        query = build_query(args)
    except ValueError as error:
        raise SystemExit(str(error)) from None
    columns, rows = run_query(resolve_resource_id(), query, args.hours)
    print(format_table(columns, rows) if rows else "No rows. Spans take 2-5 minutes to arrive; widen --hours or check the agent name.")
    if args.command == "tokens" and rows and args.input_price is not None and args.output_price is not None:
        print(f"\nEstimated spend for these rows: ${estimate_cost(columns, rows, args.input_price, args.output_price)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
