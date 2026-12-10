"""Kusto (KQL) templates for the Application Insights tables that hold Foundry agent traces.

These are plain string builders. They run unchanged in the Application Insights **Logs** blade,
in the Foundry portal, or through ``query_traces.py``. Agent names and trace IDs are validated
before they are placed in a query, so a value copied from a chat or a ticket cannot change it.

Each span the Foundry service writes for an agent call lands in the ``dependencies`` table:

    invoke_agent <agent>:<version>   the whole agent run (gen_ai.operation.name = invoke_agent)
    chat <model>                     one model call (gen_ai.operation.name = chat), with token counts
    execute_tool <tool>              one tool call, when the agent has tools

Spans from your own code (client-side tracing) share the same ``operation_Id`` (the trace ID). The
client-side ``invoke_agent`` span has no ``gen_ai.agent.version``; the service span does.
"""

from __future__ import annotations

import re

AGENT_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,62}$")
TRACE_ID_PATTERN = re.compile(r"^[0-9a-f]{32}$")
MAX_HOURS = 2160  # 90 days, the default retention of an Application Insights resource

AGENT_RUN_FILTER = (
    'tostring(customDimensions["gen_ai.operation.name"]) == "invoke_agent"\n'
    '| where tostring(customDimensions["gen_ai.agent.name"]) == "{agent}"\n'
    # The service span carries the agent version; the span from your own client-side tracing does not.
    # Keeping only the service span counts each run once.
    '| where isnotempty(tostring(customDimensions["gen_ai.agent.version"]))'
)


def validate_agent_name(agent_name: str) -> str:
    if not isinstance(agent_name, str) or not AGENT_NAME_PATTERN.match(agent_name):
        raise ValueError("agent name must contain only letters, digits, hyphens and underscores (63 characters max)")
    return agent_name


def validate_trace_id(trace_id: str) -> str:
    if not isinstance(trace_id, str) or not TRACE_ID_PATTERN.match(trace_id):
        raise ValueError("trace ID must be 32 lowercase hexadecimal characters (the operation_Id of a span)")
    return trace_id


def validate_hours(hours: int) -> int:
    if isinstance(hours, bool) or not isinstance(hours, int) or not 1 <= hours <= MAX_HOURS:
        raise ValueError(f"hours must be a whole number from 1 to {MAX_HOURS}")
    return hours


def _positive(value: int, name: str, maximum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= maximum:
        raise ValueError(f"{name} must be a whole number from 1 to {maximum}")
    return value


def recent_runs(agent_name: str, hours: int = 24, limit: int = 20) -> str:
    """The newest agent runs: one row per ``invoke_agent`` span, with its trace ID."""
    return f"""dependencies
| where timestamp > ago({validate_hours(hours)}h)
| where {AGENT_RUN_FILTER.format(agent=validate_agent_name(agent_name))}
| project timestamp,
          trace_id = operation_Id,
          agent_version = tostring(customDimensions["gen_ai.agent.version"]),
          duration_ms = round(duration, 0),
          success,
          response_id = tostring(customDimensions["gen_ai.response.id"])
| order by timestamp desc
| take {_positive(limit, "limit", 1000)}"""


def trace_spans(trace_id: str) -> str:
    """Every span, request, exception and log line of one trace, oldest first (the waterfall)."""
    return f"""union dependencies, requests, exceptions, traces, customEvents
| where operation_Id == "{validate_trace_id(trace_id)}"
| project timestamp, itemType, name, duration_ms = round(duration, 0), success, resultCode,
          span_id = id, parent_id = operation_ParentId, role = cloud_RoleName
| order by timestamp asc"""


def latency_percentiles(agent_name: str, hours: int = 24, bin_hours: int = 1) -> str:
    """p50/p95/p99 for the whole run (invoke_agent) and for the model call (chat), per version."""
    return f"""dependencies
| where timestamp > ago({validate_hours(hours)}h)
| where tostring(customDimensions["gen_ai.agent.name"]) == "{validate_agent_name(agent_name)}"
| extend operation = tostring(customDimensions["gen_ai.operation.name"])
| where operation in ("invoke_agent", "chat", "execute_tool")
| summarize calls = count(),
            failures = countif(success == false),
            p50_ms = round(percentile(duration, 50), 0),
            p95_ms = round(percentile(duration, 95), 0),
            p99_ms = round(percentile(duration, 99), 0)
    by operation, agent_version = tostring(customDimensions["gen_ai.agent.version"]), bin(timestamp, {_positive(bin_hours, "bin_hours", 168)}h)
| order by timestamp desc, operation asc"""


def error_summary(agent_name: str, hours: int = 24) -> str:
    """Failed spans grouped by operation, result code and error type, with one trace to open."""
    return f"""dependencies
| where timestamp > ago({validate_hours(hours)}h)
| where tostring(customDimensions["gen_ai.agent.name"]) == "{validate_agent_name(agent_name)}"
| where success == false or toint(resultCode) >= 400
| summarize failures = count(),
            last_seen = max(timestamp),
            example_trace = any(operation_Id)
    by operation = tostring(customDimensions["gen_ai.operation.name"]),
       result_code = resultCode,
       error_type = tostring(customDimensions["error.type"])
| order by failures desc"""


def token_usage(agent_name: str, hours: int = 24 * 7) -> str:
    """Model calls and tokens per day and model. Multiply by your price list to estimate cost."""
    return f"""dependencies
| where timestamp > ago({validate_hours(hours)}h)
| where tostring(customDimensions["gen_ai.operation.name"]) == "chat"
| where tostring(customDimensions["gen_ai.agent.name"]) == "{validate_agent_name(agent_name)}"
| summarize model_calls = count(),
            input_tokens = sum(toint(customDimensions["gen_ai.usage.input_tokens"])),
            output_tokens = sum(toint(customDimensions["gen_ai.usage.output_tokens"]))
    by model = tostring(customDimensions["gen_ai.request.model"]), day = bin(timestamp, 1d)
| order by day desc"""


def run_volume(agent_name: str, hours: int = 24 * 7) -> str:
    """Agent runs per hour. A sudden jump or drop is often the first sign of trouble."""
    return f"""dependencies
| where timestamp > ago({validate_hours(hours)}h)
| where {AGENT_RUN_FILTER.format(agent=validate_agent_name(agent_name))}
| summarize runs = count(), failed = countif(success == false) by bin(timestamp, 1h)
| order by timestamp desc"""


QUERIES = {
    "runs": recent_runs,
    "latency": latency_percentiles,
    "errors": error_summary,
    "tokens": token_usage,
    "volume": run_volume,
}
