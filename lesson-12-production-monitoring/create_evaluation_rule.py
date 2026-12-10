"""Create, inspect, pause and remove evaluation rules for the monitored agent.

An evaluation rule tells Microsoft Foundry to score your agent's real traffic for you:

* ``continuous`` runs when a response completes. You choose a sampling rate and an hourly cap.
* ``scheduled`` runs on a timer and scores the agent's most recent traces from Application Insights.

Both write their runs into an *evaluation* (an ``evals`` object), the same place Lesson 3's batch
evaluations write to. The rule only decides when to run and what to score.

Run from the repository root:

    python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
    python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100
    python lesson-12-production-monitoring/create_evaluation_rule.py scheduled --max-traces 5
    python lesson-12-production-monitoring/create_evaluation_rule.py list
    python lesson-12-production-monitoring/create_evaluation_rule.py results continuous
    python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
    python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
"""

from __future__ import annotations

import argparse
import re
import time
from typing import Any, Sequence

import monitoring_common as common

KINDS = ("continuous", "scheduled")

# Judge-based evaluators call your judge deployment, so each run costs tokens. The safety
# evaluators are served by the Foundry safety service and need no deployment.
QUALITY_EVALUATORS = ("relevance", "task_adherence", "intent_resolution", "coherence", "fluency")
SAFETY_EVALUATORS = ("violence", "hate_unfairness", "self_harm", "sexual", "indirect_attack")
DEFAULT_EVALUATORS = ("relevance", "task_adherence", "violence")

EVALUATOR_PATTERN = re.compile(r"^(builtin\.)?[a-z][a-z0-9_]{1,63}$")

# Item fields each scenario hands to the evaluators.
ITEM_MAPPING = {"query": "{{item.query}}", "response": "{{item.response}}"}
SCENARIOS = {"continuous": "responses", "scheduled": "traces"}

PENDING_STATUSES = ("Creating", "Updating", "Deleting")


def rule_id(agent: str, kind: str) -> str:
    return f"{agent}-{kind}"


def short_name(evaluator: str) -> str:
    """Return ``relevance`` for ``relevance`` or ``builtin.relevance``; reject anything else."""
    if not EVALUATOR_PATTERN.match(evaluator):
        raise ValueError(f"'{evaluator}' is not a valid evaluator name. Run the 'evaluators' command to list them.")
    return evaluator.removeprefix("builtin.")


def parse_evaluators(text: str) -> list[str]:
    names = [short_name(part.strip()) for part in text.split(",") if part.strip()]
    if not names:
        raise ValueError("Pass at least one evaluator.")
    return list(dict.fromkeys(names))


def validate_sampling_rate(value: float) -> float:
    if not 0 < value <= 100:
        raise ValueError("--sampling-rate is a percentage greater than 0 and at most 100.")
    return value


def validate_positive(value: int, label: str, upper: int) -> int:
    if not 1 <= value <= upper:
        raise ValueError(f"{label} must be between 1 and {upper}.")
    return value


def testing_criterion(evaluator: str, kind: str, judge_deployment: str) -> dict[str, Any]:
    """Build one ``azure_ai_evaluator`` testing criterion."""
    short = short_name(evaluator)
    criterion: dict[str, Any] = {
        "type": "azure_ai_evaluator",
        "name": short,
        "evaluator_name": f"builtin.{short}",
        "data_mapping": dict(ITEM_MAPPING),
    }
    if short not in SAFETY_EVALUATORS:
        criterion["initialization_parameters"] = {"deployment_name": judge_deployment}
    return criterion


def evaluation_definition(agent: str, kind: str, evaluators: Sequence[str], judge_deployment: str) -> dict[str, Any]:
    """Build the body for ``openai.evals.create`` that a rule of this kind writes its runs into."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    return {
        "name": f"{agent} {kind} monitoring",
        "data_source_config": {"type": "azure_ai_source", "scenario": SCENARIOS[kind]},
        "testing_criteria": [testing_criterion(name, kind, judge_deployment) for name in evaluators],
    }


def continuous_rule(eval_id: str, agent: str, sampling_rate: float, max_hourly_runs: int) -> Any:
    from azure.ai.projects.models import (
        ContinuousEvaluationRuleAction,
        EvaluationRule,
        EvaluationRuleEventType,
        EvaluationRuleFilter,
    )

    return EvaluationRule(
        display_name=f"{agent} continuous evaluation",
        description="Scores sampled responses as they complete (Lesson 12).",
        action=ContinuousEvaluationRuleAction(
            eval_id=eval_id,
            max_hourly_runs=validate_positive(max_hourly_runs, "--max-hourly-runs", 1000),
            sampling_rate=validate_sampling_rate(sampling_rate),
        ),
        event_type=EvaluationRuleEventType.RESPONSE_COMPLETED,
        filter=EvaluationRuleFilter(agent_name=agent),
        enabled=True,
    )


def scheduled_rule(eval_id: str, agent: str, interval_hours: int, max_traces: int) -> Any:
    from azure.ai.projects.models import (
        EvaluationRule,
        EvaluationRuleEventType,
        HourlyRecurrenceSchedule,
        RecurrenceTrigger,
        TraceEvaluationRuleAction,
        TracesEvalRunDataSource,
    )

    return EvaluationRule(
        display_name=f"{agent} scheduled trace evaluation",
        description="Scores the agent's recent traces on a timer (Lesson 12).",
        action=TraceEvaluationRuleAction(
            eval_id=eval_id,
            source=TracesEvalRunDataSource(
                agent_name=agent, max_traces=validate_positive(max_traces, "--max-traces", 1000)
            ),
        ),
        event_type=EvaluationRuleEventType.TIMER_TRIGGER,
        schedule=RecurrenceTrigger(
            interval=validate_positive(interval_hours, "--interval-hours", 24), schedule=HourlyRecurrenceSchedule()
        ),
        enabled=True,
    )


def wait_until_provisioned(project: Any, rule: Any, *, sleep: Any = time.sleep, attempts: int = 24) -> Any:
    """Scheduled rules are provisioned in the background; wait before you update or delete them."""
    for _ in range(attempts):
        if str(getattr(rule, "provisioning_status", "") or "") not in PENDING_STATUSES:
            return rule
        sleep(5)
        rule = project.evaluation_rules.get(id=rule.id)
    return rule


def check_evaluators_exist(project: Any, evaluators: Sequence[str]) -> None:
    """Fail early, with the valid names, if an evaluator is not in the built-in catalog."""
    available = {item.name for item in project.evaluators.list(type="builtin", limit=100)}
    unknown = [name for name in evaluators if f"builtin.{name}" not in available]
    if unknown:
        valid = ", ".join(sorted(name.removeprefix("builtin.") for name in available))
        raise SystemExit(f"Unknown evaluator(s): {', '.join(unknown)}.\nBuilt-in evaluators: {valid}")


def create_rule(project: Any, kind: str, evaluators: Sequence[str], **options: Any) -> tuple[Any, Any]:
    """Create the evaluation and the rule that feeds it. Returns ``(evaluation, rule)``."""
    agent = common.agent_name()
    check_evaluators_exist(project, evaluators)
    definition = evaluation_definition(agent, kind, evaluators, common.judge_model())
    with project.get_openai_client() as openai:
        evaluation = common.call_with_backoff(lambda: openai.evals.create(**definition))
        try:
            if kind == "continuous":
                body = continuous_rule(evaluation.id, agent, options["sampling_rate"], options["max_hourly_runs"])
            else:
                body = scheduled_rule(evaluation.id, agent, options["interval_hours"], options["max_traces"])
            rule = project.evaluation_rules.create_or_update(id=rule_id(agent, kind), evaluation_rule=body)
            rule = wait_until_provisioned(project, rule)
        except Exception:
            openai.evals.delete(eval_id=evaluation.id)  # do not leave an orphaned evaluation behind
            raise
    return evaluation, rule


def agent_rules(project: Any) -> list[Any]:
    return list(project.evaluation_rules.list(agent_name=common.agent_name()))


def find_rule(project: Any, kind: str) -> Any:
    wanted = rule_id(common.agent_name(), kind)
    for rule in project.evaluation_rules.list():
        if rule.id == wanted:
            return rule
    raise SystemExit(f"No {kind} rule named '{wanted}'. Run the 'list' command.")


def describe_rule(rule: Any) -> str:
    def text(value: Any) -> Any:
        return getattr(value, "value", value)  # enums print as their service value

    action = getattr(rule, "action", None)
    return (
        f"{rule.id}  type={text(getattr(action, 'type', '?'))}  event={text(rule.event_type)}  enabled={rule.enabled}  "
        f"status={text(getattr(rule, 'provisioning_status', None))}  eval={getattr(action, 'eval_id', '?')}"
    )


def set_enabled(project: Any, kind: str, enabled: bool) -> Any:
    rule = find_rule(project, kind)
    rule.enabled = enabled
    updated = project.evaluation_rules.create_or_update(id=rule.id, evaluation_rule=rule)
    return wait_until_provisioned(project, updated)


def delete_rule(project: Any, kind: str) -> None:
    rule = find_rule(project, kind)
    eval_id = rule.action.eval_id
    project.evaluation_rules.delete(id=rule.id)
    with project.get_openai_client() as openai:
        openai.evals.delete(eval_id=eval_id)


def show_results(project: Any, kind: str, limit: int) -> None:
    rule = find_rule(project, kind)
    with project.get_openai_client() as openai:
        runs = openai.evals.runs.list(eval_id=rule.action.eval_id, order="desc", limit=limit).data
        if not runs:
            print("No runs yet. Continuous rules run after a sampled response; scheduled rules run on their timer.")
            return
        for run in runs:
            counts = getattr(run, "result_counts", None)
            print(f"run {run.id}  status={run.status}  counts={counts.to_dict() if hasattr(counts, 'to_dict') else counts}")
            for item in openai.evals.runs.output_items.list(eval_id=rule.action.eval_id, run_id=run.id, limit=limit).data:
                for result in getattr(item, "results", None) or []:
                    row = result if isinstance(result, dict) else result.to_dict()
                    print(f"  {row.get('name')}: score={row.get('score')} passed={row.get('passed')}")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("evaluators", help="list the built-in evaluators")
    for kind in KINDS:
        sub = commands.add_parser(kind, help=f"create the {kind} rule")
        sub.add_argument("--evaluators", default=",".join(DEFAULT_EVALUATORS), help="comma-separated evaluator names")
        if kind == "continuous":
            sub.add_argument("--sampling-rate", type=float, default=100.0, help="percent of responses to score (0-100]")
            sub.add_argument("--max-hourly-runs", type=int, default=20, help="cap on evaluation runs per hour")
        else:
            sub.add_argument("--interval-hours", type=int, default=1, help="hours between runs")
            sub.add_argument("--max-traces", type=int, default=5, help="traces scored per run")
    commands.add_parser("list", help="list this agent's evaluation rules")
    for name in ("pause", "resume", "delete"):
        sub = commands.add_parser(name, help=f"{name} a rule")
        sub.add_argument("kind", choices=KINDS)
    results = commands.add_parser("results", help="show recent runs and scores for a rule")
    results.add_argument("kind", choices=KINDS)
    results.add_argument("--limit", type=int, default=5)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    common.load_environment()
    try:
        evaluators = parse_evaluators(args.evaluators) if hasattr(args, "evaluators") else []
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    with common.project_client() as project:
        if args.command == "evaluators":
            for item in sorted(project.evaluators.list(type="builtin", limit=100), key=lambda e: e.name):
                print(f"{item.name:<44} {','.join(item.as_dict().get('categories') or [])}")
        elif args.command in KINDS:
            options = {k: v for k, v in vars(args).items() if k not in ("command", "evaluators")}
            evaluation, rule = create_rule(project, args.command, evaluators, **options)
            print(f"Created evaluation {evaluation.id}\nCreated rule {describe_rule(rule)}")
        elif args.command == "list":
            for rule in agent_rules(project):
                print(describe_rule(rule))
        elif args.command in ("pause", "resume"):
            print(describe_rule(set_enabled(project, args.kind, args.command == "resume")))
        elif args.command == "delete":
            delete_rule(project, args.kind)
            print(f"Deleted the {args.kind} rule and its evaluation")
        else:
            show_results(project, args.kind, args.limit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
