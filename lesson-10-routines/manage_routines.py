"""Create, inspect, pause, test and delete Foundry routines with the Python SDK (preview).

Needs `az login` and FOUNDRY_PROJECT_ENDPOINT. AGENT_NAME (optional) overrides the agent named
in the routine file. Run from this folder:

    python manage_routines.py create routines/one-time-digest.yaml --name l10-once --run-in-minutes 6
    python manage_routines.py list
    python manage_routines.py show l10-once
    python manage_routines.py runs l10-once
    python manage_routines.py disable l10-once
    python manage_routines.py enable l10-once
    python manage_routines.py dispatch l10-once --input "Say hi."
    python manage_routines.py delete l10-once

`create --dry-run` prints the definition and sends nothing, so it needs no sign-in.
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import yaml

MIN_CRON_INTERVAL_MINUTES = 5
TRIGGER_TYPES = {"schedule", "timer", "github_issue", "custom"}
ACTION_TYPES = {"invoke_agent_responses_api", "invoke_agent_invocations_api"}


def _expand_field(field: str, low: int, high: int) -> set[int]:
    """Expand one cron field (`*`, `*/n`, `a-b`, `a-b/n`, `a,b`) into its set of values."""
    values: set[int] = set()
    for part in field.split(","):
        base, _, step_text = part.partition("/")
        step = int(step_text) if step_text else 1
        if step < 1:
            raise ValueError(f"invalid step in cron field {field!r}")
        if base == "*":
            start, end = low, high
        elif "-" in base:
            start, end = (int(x) for x in base.split("-", 1))
        else:
            start = int(base)
            end = high if step_text else start
        if not (low <= start <= end <= high):
            raise ValueError(f"cron field {field!r} is outside {low}-{high}")
        values.update(range(start, end + 1, step))
    return values


def min_cron_interval_minutes(expression: str) -> int:
    """Smallest gap in minutes between two firings in a day (day-of-week is ignored)."""
    fields = expression.split()
    if len(fields) != 5:
        raise ValueError("a routine cron expression has exactly 5 fields")
    minutes = _expand_field(fields[0], 0, 59)
    hours = _expand_field(fields[1], 0, 23)
    fired = sorted(h * 60 + m for h in hours for m in minutes)
    if len(fired) == 1:
        return 24 * 60
    gaps = [b - a for a, b in zip(fired, fired[1:])] + [fired[0] + 24 * 60 - fired[-1]]
    return min(gaps)


def to_snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def to_sdk_shape(definition: dict[str, Any]) -> dict[str, Any]:
    """The azd manifest uses camelCase keys; the REST API and SDK use snake_case.

    Only the keys Foundry defines are converted. `input` and `parameters` are your data.
    """
    data = {to_snake(k): v for k, v in definition.items()}
    data["triggers"] = {
        name: {to_snake(k): v for k, v in trigger.items()} for name, trigger in (data.get("triggers") or {}).items()
    }
    data["action"] = {to_snake(k): v for k, v in (data.get("action") or {}).items()}
    if "authorization" in data:
        data["authorization"] = {to_snake(k): v for k, v in data["authorization"].items()}
    return data


def load_definition(path: Path, agent_name: str | None = None, run_at: datetime | None = None) -> dict[str, Any]:
    """Read a routine YAML/JSON file (azd camelCase or SDK snake_case) as SDK-shaped data.

    `agent_name` replaces the action's agent; `run_at` replaces the timer's `at`.
    """
    data = to_sdk_shape(yaml.safe_load(Path(path).read_text(encoding="utf-8")))
    if agent_name:
        data["action"]["agent_name"] = agent_name
    if run_at is not None:
        for trigger in data["triggers"].values():
            if trigger.get("type") == "timer":
                trigger["at"] = run_at.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return data


def validate_definition(definition: dict[str, Any]) -> list[str]:
    """Return a list of problems; an empty list means the definition looks valid."""
    problems: list[str] = []
    triggers = definition.get("triggers")
    if not isinstance(triggers, dict) or len(triggers) != 1:
        problems.append("a routine has exactly one entry under `triggers`")
        triggers = {}
    for key, trigger in triggers.items():
        kind = trigger.get("type")
        if kind not in TRIGGER_TYPES:
            problems.append(f"trigger {key!r}: unknown type {kind!r}")
        elif kind == "schedule":
            for field in ("cron_expression", "time_zone"):
                if not trigger.get(field):
                    problems.append(f"trigger {key!r}: `{field}` is required")
            try:
                interval = min_cron_interval_minutes(str(trigger.get("cron_expression", "")))
                if interval < MIN_CRON_INTERVAL_MINUTES:
                    problems.append(f"trigger {key!r}: fires every {interval} min; the minimum is 5")
            except ValueError as error:
                problems.append(f"trigger {key!r}: {error}")
        elif kind == "timer":
            try:
                when = datetime.fromisoformat(str(trigger.get("at", "")).replace("Z", "+00:00"))
                if when.tzinfo is None:
                    problems.append(f"trigger {key!r}: `at` needs an explicit UTC offset, for example Z")
            except ValueError:
                problems.append(f"trigger {key!r}: `at` must be an ISO 8601 timestamp, for example 2030-09-01T09:00:00Z")
    action = definition.get("action") or {}
    if action.get("type") not in ACTION_TYPES:
        problems.append(f"action: unknown type {action.get('type')!r}")
    if bool(action.get("agent_name")) == bool(action.get("agent_endpoint_id")):
        problems.append("action: set exactly one of `agent_name` or `agent_endpoint_id`")
    identity = (definition.get("authorization") or {}).get("identity", "agent")
    if identity not in {"agent", "creator"}:
        problems.append(f"authorization.identity must be agent or creator, not {identity!r}")
    return problems


def plain(value: Any) -> Any:
    """Turn SDK models into JSON-friendly data."""
    return json.loads(json.dumps(value, default=lambda o: dict(o) if hasattr(o, "keys") else str(o)))


def _client():
    from azure.ai.projects import AIProjectClient
    from azure.identity import AzureCliCredential

    credential = AzureCliCredential(process_timeout=600)
    return AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential, allow_preview=True
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create", help="create or update a routine from a YAML/JSON file")
    create.add_argument("file", type=Path)
    create.add_argument("--name", required=True, help="routine name (lowercase letters, digits, hyphens)")
    create.add_argument("--agent-name", default=os.environ.get("AGENT_NAME"), help="target agent (default: $AGENT_NAME, else the file's agentName)")
    create.add_argument("--run-in-minutes", type=int, help="replace a timer's `at` with now + N minutes (UTC)")
    create.add_argument("--dry-run", action="store_true", help="print the definition and send nothing")
    sub.add_parser("list", help="list routines")
    for name in ("show", "runs", "enable", "disable", "delete"):
        sub.add_parser(name).add_argument("name")
    dispatch = sub.add_parser("dispatch", help="fire a routine once, now")
    dispatch.add_argument("name")
    dispatch.add_argument("--input", help="one-time input for this run only")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "create":
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", args.name):
            print("Routine names use lowercase letters, digits and hyphens", file=sys.stderr)
            return 2
        run_at = datetime.now(timezone.utc) + timedelta(minutes=args.run_in_minutes) if args.run_in_minutes else None
        definition = load_definition(args.file, args.agent_name, run_at)
        problems = validate_definition(definition)
        if problems:
            print("Not created:\n  " + "\n  ".join(problems), file=sys.stderr)
            return 2
        if args.dry_run:
            print(json.dumps(definition, indent=2, default=str))
            return 0

    with _client() as client:
        routines = client.beta.routines
        if args.command == "create":
            routine = routines.create_or_update(args.name, body=definition)
            print(f"Created {routine.name}: enabled={routine.enabled}")
            print("Delete it when you are done: python manage_routines.py delete " + args.name)
        elif args.command == "list":
            for routine in routines.list():
                print(f"{routine.name}\tenabled={routine.enabled}")
        elif args.command == "show":
            print(json.dumps(plain(routines.get(args.name)), indent=2))
        elif args.command == "runs":
            for run in routines.list_runs(args.name):
                print(f"{run.id}  phase={run.phase}  started={run.started_at}  ended={run.ended_at}")
                if run.phase == "failed":
                    print(f"  error: {run.error_type} - {run.error_message}")
        elif args.command == "enable":
            print(f"{args.name}: enabled={routines.enable(args.name).enabled}")
        elif args.command == "disable":
            print(f"{args.name}: enabled={routines.disable(args.name).enabled}")
        elif args.command == "dispatch":
            payload = {"type": "invoke_agent_responses_api"}
            if args.input:
                payload["input"] = args.input
            result = routines.dispatch(args.name, payload=payload)
            print(f"dispatch_id={result.dispatch_id}")
        elif args.command == "delete":
            routines.delete(args.name)
            print(f"Deleted routine {args.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
