"""Offline tests for lesson 13 (ship agents with CI/CD).

They read the two workflow templates, the smoke cases, the evaluation files and the lesson
Markdown. No Azure credentials, GitHub runner or network are needed.

Two checks use a tool from the PATH and skip when it is missing: ``jq`` (override the path with
the JQ environment variable) and ``actionlint`` (override with ACTIONLINT).
"""

import json
import os
import re
import shlex
import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "lesson-13-agent-cicd"
WORKFLOWS = LESSON / "workflows"
EVALS = LESSON / "evals"
README = LESSON / "README.md"
ROLLBACK = LESSON / "rollback.md"
SKILL = ROOT / ".github" / "skills" / "agent-cicd" / "SKILL.md"
EXTENSION_PINS = ROOT / ".github" / "azd-extensions.txt"
INSTALLED_WORKFLOWS = ROOT / ".github" / "workflows"
TEMPLATE_NAMES = ("deploy-hosted-agent.yml", "evaluate-agent.yml")
MARKDOWN_FILES = (README, ROLLBACK, SKILL)

# Flags copied from `azd <command> --help` (azd 1.40.2, azure.ai.agents 1.3.1 and
# azure.ai.evaluations 1.0.0-beta.2). Every azd command the lesson shows or runs must be listed here.
GLOBAL_FLAGS = {"--cwd", "--debug", "--environment", "--no-prompt", "--output", "-C", "-e", "-o"}
AZD_FLAGS = {
    "extension install": {"--force", "--no-dependencies", "--source", "--version", "-f", "-s", "-v"},
    "env new": {"--location", "--subscription", "-l"},
    "env set": {"--file"},
    "env select": set(),
    "config set": set(),
    "deploy": {"--all", "--from-package", "--preview", "--timeout"},
    "package": {"--all", "--output-path"},
    "pipeline config": {
        "--applicationServiceManagementReference", "--auth-type", "--principal-id", "--principal-name",
        "--principal-role", "--provider", "--remote-name", "-m",
    },
    "ai agent doctor": {"--local-only", "--unredacted"},
    "ai agent show": set(),
    "ai agent endpoint show": set(),
    "ai agent endpoint update": {"--force"},
    "ai agent delete": {"--force", "--version"},
    "ai agent init": {
        "--acr-connection", "--agent-name", "--dep-resolution", "--deploy-mode", "--description",
        "--entry-point", "--force", "--harness", "--image", "--infra", "--instructions", "--kind",
        "--model", "--model-deployment", "--project-id", "--protocol", "--rai-policy",
        "--registry-connection", "--runtime", "--src", "--template", "--voice", "-d", "-p", "-s", "-t",
    },
    "ai eval create": {"--from-file", "--path", "--project-endpoint"},
    "ai eval run start": {
        "--dataset", "--eval", "--fail-on", "--max-samples", "--name", "--no-wait", "--path",
        "--project-endpoint", "--wait",
    },
    "ai eval run show": {"--eval", "--fail-on", "--path", "--project-endpoint", "--run", "--wait"},
    "ai eval run output export": {
        "--eval", "--force", "--format", "--output-file", "--path", "--project-endpoint", "--run",
    },
    "ai eval delete": {"--force", "--project-endpoint"},
}

# Command groups such as `azd ai eval` take no flags of their own; prose may name them.
GROUPS = {
    " ".join(path.split()[:size]) for path in AZD_FLAGS for size in range(1, len(path.split()))
}

_workflow_cache = {}


def load_workflow(name):
    if name not in _workflow_cache:
        _workflow_cache[name] = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    return _workflow_cache[name]


def triggers(workflow):
    # PyYAML reads the bare key `on` as the boolean True.
    return workflow.get("on", workflow.get(True))


def steps_of(job):
    return job.get("steps", [])


def step_named(job, fragment):
    for step in steps_of(job):
        if fragment in step.get("name", ""):
            return step
    raise AssertionError(f"no step whose name contains {fragment!r}")


def step_index(job, fragment):
    for index, step in enumerate(steps_of(job)):
        if fragment in step.get("name", ""):
            return index
    raise AssertionError(f"no step whose name contains {fragment!r}")


def run_scripts(workflow):
    for job_id, job in workflow["jobs"].items():
        for step in steps_of(job):
            if "run" in step:
                yield job_id, step.get("name", ""), step["run"]


def uses_of(step):
    return step.get("uses", "")


def has_login(job):
    return any(uses_of(step).startswith("azure/login@") for step in steps_of(job))


def flat(text):
    return " ".join(str(text).split())


def read_text(path):
    return path.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------------------------
# azd command extraction (workflow scripts and Markdown)
# ---------------------------------------------------------------------------------------------

FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
PROMPT = re.compile(r"^(?:\$|>|PS>|PS [^>]*>)\s+")
SHELL_BREAKS = {"|", "||", "&&", ";", ">", ">>", "2>&1", "<"}
AZD_AT_COMMAND = re.compile(r"(?:^|&&|\|\||[;(!]|\bthen\b|\bdo\b)\s*azd\s+(?P<rest>[^\n]*)", re.M)
SCRIPT_CUT = re.compile(r"\s(?:>>?|\||\|\||&&)\s|;|\)")


def markdown_azd_commands(text):
    """Yield the azd commands in fenced code blocks and inline code."""
    lines = text.splitlines()
    fence, index = None, 0
    while index < len(lines):
        raw = lines[index]
        marker = FENCE.match(raw)
        if marker:
            if fence is None:
                fence = marker.group(1)[0]
            elif marker.group(1)[0] == fence:
                fence = None
            index += 1
            continue
        if fence is not None:
            command = PROMPT.sub("", raw.strip())
            if re.match(r"azd(\s|$)", command):
                while command.endswith(("\\", "`")) and index + 1 < len(lines):
                    command = command[:-1].rstrip() + " " + lines[index + 1].strip()
                    index += 1
                yield command
        else:
            for span in re.findall(r"`([^`\n]+)`", raw):
                if re.match(r"azd\s+\S", span.strip()):
                    yield span.strip()
        index += 1


def mask_quotes(script):
    """Replace the text inside quotes with x so that prose in an echo is not read as a command."""
    masked, quote, index = [], None, 0
    while index < len(script):
        char = script[index]
        if quote:
            if char == "\\" and quote == '"' and index + 1 < len(script):
                masked.append("xx")
                index += 2
                continue
            if char == quote:
                quote = None
                masked.append(char)
            else:
                masked.append("\n" if char == "\n" else "x")
        else:
            if char in "\"'":
                quote = char
            masked.append(char)
        index += 1
    return "".join(masked)


def workflow_azd_commands(workflow):
    """Yield the azd commands that the run steps of a workflow execute."""
    for _job, _step, script in run_scripts(workflow):
        script = re.sub(r"\\\r?\n\s*", " ", script)
        masked = mask_quotes(script)
        for match in AZD_AT_COMMAND.finditer(masked):
            start, end = match.span("rest")
            cut = SCRIPT_CUT.search(masked[start:end])
            stop = start + (cut.start() if cut else end - start)
            yield "azd " + script[start:stop].strip()


def parse_azd(command):
    """Return (known command path or None, flags used)."""
    try:
        tokens = shlex.split(command, comments=True, posix=True)
    except ValueError:
        tokens = command.split()
    kept = []
    for token in tokens:
        if token in SHELL_BREAKS:
            break
        kept.append(token)
    words = kept[1:] if kept and kept[0] == "azd" else kept
    path = None
    for candidate in sorted(AZD_FLAGS, key=lambda name: -len(name.split())):
        parts = candidate.split()
        if words[: len(parts)] == parts:
            path = candidate
            break
    if path is None:
        lead = []
        for word in words:
            if not re.fullmatch(r"[a-z]+", word):
                break
            lead.append(word)
        if " ".join(lead) in GROUPS:
            path = " ".join(lead)
    flags = {token.split("=", 1)[0] for token in words if token.startswith("-") and len(token) > 1}
    return path, flags


def markdown_flag_index():
    index = {}
    for path in MARKDOWN_FILES:
        if not path.exists():
            continue
        for command in markdown_azd_commands(read_text(path)):
            known, flags = parse_azd(command)
            if known:
                index.setdefault(known, set()).update(flags)
    return index


# ---------------------------------------------------------------------------------------------
# Workflow structure and security
# ---------------------------------------------------------------------------------------------

USES_LINE = re.compile(r"^\s*(?:-\s+)?uses:\s*(?P<ref>\S+)(?:\s+#\s*(?P<comment>.*?))?\s*$", re.M)
PINNED_REF = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}$")
VERSION_COMMENT = re.compile(r"^v\d+(?:\.\d+){1,2}$")
ALLOWED_SECRETS = {"AZURE_CLIENT_ID", "AZURE_TENANT_ID", "AZURE_SUBSCRIPTION_ID"}


class WorkflowTemplateTests(unittest.TestCase):
    """Checks that apply to both templates."""

    def each_template(self):
        for name in TEMPLATE_NAMES:
            with self.subTest(template=name):
                yield name, load_workflow(name)

    def test_templates_exist_and_parse(self):
        for name, workflow in self.each_template():
            self.assertIsInstance(workflow, dict)
            self.assertTrue(workflow.get("name"))
            self.assertTrue(workflow.get("jobs"))

    def test_every_action_is_pinned_to_a_full_commit_sha_with_a_version_comment(self):
        for name in TEMPLATE_NAMES:
            with self.subTest(template=name):
                text = read_text(WORKFLOWS / name)
                matches = list(USES_LINE.finditer(text))
                self.assertTrue(matches, "the template uses no actions")
                for match in matches:
                    ref, comment = match.group("ref"), match.group("comment") or ""
                    self.assertRegex(ref, PINNED_REF, f"{ref} is not pinned to a 40-character commit SHA")
                    self.assertRegex(comment, VERSION_COMMENT, f"{ref} needs a trailing '# vX.Y.Z' comment")

    def test_the_same_action_has_the_same_pin_in_both_templates(self):
        pins = {}
        for name in TEMPLATE_NAMES:
            for match in USES_LINE.finditer(read_text(WORKFLOWS / name)):
                action, sha = match.group("ref").split("@")
                pins.setdefault(action, set()).add((sha, match.group("comment")))
        for action, values in pins.items():
            with self.subTest(action=action):
                self.assertEqual(len(values), 1, f"{action} is pinned differently: {sorted(values)}")

    def test_top_level_permissions_are_empty(self):
        for name, workflow in self.each_template():
            self.assertEqual(workflow.get("permissions"), {})

    def test_jobs_declare_only_read_contents_and_optional_id_token(self):
        for name, workflow in self.each_template():
            for job_id, job in workflow["jobs"].items():
                permissions = job.get("permissions")
                self.assertIsInstance(permissions, dict, f"{job_id} must declare permissions")
                self.assertEqual(permissions.get("contents"), "read", job_id)
                self.assertLessEqual(set(permissions), {"contents", "id-token"}, job_id)
                self.assertIn(permissions.get("id-token"), (None, "write"), job_id)

    def test_id_token_write_is_granted_only_to_jobs_that_sign_in_to_azure(self):
        for name, workflow in self.each_template():
            for job_id, job in workflow["jobs"].items():
                granted = job["permissions"].get("id-token") == "write"
                self.assertEqual(granted, has_login(job), f"{job_id}: id-token and azure/login must go together")

    def test_no_privileged_triggers(self):
        for name, workflow in self.each_template():
            events = triggers(workflow)
            events = set(events) if isinstance(events, (dict, list)) else {events}
            self.assertFalse(events & {"pull_request_target", "workflow_run", "issue_comment"}, events)
            code = "\n".join(
                line for line in read_text(WORKFLOWS / name).splitlines() if not line.lstrip().startswith("#")
            )
            self.assertNotIn("pull_request_target", code)

    def test_jobs_have_timeouts_and_a_pinned_runner_image(self):
        for name, workflow in self.each_template():
            for job_id, job in workflow["jobs"].items():
                self.assertIsInstance(job.get("timeout-minutes"), int, job_id)
                self.assertLessEqual(job["timeout-minutes"], 60, job_id)
                self.assertEqual(job.get("runs-on"), "ubuntu-24.04", job_id)

    def test_checkout_does_not_keep_the_token(self):
        for name, workflow in self.each_template():
            for job_id, job in workflow["jobs"].items():
                for step in steps_of(job):
                    if uses_of(step).startswith("actions/checkout@"):
                        self.assertIs(step.get("with", {}).get("persist-credentials"), False, job_id)

    def test_secrets_context_is_limited_to_identity_values(self):
        for name in TEMPLATE_NAMES:
            with self.subTest(template=name):
                used = set(re.findall(r"secrets\.([A-Za-z0-9_]+)", read_text(WORKFLOWS / name)))
                self.assertLessEqual(used, ALLOWED_SECRETS)

    def test_scripts_do_not_leak_values(self):
        forbidden = ("get-values", "set -x", "set -o xtrace", "printenv", "report_url", "created_by", "ACTIONS_STEP_DEBUG")
        for name, workflow in self.each_template():
            for job_id, step, script in run_scripts(workflow):
                for needle in forbidden:
                    self.assertNotIn(needle, script, f"{job_id} / {step}")
                self.assertNotIn("${{", script, f"{job_id} / {step}: pass expressions through env:, not run:")
                for line in script.splitlines():
                    if line.lstrip().startswith("echo") and "::add-mask::" not in line:
                        self.assertNotRegex(line, r"\$\{?(run_id|token|TOKEN)\b", f"{job_id} / {step}: {line}")

    def test_path_filters_are_literal(self):
        for name, workflow in self.each_template():
            events = triggers(workflow)
            for event in ("push", "pull_request"):
                for pattern in (events.get(event) or {}).get("paths", []):
                    self.assertNotIn("${{", pattern)
                    self.assertFalse(pattern.startswith("/"), pattern)

    def test_shared_tool_versions_agree(self):
        deploy, evaluate = (load_workflow(name) for name in TEMPLATE_NAMES)
        for key in ("AZD_VERSION", "AGENTS_EXTENSION_VERSION", "SERVICE", "AGENT_DIR", "SMOKE_CASES"):
            self.assertEqual(deploy["env"][key], evaluate["env"][key], key)

    def test_templates_are_not_installed_as_workflows_in_this_repository(self):
        for name in TEMPLATE_NAMES:
            self.assertFalse((INSTALLED_WORKFLOWS / name).exists(), f"{name} would run in the course repository")

    def test_extension_versions_match_the_course_pins(self):
        if not EXTENSION_PINS.exists():
            self.skipTest("no .github/azd-extensions.txt")
        pins = {}
        for line in read_text(EXTENSION_PINS).splitlines():
            parts = line.split("#")[0].split()
            if len(parts) == 2:
                pins[parts[0]] = parts[1]
        deploy, evaluate = (load_workflow(name) for name in TEMPLATE_NAMES)
        self.assertEqual(deploy["env"]["AGENTS_EXTENSION_VERSION"], pins["azure.ai.agents"])
        self.assertEqual(evaluate["env"]["AGENTS_EXTENSION_VERSION"], pins["azure.ai.agents"])
        self.assertEqual(evaluate["env"]["EVALUATIONS_EXTENSION_VERSION"], pins["azure.ai.evaluations"])


class DeployWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.workflow = load_workflow("deploy-hosted-agent.yml")
        self.jobs = self.workflow["jobs"]

    def test_runs_on_main_pushes_and_on_demand_only(self):
        events = triggers(self.workflow)
        self.assertEqual(set(events), {"push", "workflow_dispatch"})
        self.assertEqual(events["push"]["branches"], ["main"])
        self.assertTrue(events["push"]["paths"])

    def test_jobs_run_in_order(self):
        self.assertEqual(list(self.jobs), ["build-test", "deploy-staging", "promote-production"])
        self.assertEqual(self.jobs["deploy-staging"]["needs"], "build-test")
        self.assertEqual(self.jobs["promote-production"]["needs"], "deploy-staging")

    def test_build_and_test_has_no_azure_access(self):
        job = self.jobs["build-test"]
        self.assertFalse(has_login(job))
        self.assertNotIn("environment", job)
        self.assertEqual(job["permissions"], {"contents": "read"})
        text = yaml.safe_dump(job)
        self.assertNotIn("secrets.", text)
        self.assertNotIn("vars.", text)

    def test_environments_gate_staging_and_production(self):
        self.assertEqual(self.jobs["deploy-staging"]["environment"], "staging")
        self.assertEqual(self.jobs["promote-production"]["environment"], "production")
        for job_id in ("deploy-staging", "promote-production"):
            self.assertIn("refs/heads/main", self.jobs[job_id]["if"])

    def test_deployments_are_serialised_and_never_cancelled(self):
        groups = set()
        for job_id in ("deploy-staging", "promote-production"):
            concurrency = self.jobs[job_id]["concurrency"]
            self.assertIs(concurrency["cancel-in-progress"], False, job_id)
            groups.add(concurrency["group"])
        self.assertEqual(len(groups), 2)

    def test_stale_run_guard_comes_before_anything_touches_azure(self):
        job = self.jobs["promote-production"]
        self.assertEqual(step_index(job, "newer commit"), 0)
        script = step_named(job, "newer commit")["run"]
        self.assertIn("GITHUB_SHA", script)
        self.assertIn("exit 1", script)

    def test_production_is_pinned_before_the_candidate_is_deployed(self):
        job = self.jobs["promote-production"]
        order = [
            "Find the version production serves now",
            "Pin production to its current version",
            "Deploy the candidate version",
            "Smoke test the candidate in production",
            "Promote the candidate",
            "Check which version production serves",
            "Smoke test production as clients see it",
            "Put the previous version back",
        ]
        positions = [step_index(job, name) for name in order]
        self.assertEqual(positions, sorted(positions))

    def test_candidate_is_smoke_tested_by_version_and_clients_by_endpoint(self):
        job = self.jobs["promote-production"]
        self.assertIn("agent_version", step_named(job, "Smoke test the candidate")["with"])
        self.assertNotIn("agent_version", step_named(job, "as clients see it")["with"])
        self.assertIn("agent_version", step_named(self.jobs["deploy-staging"], "Smoke test")["with"])

    def test_previous_version_is_restored_only_after_a_failed_promotion(self):
        condition = flat(step_named(self.jobs["promote-production"], "Put the previous version back")["if"])
        self.assertIn("failure()", condition)
        self.assertIn("steps.promote.outcome != 'skipped'", condition)

    def test_azure_yaml_stays_out_of_the_code_package(self):
        for job_id in ("deploy-staging", "promote-production"):
            script = step_named(self.jobs[job_id], "Prepare the azd environment")["run"]
            self.assertIn(".agentignore", script, job_id)
            self.assertIn("azure.yaml", script, job_id)

    def test_selector_is_a_single_full_traffic_rule(self):
        job = self.jobs["promote-production"]
        for fragment in ("Pin production", "Promote the candidate"):
            script = step_named(job, fragment)["run"]
            self.assertIn('"trafficPercentage":100', script.replace(" ", ""))
            self.assertIn("FixedRatio", script)
            self.assertIn("endpoint update", script)

    def test_templates_point_at_the_lesson_4_agent(self):
        env = self.workflow["env"]
        agent_dir = ROOT / env["AGENT_DIR"]
        definition = yaml.safe_load(read_text(agent_dir / "azure.yaml"))
        self.assertEqual(definition["services"][env["SERVICE"]]["host"], "azure.ai.agent")
        self.assertTrue((agent_dir / "requirements.txt").exists())
        self.assertTrue(list((agent_dir / "tests").glob("test_*.py")))
        self.assertTrue((ROOT / env["SMOKE_CASES"]).exists())


class EvaluateWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.workflow = load_workflow("evaluate-agent.yml")
        self.offline = self.workflow["jobs"]["offline-checks"]
        self.live = self.workflow["jobs"]["live-eval"]

    def test_runs_on_pull_requests_only_and_cancels_superseded_runs(self):
        self.assertEqual(set(triggers(self.workflow)), {"pull_request"})
        concurrency = self.workflow["concurrency"]
        self.assertIn("pull_request.number", concurrency["group"])
        self.assertIs(concurrency["cancel-in-progress"], True)

    def test_offline_checks_run_for_forks_with_no_secrets(self):
        self.assertNotIn("if", self.offline)
        self.assertNotIn("environment", self.offline)
        self.assertFalse(has_login(self.offline))
        self.assertEqual(self.offline["permissions"], {"contents": "read"})
        text = yaml.safe_dump(self.offline)
        self.assertNotIn("secrets.", text)
        self.assertNotIn("vars.", text)

    def test_live_job_needs_the_offline_checks_and_a_reviewed_environment(self):
        self.assertEqual(self.live["needs"], "offline-checks")
        self.assertEqual(self.live["environment"], "evaluation")

    def test_live_job_skips_forks_drafts_dependabot_and_an_unset_switch(self):
        condition = flat(self.live["if"])
        for needle in (
            "vars.AGENT_EVAL_ENABLED == 'true'",
            "github.event.pull_request.head.repo.full_name == github.repository",
            "github.event.pull_request.draft == false",
            "github.actor != 'dependabot[bot]'",
        ):
            self.assertIn(needle, condition)

    def test_gate_fails_below_the_pass_rate(self):
        rate = float(self.workflow["env"]["PASS_RATE"])
        self.assertTrue(0 < rate <= 1)
        script = step_named(self.live, "apply the gate")["run"]
        self.assertIn('--fail-on "pass-rate=$PASS_RATE"', script)
        self.assertIn("--wait", script)
        final = step_named(self.live, "Fail the check")
        self.assertIn("exit 1", final["run"])
        self.assertIn("!= '0'", final["if"])

    def test_the_run_id_never_reaches_the_log(self):
        for step in steps_of(self.live):
            script = step.get("run", "")
            for line in script.splitlines():
                if line.lstrip().startswith("echo"):
                    self.assertNotRegex(line, r"run[_-]id", line)

    def test_only_the_allowlisted_evidence_is_uploaded(self):
        step = step_named(self.live, "Upload the evidence")
        self.assertTrue(uses_of(step).startswith("actions/upload-artifact@"))
        self.assertTrue(step["with"]["path"].endswith("/evidence/evidence.json"))
        self.assertNotIn("*", step["with"]["path"])
        self.assertLessEqual(step["with"]["retention-days"], 30)
        self.assertIn("evidence.jq", step_named(self.live, "Export the evidence")["run"])

    def test_cleanup_always_runs_and_removes_raw_results(self):
        last = steps_of(self.live)[-1]
        self.assertEqual(last["if"], "always()")
        for needle in ("azd ai eval delete", "azd ai agent delete", "export.json", "gate.json"):
            self.assertIn(needle, last["run"])
        self.assertEqual(last["run"].strip().splitlines()[-1].strip(), "exit 0")

    def test_every_pull_request_gets_its_own_agent_and_evaluation(self):
        script = step_named(self.live, "Name the temporary resources")["run"]
        for needle in ("PR_NUMBER", "RUN_ID", "CI_AGENT_NAME", "EVAL_NAME", "-gt 63"):
            self.assertIn(needle, script)
        self.assertIn(".name = strenv(CI_AGENT_NAME)", step_named(self.live, "Prepare the azd environment")["run"])

    def test_dataset_respects_the_row_cap(self):
        rows = [json.loads(line) for line in read_text(EVALS / "dataset.jsonl").splitlines() if line.strip()]
        self.assertTrue(0 < len(rows) <= int(self.workflow["env"]["MAX_ROWS"]))


# ---------------------------------------------------------------------------------------------
# Smoke cases and evaluation files
# ---------------------------------------------------------------------------------------------

CONTENT_ASSERTIONS = {"contains_any", "contains_all", "contains_none"}
CASE_KEYS = {"id", "description", "prompt", "assertions", "save_response_id_as", "use_previous_response_id"}


class SmokeCaseTests(unittest.TestCase):
    def setUp(self):
        self.document = json.loads(read_text(LESSON / "smoke-cases.json"))
        self.cases = self.document["tests"]

    def test_top_level_shape(self):
        extra = {key for key in self.document if key != "tests" and not key.startswith("//")}
        self.assertEqual(extra, set())
        self.assertIsInstance(self.cases, list)
        self.assertGreaterEqual(len(self.cases), 3)

    def test_each_case_matches_the_runner_schema(self):
        for case in self.cases:
            with self.subTest(case=case.get("id")):
                self.assertLessEqual(set(case), CASE_KEYS)
                for key in ("id", "description", "prompt"):
                    self.assertIsInstance(case[key], str)
                    self.assertTrue(case[key].strip())
                assertions = case["assertions"]
                self.assertIsInstance(assertions, dict)
                self.assertTrue(assertions, "a case needs at least one assertion")
                self.assertLessEqual(set(assertions), CONTENT_ASSERTIONS | {"status"})
                self.assertIsInstance(assertions.get("status", 200), int)
                for key in CONTENT_ASSERTIONS & set(assertions):
                    words = assertions[key]
                    self.assertIsInstance(words, list)
                    self.assertTrue(words)
                    self.assertTrue(all(isinstance(word, str) and word.strip() for word in words))

    def test_most_cases_check_the_reply_text(self):
        # Status-only cases are fine for the setup turn of a thread or a tool whose output varies.
        with_text = [case for case in self.cases if CONTENT_ASSERTIONS & set(case["assertions"])]
        self.assertGreaterEqual(len(with_text), 3)

    def test_ids_are_unique(self):
        ids = [case["id"] for case in self.cases]
        self.assertEqual(len(ids), len(set(ids)))

    def test_threaded_cases_use_an_id_saved_by_an_earlier_case(self):
        saved = set()
        for case in self.cases:
            reused = case.get("use_previous_response_id")
            if reused:
                self.assertIn(reused, saved, case["id"])
            if case.get("save_response_id_as"):
                saved.add(case["save_response_id_as"])
        self.assertTrue(saved, "the lesson shows a two-turn case")

    def test_the_cases_cover_reachability_scope_and_threading(self):
        ids = {case["id"] for case in self.cases}
        self.assertLessEqual({"reachability", "prompt-adherence-offtopic", "threading-turn-2"}, ids)


class EvaluationFileTests(unittest.TestCase):
    def test_definition_targets_one_agent_with_stable_mappings(self):
        definition = yaml.safe_load(read_text(EVALS / "azure.eval.yaml"))
        self.assertEqual(len(definition["evals"]), 1)
        item = definition["evals"][0]
        self.assertEqual(item["source"], {"type": "local", "file": "./dataset.jsonl"})
        self.assertEqual(item["target"]["type"], "agent")
        self.assertEqual(item["target"]["name"], load_workflow("evaluate-agent.yml")["env"]["SERVICE"])
        self.assertTrue(item["evaluators"])
        for evaluator in item["evaluators"]:
            self.assertTrue(evaluator["evaluator"].startswith("builtin."))
            self.assertIn("model", evaluator["initializationParameters"])
            self.assertEqual(evaluator["dataMapping"]["query"], "{{item.query}}")
            # sample.output_items errors on rows where the agent called a tool.
            self.assertEqual(evaluator["dataMapping"]["response"], "{{sample.output_text}}")

    def test_dataset_rows_are_unique_queries(self):
        rows = [json.loads(line) for line in read_text(EVALS / "dataset.jsonl").splitlines() if line.strip()]
        queries = [row["query"] for row in rows]
        self.assertTrue(all(isinstance(query, str) and query.strip() for query in queries))
        self.assertEqual(len(queries), len(set(queries)))

    def test_evidence_filter_copies_only_the_allowlist(self):
        jq = os.environ.get("JQ") or shutil.which("jq")
        if not jq:
            self.skipTest("jq is not installed (set JQ to its path)")
        export = {
            "run": {
                "status": "completed",
                "duration": "PT1M",
                "result_counts": {"total": 2, "passed": 1, "failed": 1, "errored": 0},
                "per_model_usage": [
                    {"model_name": "judge", "invocation_count": 2, "total_tokens": 120, "cached_tokens": 7}
                ],
                "report_url": "https://example.invalid/SECRET-REPORT-LINK",
                "created_by": "SECRET-USER-NAME",
            },
            "items": [
                {
                    "status": "completed",
                    "datasource_item": {"query": "How do I get access?", "agent_version": "3", "response": "SECRET-ANSWER"},
                    "results": [
                        {
                            "name": "relevance",
                            "score": 5,
                            "threshold": 3,
                            "label": "pass",
                            "passed": True,
                            "status": "completed",
                            "reason": "r" * 400,
                            "sample": {"error": None, "input": "SECRET-SAMPLE-INPUT"},
                            "properties": {"sample_input": "SECRET-ANSWER"},
                        }
                    ],
                }
            ],
        }
        with TemporaryDirectory() as folder:
            source = Path(folder) / "export.json"
            source.write_text(json.dumps(export), encoding="utf-8")
            result = subprocess.run(
                [jq, "--arg", "threshold", "0.8", "--arg", "gate_exit", "2", "--arg", "agent", "pr-agent",
                 "-f", str(EVALS / "evidence.jq"), str(source)],
                capture_output=True, text=True, encoding="utf-8", timeout=60, check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        evidence = json.loads(result.stdout)
        self.assertEqual(evidence["gate"], {"pass_rate_threshold": 0.8, "exit_code": 2})
        self.assertEqual(evidence["agent"], "pr-agent")
        self.assertEqual(evidence["run"]["model_usage"], [{"model_name": "judge", "invocation_count": 2, "total_tokens": 120}])
        row = evidence["rows"][0]
        self.assertEqual((row["query"], row["agent_version"]), ("How do I get access?", "3"))
        self.assertEqual(len(row["results"][0]["reason"]), 300)
        for leaked in ("SECRET", "report_url", "created_by", "example.invalid"):
            self.assertNotIn(leaked, result.stdout)


# ---------------------------------------------------------------------------------------------
# Markdown, skill and commands
# ---------------------------------------------------------------------------------------------

def heading_slug(heading):
    text = re.sub(r"[`*]", "", heading.strip().lower())
    return re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", text))


def headings(text):
    in_fence, found = False, []
    for line in text.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
        elif not in_fence and (match := re.match(r"^#{1,6}\s+(.*?)\s*$", line)):
            found.append(match.group(1))
    return found


class MarkdownTests(unittest.TestCase):
    def test_files_exist(self):
        for path in MARKDOWN_FILES:
            self.assertTrue(path.exists(), path)

    def test_every_azd_command_uses_a_real_command_and_flags(self):
        for path in MARKDOWN_FILES:
            for command in markdown_azd_commands(read_text(path)):
                with self.subTest(file=path.name, command=command):
                    known, flags = parse_azd(command)
                    self.assertIsNotNone(known, "unknown azd command (add its help to AZD_FLAGS)")
                    self.assertLessEqual(flags, AZD_FLAGS.get(known, set()) | GLOBAL_FLAGS)

    def test_every_azd_command_in_the_templates_is_also_shown_in_markdown(self):
        shown = markdown_flag_index()
        for name in TEMPLATE_NAMES:
            commands = list(workflow_azd_commands(load_workflow(name)))
            self.assertTrue(commands, name)
            for command in commands:
                with self.subTest(template=name, command=command):
                    known, flags = parse_azd(command)
                    self.assertIsNotNone(known, "unknown azd command (add its help to AZD_FLAGS)")
                    self.assertLessEqual(flags, AZD_FLAGS[known] | GLOBAL_FLAGS)
                    self.assertIn(known, shown, f"azd {known} is not shown in the lesson Markdown")
                    self.assertLessEqual(flags, shown[known], f"azd {known} uses flags the Markdown never shows")

    def test_readme_has_the_required_sections(self):
        found = {heading.lower() for heading in headings(read_text(README))}
        for required in (
            "learning objectives", "prerequisites", "troubleshooting", "clean up", "what is validated",
            "sources", "next steps", "branch protection", "cost control", "roll back",
        ):
            self.assertIn(required, found)
        self.assertTrue(any(heading.startswith("harden") for heading in found))

    def test_readme_states_what_was_and_was_not_run(self):
        text = read_text(README)
        self.assertRegex(text, r"\*\*Status:\*\* checked \d{1,2} \w+ 20\d\d")
        self.assertIn("No GitHub-hosted workflow run was made", text)
        self.assertIn("`azd pipeline config` was not run", text)
        self.assertIn("**Beta**", text)
        self.assertIn("azd extension install azure.ai.evaluations", text)

    def test_readme_shows_powershell_and_bash(self):
        text = read_text(README)
        self.assertIn("**PowerShell**", text)
        self.assertIn("**bash**", text)

    def test_readme_documents_every_variable_and_environment_the_templates_read(self):
        text = read_text(README)
        for name in TEMPLATE_NAMES:
            workflow_text = read_text(WORKFLOWS / name)
            for variable in sorted(set(re.findall(r"(?:vars|secrets)\.([A-Z_]+)", workflow_text))):
                self.assertIn(variable, text, variable)
            for environment in re.findall(r"^\s+environment:\s*(\w+)", workflow_text, re.M):
                self.assertIn(f"`{environment}`", text, environment)

    def test_relative_links_and_anchors_resolve(self):
        for path in MARKDOWN_FILES:
            text = read_text(path)
            own_anchors = {heading_slug(heading) for heading in headings(text)}
            for target in re.findall(r"\[[^\]]+\]\(([^)\s]+)\)", text):
                if re.match(r"(?:https?:|mailto:)", target):
                    continue
                with self.subTest(file=path.name, link=target):
                    base, _, anchor = target.partition("#")
                    if base:
                        destination = (path.parent / base).resolve()
                        self.assertTrue(destination.exists(), f"{target} does not exist")
                        if anchor and destination.suffix == ".md":
                            anchors = {heading_slug(h) for h in headings(read_text(destination))}
                            self.assertIn(anchor, anchors)
                    else:
                        self.assertIn(anchor, own_anchors)

    def test_learn_links_have_no_locale(self):
        for path in MARKDOWN_FILES:
            for url in re.findall(r"https://learn\.microsoft\.com/\S+", read_text(path)):
                self.assertNotRegex(url, r"learn\.microsoft\.com/[a-z]{2}-[a-z]{2}/", url)

    def test_rollback_runbook_covers_the_essentials(self):
        text = read_text(ROLLBACK)
        for needle in (
            "azd ai agent endpoint update", "azd ai agent endpoint show", "agent_reference.version",
            "azd ai agent delete", "--version", "idle",
        ):
            self.assertIn(needle, text)

    def test_skill_has_front_matter_and_the_standard_sections(self):
        text = read_text(SKILL)
        match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(match, "SKILL.md needs front matter")
        front = yaml.safe_load(match.group(1))
        self.assertEqual(front["name"], "agent-cicd")
        self.assertTrue(front["description"].strip())
        found = {heading.lower() for heading in headings(text)}
        for required in ("guardrails (always apply)", "how to help", "validate", "references"):
            self.assertIn(required, found)


# ---------------------------------------------------------------------------------------------
# Repository hygiene
# ---------------------------------------------------------------------------------------------

TEXT_SUFFIXES = {".md", ".yml", ".yaml", ".json", ".jsonl", ".jq", ".txt", ".ps1", ".sh", ".py"}
GUID = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")
SECRET_PATTERNS = {
    "an API key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    "a GitHub token": re.compile(r"\b(?:ghp|gho|ghs|ghu|ghr)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"),
    "a JWT": re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"),
    "a bearer token": re.compile(r"Bearer\s+[A-Za-z0-9._~+/=-]{30,}"),
    "a SAS signature": re.compile(r"[?&]sig=[A-Za-z0-9%]{10,}"),
    "a private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "a storage key": re.compile(r"AccountKey=[A-Za-z0-9+/=]{20,}"),
}
SERVICE_HOST = re.compile(
    r"https?://([A-Za-z0-9.-]+?)\.(?:services\.ai\.azure\.com|openai\.azure\.com|cognitiveservices\.azure\.com|"
    r"search\.windows\.net|blob\.core\.windows\.net|vault\.azure\.net|azurecr\.io|"
    r"applicationinsights\.azure\.com|azure-api\.net)\b"
)
PLACEHOLDER_WORDS = ("your", "example", "offline", "contoso", "sample", "placeholder", "fixture")
LOCAL_TRACES = (r"C:\Users", "l13-val", "/tmp/", "/home/")
POLICY = {
    "a retired model": re.compile(r"\bgpt-(?:4|3\.5|35)"),
    "an old client class": re.compile(r"AzureAIClient|AzureAIAgentClient|AzureOpenAIChatClient"),
    "GitHub Models": re.compile(r"models\.github\.ai|models\.inference\.ai\.azure\.com"),
    "the old product name": re.compile(r"Azure AI Foundry", re.I),
}
FORBIDDEN_FILES = (".azure", ".env", "evidence.json", "export.json", "__pycache__")


def lesson_files():
    for path in sorted(LESSON.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            yield path
    if SKILL.exists():
        yield SKILL


def lesson_text_files():
    for path in lesson_files():
        if path.suffix in TEXT_SUFFIXES or path.name == ".gitignore":
            yield path


class HygieneTests(unittest.TestCase):
    def test_no_live_identifiers_secrets_or_local_paths(self):
        for path in lesson_text_files():
            text = read_text(path)
            with self.subTest(file=path.name):
                for guid in GUID.findall(text):
                    self.assertFalse(set(guid) - {"0", "-"}, f"a real-looking GUID: {guid}")
                for label, pattern in SECRET_PATTERNS.items():
                    self.assertIsNone(pattern.search(text), f"looks like {label}")
                for match in SERVICE_HOST.finditer(text):
                    self.assertTrue(
                        any(word in match.group(1).lower() for word in PLACEHOLDER_WORDS),
                        f"a real-looking service host: {match.group(0)}",
                    )
                self.assertNotRegex(text, r"/subscriptions/(?!<)[0-9a-fA-F]{8}-")
                for trace in LOCAL_TRACES:
                    self.assertNotIn(trace, text)

    def test_course_policy(self):
        for path in lesson_text_files():
            text = read_text(path)
            for label, pattern in POLICY.items():
                # Skills tell an assistant which product name to avoid, so only they may print it.
                if path == SKILL and label == "the old product name":
                    continue
                with self.subTest(file=path.name, rule=label):
                    self.assertIsNone(pattern.search(text), f"mentions {label}")

    def test_no_local_state_is_committed(self):
        for path in lesson_files():
            relative = path.relative_to(LESSON) if LESSON in path.parents else path
            for part in relative.parts:
                self.assertNotIn(part, FORBIDDEN_FILES, str(relative))
                self.assertFalse(part.startswith(".env") and part != ".env.example", str(relative))

    def test_gitignore_keeps_local_state_out(self):
        lines = {line.strip() for line in read_text(LESSON / ".gitignore").splitlines()}
        for entry in (".azure/", ".env", "evals/evidence.json"):
            self.assertIn(entry, lines)


class ActionlintTests(unittest.TestCase):
    def test_templates_pass_actionlint(self):
        tool = os.environ.get("ACTIONLINT") or shutil.which("actionlint")
        if not tool:
            self.skipTest("actionlint is not installed (set ACTIONLINT to its path)")
        result = subprocess.run(
            [tool, "-no-color", *(str(WORKFLOWS / name) for name in TEMPLATE_NAMES)],
            capture_output=True, text=True, encoding="utf-8", timeout=180, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
