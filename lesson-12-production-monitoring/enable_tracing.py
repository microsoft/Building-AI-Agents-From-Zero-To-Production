"""Turn on client-side tracing end to end for the Lesson 12 agent (preview).

Once Application Insights is connected to your project, the Foundry service already writes
server-side traces for every agent call. Client-side tracing adds the spans from *your* code and
links them to the service spans, so one trace shows the whole request.

Run from the repository root (after ``demo_agent.py create``):

    python lesson-12-production-monitoring/enable_tracing.py
    python lesson-12-production-monitoring/enable_tracing.py --record-content   # development only

Needs the packages in lesson-12-production-monitoring/requirements.txt.
"""

from __future__ import annotations

import argparse
import os
from typing import Any, Sequence

# The Python tracing instrumentation is an experimental preview. Opt in *before* it is imported.
os.environ.setdefault("AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING", "true")

import demo_agent  # noqa: E402
import monitoring_common as common  # noqa: E402

CONTENT_ENV = "OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--record-content",
        action="store_true",
        help="record prompts and answers in the client-side spans. Traces then hold user content; use it only in development.",
    )
    parser.add_argument(
        "--entra-auth",
        action="store_true",
        help="export with your Microsoft Entra identity instead of the key in the connection string",
    )
    return parser.parse_args(argv)


def configure_tracing(connection_string: str, *, record_content: bool, credential: Any = None) -> None:
    """Send this process's spans to Application Insights."""
    from azure.monitor.opentelemetry import configure_azure_monitor

    os.environ[CONTENT_ENV] = "true" if record_content else "false"
    configure_azure_monitor(connection_string=connection_string, credential=credential)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    common.load_environment()

    from opentelemetry import trace

    with common.project_client() as project, common.credential() as exporter_credential:
        configure_tracing(
            common.application_insights_connection_string(project),
            record_content=args.record_content,
            credential=exporter_credential if args.entra_auth else None,
        )
        tracer = trace.get_tracer("lesson-12")
        with tracer.start_as_current_span("onboarding-session", attributes={"lesson12.scenario": "tracing-demo"}) as span:
            trace_id = format(span.get_span_context().trace_id, "032x")
            demo_agent.ask(project, demo_agent.SAMPLE_QUESTIONS)
        trace.get_tracer_provider().force_flush()

    print(f"\nTrace ID: {trace_id}")
    print("Spans take 2-5 minutes to arrive. Then open Build > Agents > Traces in the Foundry portal, or run:")
    print(f"  python lesson-12-production-monitoring/query_traces.py trace {trace_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
