"""Offline tests for lesson 12 (monitor agents in production).

No Azure credentials, Application Insights resource or model are needed.
"""

import importlib
import re
import shlex
import sys
import unittest
from pathlib import Path

LESSON = Path(__file__).resolve().parents[1] / "lesson-12-production-monitoring"
sys.path.insert(0, str(LESSON))

common = importlib.import_module("monitoring_common")
kql = importlib.import_module("kql_queries")
query_traces = importlib.import_module("query_traces")
rules = importlib.import_module("create_evaluation_rule")
demo_agent = importlib.import_module("demo_agent")
enable_tracing = importlib.import_module("enable_tracing")

README = (LESSON / "README.md").read_text(encoding="utf-8")
TRACE_ID = "0123456789abcdef0123456789abcdef"

PARSERS = {
    "demo_agent.py": demo_agent.parse_args,
    "enable_tracing.py": enable_tracing.parse_args,
    "query_traces.py": query_traces.parse_args,
    "create_evaluation_rule.py": rules.parse_args,
}


def code_blocks(language_prefixes=("powershell", "bash")):
    return [
        (match.group(1), match.group(2))
        for match in re.finditer(r"```(\w+)\n(.*?)```", README, re.S)
        if match.group(1) in language_prefixes
    ]


def documented_commands(prefix):
    """Logical command lines (backslash and backtick continuations joined) that start with ``prefix``."""
    commands = []
    for _, body in code_blocks():
        joined = re.sub(r"\s*[\\`]\n\s*", " ", body)
        commands += [line.strip() for line in joined.splitlines() if line.strip().startswith(prefix)]
    return commands


class ReadmeCommandTests(unittest.TestCase):
    def test_every_documented_script_command_parses_with_the_real_parser(self):
        commands = documented_commands("python lesson-12-production-monitoring/")
        self.assertGreaterEqual(len(commands), 8)
        seen = set()
        for command in commands:
            tokens = shlex.split(command.replace("<trace-id>", TRACE_ID))
            script = Path(tokens[1]).name
            self.assertTrue((LESSON / script).is_file(), f"{script} is documented but missing")
            seen.add(script)
            with self.subTest(command=command):
                PARSERS[script](tokens[2:])
        self.assertEqual(seen, set(PARSERS))

    def test_readme_covers_each_evaluation_rule_command(self):
        text = " ".join(documented_commands("python lesson-12-production-monitoring/create_evaluation_rule.py"))
        for command in ("evaluators", "continuous", "list", "results continuous", "pause continuous", "delete continuous"):
            self.assertIn(command, text)

    def test_azd_monitor_flags_are_the_ones_azd_ai_agent_1_3_1_documents(self):
        known = {"--follow", "-f", "--session-id", "-s", "--tail", "-l", "--type", "-t", "--utc", "--raw", "--no-prompt"}
        commands = documented_commands("azd ai agent monitor")
        self.assertTrue(commands)
        for command in commands:
            flags = set(re.findall(r"\s(--?[a-z][a-z-]*)", command))
            self.assertLessEqual(flags, known, command)

    def test_readme_sections_and_honest_status(self):
        for heading in ("## What you'll learn", "## Prerequisites", "## Clean up", "## Troubleshooting", "## Sources", "## Next steps"):
            self.assertIn(heading, README)
        self.assertRegex(README, r"(?m)^## What is validated$")
        self.assertIn("(preview)", README)
        self.assertIn("10 December 2026", README)
        self.assertIn("../lesson-3-agent-evals/README.md", README)
        for path in re.findall(r"\]\((\.\./lesson-[^)#]+)\)", README):
            self.assertRegex(path, r"^\.\./lesson-\d+-[a-z-]+(/README\.md)?$")

    def test_readme_shows_powershell_and_bash_and_no_banned_terms(self):
        languages = {language for language, _ in code_blocks(("powershell", "bash"))}
        self.assertEqual(languages, {"powershell", "bash"})
        self.assertNotIn("Azure AI Foundry", README)
        self.assertNotRegex(README, r"gpt-(4|3\.5)")


class KqlTests(unittest.TestCase):
    def test_every_query_filters_by_agent_and_time_and_uses_gen_ai_fields(self):
        for name, builder in kql.QUERIES.items():
            query = builder("my-agent", 6)
            with self.subTest(query=name):
                self.assertIn("ago(6h)", query)
                self.assertIn('gen_ai.agent.name"]) == "my-agent"', query)
                self.assertTrue(query.startswith("dependencies"))

    def test_token_and_latency_queries_read_the_documented_attributes(self):
        tokens = kql.token_usage("a")
        for field in ("gen_ai.usage.input_tokens", "gen_ai.usage.output_tokens", "gen_ai.request.model"):
            self.assertIn(field, tokens)
        latency = kql.latency_percentiles("a")
        for percentile in ("percentile(duration, 50)", "percentile(duration, 95)", "percentile(duration, 99)"):
            self.assertIn(percentile, latency)
        self.assertIn("execute_tool", latency)
        self.assertIn("success == false", kql.error_summary("a"))
        self.assertIn("error.type", kql.error_summary("a"))

    def test_trace_query_uses_operation_id_and_rejects_injection(self):
        self.assertIn(f'operation_Id == "{TRACE_ID}"', kql.trace_spans(TRACE_ID))
        for bad in (TRACE_ID.upper(), TRACE_ID[:-1], TRACE_ID + '" | take 1', "", None):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                kql.trace_spans(bad)

    def test_inputs_cannot_change_the_query(self):
        for bad in ('a"; drop', "a b", "", "-lead", "x" * 64, None):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                kql.recent_runs(bad)
        for bad_hours in (0, -1, kql.MAX_HOURS + 1, True, "24", 2.5):
            with self.subTest(hours=bad_hours), self.assertRaises(ValueError):
                kql.run_volume("a", bad_hours)
        with self.assertRaises(ValueError):
            kql.recent_runs("a", 1, limit=0)

    def test_agent_name_rule_is_shared_between_helpers_and_queries(self):
        self.assertEqual(common.AGENT_NAME_PATTERN.pattern, kql.AGENT_NAME_PATTERN.pattern)


class QueryHelperTests(unittest.TestCase):
    COLUMNS = ["model", "input_tokens", "output_tokens"]
    ROWS = [["gpt-5.1", 1_000_000, 500_000], ["gpt-5.1", 250_000, None]]

    def test_cost_estimate_uses_per_million_prices(self):
        self.assertEqual(query_traces.estimate_cost(self.COLUMNS, self.ROWS, 1.25, 10), 1.25 + 5 + 0.3125)

    def test_table_is_aligned_and_truncates_long_cells(self):
        table = query_traces.format_table(["a", "b"], [["x" * 100, 1.5], [None, 2.0]])
        lines = table.splitlines()
        self.assertEqual(len(lines), 4)
        self.assertIn("...", lines[2])
        self.assertIn("1.5", lines[2])
        self.assertTrue(lines[3].rstrip().endswith("2"))

    def test_build_query_dispatches_each_subcommand(self):
        for argv in (["runs"], ["latency"], ["errors"], ["tokens"], ["volume"], ["trace", TRACE_ID]):
            args = query_traces.parse_args(argv)
            with self.subTest(argv=argv):
                self.assertTrue(query_traces.build_query(args).startswith(("dependencies", "union")))

    def test_backoff_retries_only_on_429(self):
        class Throttled(Exception):
            status_code = 429

        calls, waits = [], []

        def flaky():
            calls.append(1)
            if len(calls) < 3:
                raise Throttled()
            return "ok"

        self.assertEqual(common.call_with_backoff(flaky, sleep=waits.append), "ok")
        self.assertEqual(waits, [30, 60])
        with self.assertRaises(KeyError):
            common.call_with_backoff(lambda: (_ for _ in ()).throw(KeyError("x")), sleep=waits.append)


class EvaluationRuleTests(unittest.TestCase):
    def test_continuous_evaluation_schema(self):
        definition = rules.evaluation_definition("agent", "continuous", ["relevance", "violence"], "judge")
        self.assertEqual(definition["data_source_config"], {"type": "azure_ai_source", "scenario": "responses"})
        by_name = {c["name"]: c for c in definition["testing_criteria"]}
        self.assertEqual(by_name["relevance"]["evaluator_name"], "builtin.relevance")
        self.assertEqual(by_name["relevance"]["initialization_parameters"], {"deployment_name": "judge"})
        self.assertEqual(by_name["relevance"]["data_mapping"], {"query": "{{item.query}}", "response": "{{item.response}}"})
        for criterion in definition["testing_criteria"]:
            self.assertEqual(criterion["type"], "azure_ai_evaluator")
        # Safety evaluators are served by the safety service: no judge deployment.
        self.assertNotIn("initialization_parameters", by_name["violence"])

    def test_scheduled_evaluation_reads_traces(self):
        definition = rules.evaluation_definition("agent", "scheduled", ["coherence"], "judge")
        self.assertEqual(definition["data_source_config"]["scenario"], "traces")
        with self.assertRaises(ValueError):
            rules.evaluation_definition("agent", "weekly", ["coherence"], "judge")

    def test_continuous_rule_payload(self):
        body = rules.continuous_rule("eval_123", "my-agent", 25.0, 10).as_dict()
        self.assertEqual(body["eventType"], "responseCompleted")
        self.assertEqual(body["filter"], {"agentName": "my-agent"})
        self.assertTrue(body["enabled"])
        self.assertEqual(body["action"]["type"], "continuousEvaluation")
        self.assertEqual(body["action"]["evalId"], "eval_123")
        self.assertEqual(body["action"]["samplingRate"], 25.0)
        self.assertEqual(body["action"]["maxHourlyRuns"], 10)

    def test_scheduled_rule_payload(self):
        body = rules.scheduled_rule("eval_123", "my-agent", 2, 5).as_dict()
        self.assertEqual(body["eventType"], "timerTrigger")
        self.assertEqual(body["action"]["evalId"], "eval_123")
        self.assertEqual(body["action"]["source"]["agent_name"], "my-agent")
        self.assertEqual(body["action"]["source"]["max_traces"], 5)
        self.assertEqual(body["schedule"]["interval"], 2)

    def test_options_are_validated_before_any_call(self):
        for bad in (0, -5, 100.5):
            with self.subTest(rate=bad), self.assertRaises(ValueError):
                rules.validate_sampling_rate(bad)
        with self.assertRaises(ValueError):
            rules.validate_positive(0, "--max-traces", 10)
        with self.assertRaises(ValueError):
            rules.parse_evaluators("relevance; drop")
        self.assertEqual(rules.parse_evaluators("builtin.relevance, relevance,violence"), ["relevance", "violence"])

    def test_rule_ids_are_per_agent_and_kind(self):
        self.assertEqual(rules.rule_id("agent-1", "continuous"), "agent-1-continuous")

    def test_wait_until_provisioned_polls_until_settled(self):
        class Rule:
            id = "r"

            def __init__(self, status):
                self.provisioning_status = status

        class Project:
            statuses = ["Creating", "Succeeded"]

            class evaluation_rules:  # noqa: N801
                @staticmethod
                def get(id):
                    return Rule(Project.statuses.pop(0))

        waits = []
        done = rules.wait_until_provisioned(Project, Rule("Creating"), sleep=waits.append)
        self.assertEqual(done.provisioning_status, "Succeeded")
        self.assertEqual(len(waits), 2)


class SampleContractTests(unittest.TestCase):
    def test_agent_calls_use_the_project_responses_endpoint_with_an_agent_reference(self):
        source = (LESSON / "demo_agent.py").read_text(encoding="utf-8")
        self.assertIn("agent_reference", source)
        self.assertIn("openai.responses.create", source)
        self.assertIn("PromptAgentDefinition", source)

    def test_tracing_opt_in_precedes_the_import_of_the_samples(self):
        source = (LESSON / "enable_tracing.py").read_text(encoding="utf-8")
        self.assertLess(source.index("AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING"), source.index("import demo_agent"))

    def test_content_recording_is_off_unless_requested(self):
        args = enable_tracing.parse_args([])
        self.assertFalse(args.record_content)

    def test_samples_read_configuration_from_the_environment(self):
        for name in ("FOUNDRY_PROJECT_ENDPOINT", "MONITORED_AGENT_NAME", "APPLICATIONINSIGHTS_CONNECTION_STRING"):
            self.assertIn(name, (LESSON / ".env.example").read_text(encoding="utf-8"))
        with self.assertRaises(SystemExit):
            common.require_setting(("LESSON12_UNSET_VARIABLE",), "test")


class NoIdentifiersTests(unittest.TestCase):
    def test_no_identifiers_or_secrets_are_committed(self):
        guid = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)
        host = re.compile(r"([\w-]+)\.(services\.ai|openai|cognitiveservices)\.azure\.com", re.I)
        secrets = re.compile(r"InstrumentationKey=|IngestionEndpoint=|AccountKey=|sk-[A-Za-z0-9]{20,}|[A-Za-z0-9]{40,}==")
        for path in LESSON.rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=path.name):
                for found in guid.findall(text):
                    self.assertEqual(found, "00000000-0000-0000-0000-000000000000")
                for match in host.finditer(text):
                    self.assertTrue(match.group(1).startswith("<") or match.group(1) == "offline", f"hostname in {path.name}")
                self.assertIsNone(secrets.search(text), f"key-like string in {path.name}")
                self.assertNotRegex(text, r"/subscriptions/(?!<subscription-id>|00000000-)")


if __name__ == "__main__":
    unittest.main()
