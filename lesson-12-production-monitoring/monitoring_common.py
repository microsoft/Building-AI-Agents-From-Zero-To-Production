"""Shared helpers for the Lesson 12 samples.

Every sample reads its settings from environment variables (see ``.env.example``) and signs in
with your developer identity (``az login``). Nothing in this folder contains an endpoint, key or
resource ID, and nothing here prints one.
"""

from __future__ import annotations

import contextlib
import os
import re
import time
from pathlib import Path
from typing import Any, Callable, Iterator, TypeVar

T = TypeVar("T")

DEFAULT_AGENT_NAME = "onboarding-monitor-demo"
DEFAULT_MODEL = "gpt-5.1"

# Letters, digits, hyphens and underscores. The same pattern keeps a name safe to embed in KQL.
AGENT_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,62}$")


def load_environment() -> None:
    """Load ``.env`` from this folder, then from the repository root, if python-dotenv is installed."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    here = Path(__file__).resolve().parent
    for candidate in (here / ".env", here.parent / ".env"):
        load_dotenv(candidate, override=False)


def require_setting(names: tuple[str, ...], purpose: str) -> str:
    """Return the first non-empty environment variable in ``names`` or stop with a clear message."""
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    raise SystemExit(f"Set {' or '.join(names)} ({purpose}). See .env.example.")


def project_endpoint() -> str:
    return require_setting(("FOUNDRY_PROJECT_ENDPOINT", "AZURE_AI_PROJECT_ENDPOINT"), "your Foundry project endpoint")


def agent_name() -> str:
    name = os.getenv("MONITORED_AGENT_NAME", "").strip() or DEFAULT_AGENT_NAME
    if not AGENT_NAME_PATTERN.match(name):
        raise SystemExit("MONITORED_AGENT_NAME may contain only letters, digits, hyphens and underscores (63 characters max).")
    return name


def agent_model() -> str:
    """Deployment the monitored agent answers with."""
    return os.getenv("FOUNDRY_MODEL", "").strip() or DEFAULT_MODEL


def judge_model() -> str:
    """Deployment that evaluators and insights use as the judge."""
    return os.getenv("AZURE_AI_MODEL_DEPLOYMENT_NAME", "").strip() or agent_model()


def credential() -> Any:
    """Return your developer credential (``az login``).

    The Azure CLI can take longer than the default 10 seconds to hand out a token on a busy or
    locked-down machine, which surfaces as ``Failed to invoke the Azure CLI``. Allow it 60 seconds
    (override with ``AZURE_CLI_TOKEN_TIMEOUT`` in seconds).
    """
    from azure.identity import DefaultAzureCredential

    return DefaultAzureCredential(process_timeout=int(os.getenv("AZURE_CLI_TOKEN_TIMEOUT", "60")))


@contextlib.contextmanager
def project_client() -> Iterator[Any]:
    """Yield an ``AIProjectClient`` and close it and its credential afterwards."""
    from azure.ai.projects import AIProjectClient

    with credential() as cred:
        with AIProjectClient(endpoint=project_endpoint(), credential=cred, allow_preview=True) as project:
            yield project


def call_with_backoff(
    operation: Callable[[], T],
    *,
    attempts: int = 4,
    wait_seconds: float = 30,
    sleep: Callable[[float], None] = time.sleep,
) -> T:
    """Run ``operation`` and retry only when the service answers HTTP 429 (too many requests)."""
    for attempt in range(1, attempts + 1):
        try:
            return operation()
        except Exception as exc:  # noqa: BLE001 - the OpenAI and Azure clients raise different types
            if getattr(exc, "status_code", None) != 429 or attempt == attempts:
                raise
            print(f"Rate limited (attempt {attempt} of {attempts}); waiting {wait_seconds * attempt:.0f}s")
            sleep(wait_seconds * attempt)
    raise AssertionError("unreachable")


def application_insights_connection(project: Any) -> Any:
    """Return the project's Application Insights connection (a project can have only one)."""
    for connection in project.connections.list(connection_type="AppInsights"):
        return connection
    raise SystemExit("This project has no Application Insights connection. Connect one first (Step 1).")


def application_insights_connection_string(project: Any) -> str:
    """Find the connection string for client-side tracing.

    ``APPLICATIONINSIGHTS_CONNECTION_STRING`` wins. A connection created with an API key is read
    through ``project.telemetry``. A connection created with ``ProjectManagedIdentity`` (the
    Entra-based default) makes that helper raise ``ValueError``, so read the connection's metadata.
    """
    configured = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING", "").strip()
    if configured:
        return configured
    try:
        return project.telemetry.get_application_insights_connection_string()
    except ValueError:
        metadata = getattr(application_insights_connection(project), "metadata", None) or {}
        value = metadata.get("ApplicationInsightsConnectionString")
        if not value:
            raise SystemExit("The connection has no connection string. Set APPLICATIONINSIGHTS_CONNECTION_STRING.") from None
        return value


def application_insights_resource_id(project: Any) -> str:
    """Return the ARM resource ID of the connected Application Insights resource.

    ``APPINSIGHTS_RESOURCE_ID`` wins; otherwise it is the target of the project connection.
    """
    configured = os.getenv("APPINSIGHTS_RESOURCE_ID", "").strip()
    if configured:
        return configured
    target = getattr(application_insights_connection(project), "target", "") or ""
    if not target:
        raise SystemExit("Set APPINSIGHTS_RESOURCE_ID to the resource ID of your Application Insights resource.")
    return target
