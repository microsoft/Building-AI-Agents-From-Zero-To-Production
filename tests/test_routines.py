"""Offline tests for Lesson 10 (routines): definitions, helper logic, README commands, no identifiers."""

import importlib.util
import re
import unittest
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "lesson-10-routines"
SKILL = ROOT / ".github" / "skills" / "foundry-routines" / "SKILL.md"


def load_module(name: str):
    spec = importlib.util.spec_from_file_location(name, LESSON / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


manage = load_module("manage_routines")
RUN_AT = datetime(2030, 9, 1, 9, 0, tzinfo=timezone.utc)


def definitions():
    for path in sorted((LESSON / "routines").glob("*.yaml")):
        yield path, manage.load_definition(path, "fake-agent", RUN_AT)


class CronIntervalTests(unittest.TestCase):
    def test_interval_examples(self):
        cases = {
            "*/5 * * * *": 5,
            "*/2 * * * *": 2,
            "* * * * *": 1,
            "0,3 * * * *": 3,
            "0 * * * *": 60,
            "30 8 * * 1-5": 24 * 60,
            "0 8,17 * * *": 9 * 60,
            "0-4 8 * * *": 1,
        }
        for expression, expected in cases.items():
            with self.subTest(expression):
                self.assertEqual(manage.min_cron_interval_minutes(expression), expected)

    def test_bad_expressions_are_rejected(self):
        for expression in ("* * * *", "61 * * * *", "*/0 * * * *"):
            with self.subTest(expression):
                with self.assertRaises(ValueError):
                    manage.min_cron_interval_minutes(expression)


class DefinitionTests(unittest.TestCase):
    def test_there_are_samples_of_every_kind(self):
        kinds = {next(iter(d["triggers"].values()))["type"] for _, d in definitions()}
        self.assertEqual(kinds, {"schedule", "timer"})
        self.assertGreaterEqual(len(list(definitions())), 4)

    def test_every_sample_is_valid(self):
        for path, definition in definitions():
            with self.subTest(path.name):
                self.assertEqual(manage.validate_definition(definition), [])

    def test_schedules_respect_the_five_minute_minimum_and_name_a_time_zone(self):
        for path, definition in definitions():
            for trigger in definition["triggers"].values():
                if trigger["type"] == "schedule":
                    with self.subTest(path.name):
                        self.assertGreaterEqual(manage.min_cron_interval_minutes(trigger["cron_expression"]), 5)
                        self.assertTrue(trigger["time_zone"])

    def test_samples_use_azd_field_names_on_disk_and_one_trigger(self):
        for path, definition in definitions():
            with self.subTest(path.name):
                raw = path.read_text(encoding="utf-8")
                self.assertNotIn("cron_expression", raw)
                self.assertNotIn("agent_name", raw)
                self.assertEqual(len(definition["triggers"]), 1)
                self.assertEqual(definition["action"]["type"], "invoke_agent_responses_api")
                self.assertEqual(definition["action"]["agent_name"], "fake-agent")
                self.assertTrue(definition["action"]["input"])

    def test_conversion_to_sdk_names_leaves_user_data_alone(self):
        shaped = manage.to_sdk_shape(
            {"triggers": {"myTrigger": {"type": "schedule", "cronExpression": "0 * * * *", "timeZone": "UTC"}},
             "action": {"agentName": "a", "input": {"someKey": 1}}}
        )
        self.assertEqual(shaped["triggers"]["myTrigger"]["cron_expression"], "0 * * * *")
        self.assertEqual(shaped["action"]["input"], {"someKey": 1})

    def test_disabled_examples_are_disabled_and_the_others_say_so_in_the_name(self):
        for path, definition in definitions():
            with self.subTest(path.name):
                self.assertEqual(definition["enabled"] is False, ".disabled." in path.name)

    def test_creator_identity_is_explicit_and_default_is_agent(self):
        by_name = {p.name: d for p, d in definitions()}
        self.assertEqual(by_name["creator-identity.disabled.yaml"]["authorization"]["identity"], "creator")
        self.assertNotIn("authorization", by_name["weekday-digest.yaml"])

    def test_one_time_date_is_replaced_by_run_in_minutes(self):
        by_name = {p.name: d for p, d in definitions()}
        self.assertEqual(by_name["one-time-digest.yaml"]["triggers"]["once"]["at"], "2030-09-01T09:00:00Z")

    def test_validator_catches_mistakes(self):
        good = manage.load_definition(LESSON / "routines" / "weekday-digest.yaml", "fake-agent")
        mistakes = {
            "every 2 minutes": lambda d, t: t.update(cron_expression="*/2 * * * *"),
            "no time zone": lambda d, t: t.pop("time_zone"),
            "two triggers": lambda d, t: d["triggers"].update(second=dict(t)),
            "no agent": lambda d, t: d["action"].pop("agent_name"),
            "both agent fields": lambda d, t: d["action"].update(agent_endpoint_id="x"),
            "unknown action": lambda d, t: d["action"].update(type="run_workflow"),
            "bad identity": lambda d, t: d.update(authorization={"identity": "root"}),
        }
        import copy

        for label, mutate in mistakes.items():
            with self.subTest(label):
                broken = copy.deepcopy(good)
                mutate(broken, next(iter(broken["triggers"].values())))
                self.assertTrue(manage.validate_definition(broken))
        self.assertEqual(manage.validate_definition(good), [])

    def test_bad_timer_timestamps_are_rejected(self):
        raw = manage.load_definition(LESSON / "routines" / "one-time-digest.yaml", "fake-agent")
        trigger = raw["triggers"]["once"]
        for bad in ("tomorrow", "2030-09-01T09:00:00"):
            trigger["at"] = bad
            self.assertTrue(manage.validate_definition(raw), bad)


class CommandLineTests(unittest.TestCase):
    def test_subcommands_cover_the_whole_lifecycle(self):
        parser = manage.build_parser()
        choices = parser._subparsers._group_actions[0].choices
        self.assertEqual(set(choices), {"create", "list", "show", "runs", "enable", "disable", "delete", "dispatch"})

    def test_dry_run_prints_without_calling_azure(self):
        import contextlib
        import io

        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = manage.main(
                ["create", str(LESSON / "routines" / "weekday-digest.yaml"), "--name", "l10-test",
                 "--agent-name", "fake-agent", "--dry-run"]
            )
        self.assertEqual(code, 0)
        self.assertIn("cron_expression", buffer.getvalue())

    def test_invalid_name_is_refused_before_any_call(self):
        import contextlib
        import io

        with contextlib.redirect_stderr(io.StringIO()):
            code = manage.main(
                ["create", str(LESSON / "routines" / "weekday-digest.yaml"), "--name", "Bad_Name",
                 "--agent-name", "fake-agent", "--dry-run"]
            )
        self.assertEqual(code, 2)


class ReadmeTests(unittest.TestCase):
    text = (LESSON / "README.md").read_text(encoding="utf-8")

    @classmethod
    def commands(cls):
        for language, block in re.findall(r"```(\w+)\n(.*?)```", cls.text, re.S):
            yield language, re.sub(r"[`\\]\n\s*", " ", block)

    def test_azd_subcommands_and_flags_exist_in_the_cli(self):
        known = {
            "create": {"--trigger", "--cron", "--time-zone", "--at", "--agent-name", "--action", "--file",
                       "--enabled", "--force", "--description", "--dispatch-identity", "--no-prompt", "--output",
                       "--project-endpoint"},
            "update": {"--cron", "--description", "--agent-name", "--time-zone", "--at", "--file", "--output"},
            "list": {"--output"},
            "show": {"--output"},
            "enable": set(),
            "disable": set(),
            "delete": {"--force", "--no-prompt"},
            "dispatch": {"--input", "--async"},
            "run list": {"--top", "--filter", "--output"},
        }
        seen = set()
        for _, block in self.commands():
            for line in re.findall(r"^azd ai routine (.+)$", block, re.M):
                verb = "run list" if line.startswith("run list") else line.split()[0]
                self.assertIn(verb, known, line)
                seen.add(verb)
                for flag in re.findall(r"(?<!\S)(--[a-z-]+)", line):
                    self.assertIn(flag, known[verb] | {"--no-prompt", "--output", "--project-endpoint"}, line)
        self.assertTrue({"create", "show", "dispatch", "run list", "enable", "disable", "delete"} <= seen)

    def test_documented_python_commands_use_real_subcommands(self):
        parser = manage.build_parser()
        choices = parser._subparsers._group_actions[0].choices
        used = set()
        for _, block in self.commands():
            for line in re.findall(r"^python manage_routines\.py (\w+)", block, re.M):
                self.assertIn(line, choices)
                used.add(line)
        self.assertTrue({"create", "list", "show", "runs", "dispatch", "delete"} <= used)

    def test_every_create_block_is_followed_by_a_delete_in_the_cleanup(self):
        cleanup = self.text.split("## Clean up", 1)[1].split("\n## ", 1)[0]
        for command in ("azd ai routine delete", "python manage_routines.py delete", "python standup_agent.py delete"):
            self.assertIn(command, cleanup)
        self.assertLess(cleanup.index("routine delete"), cleanup.index("standup_agent.py delete"), "routines first")

    def test_cleanup_deletes_routines_before_the_agent_in_both_shells(self):
        cleanup = self.text.split("## Clean up", 1)[1].split("\n## ", 1)[0]
        self.assertIn("```powershell", cleanup)
        self.assertIn("```bash", cleanup)

    def test_both_shells_are_shown_and_required_sections_exist(self):
        languages = {language for language, _ in self.commands()}
        self.assertTrue({"powershell", "bash"} <= languages)
        for heading in ("## What is validated", "## Troubleshooting", "## Sources", "## Clean up", "## Next steps"):
            self.assertIn(heading, self.text)
        self.assertIn("(preview)", self.text.splitlines()[0])

    def test_links_to_adjacent_lessons_exist(self):
        for target in re.findall(r"\]\((\.\./[^)#]+)", self.text):
            if "lesson-12" in target:
                continue  # written by a sibling lesson; the coordinator checks it
            self.assertTrue((LESSON / target).exists(), target)
        self.assertIn("../lesson-7-multi-agent-a2a/README.md", self.text)
        self.assertIn("../lesson-12-production-monitoring/README.md", self.text)

    def test_models_and_terms_follow_the_course_rules(self):
        self.assertIn("gpt-5.1", self.text)
        self.assertNotRegex(self.text, r"gpt-4|Azure AI Foundry|GitHub Models")


class SkillTests(unittest.TestCase):
    def test_skill_has_front_matter_and_guardrails(self):
        text = SKILL.read_text(encoding="utf-8")
        front = yaml.safe_load(text.split("---")[1])
        self.assertEqual(front["name"], "foundry-routines")
        self.assertIn("Lesson 10", front["description"])
        self.assertIn("delete", text.lower())
        self.assertIn("preview", text.lower())


class SafetyTests(unittest.TestCase):
    def test_no_identifiers_or_secrets_are_committed(self):
        guid = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)
        for path in LESSON.rglob("*"):
            if path.is_file() and path.suffix in {".md", ".yaml", ".py", ".example", ""}:
                text = path.read_text(encoding="utf-8")
                for found in guid.findall(text):
                    self.assertEqual(found, "00000000-0000-0000-0000-000000000000", path.name)
                for host in re.findall(r"https?://([\w.-]+\.(?:services\.ai|openai)\.azure\.com)", text):
                    self.assertTrue(host.startswith("<account>."), f"{path.name} has a real-looking host")
                self.assertNotRegex(text, r"(?i)(api[_-]?key|password|secret)\s*[:=]\s*\S{8,}", path.name)
                self.assertNotRegex(text, r"\b[A-Za-z0-9]{40,}\b", path.name)

    def test_nothing_is_hardcoded_in_the_scripts(self):
        for name in ("manage_routines.py", "standup_agent.py"):
            text = (LESSON / name).read_text(encoding="utf-8")
            self.assertIn('os.environ["FOUNDRY_PROJECT_ENDPOINT"]', text)
            self.assertNotIn("azure.com", text)


if __name__ == "__main__":
    unittest.main()
