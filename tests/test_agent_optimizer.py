"""Offline tests for lesson 9 (optimize your agent with the agent optimizer, preview).

No Azure credentials, azd or network are needed.
"""

import ast
import json
import re
import unittest
from pathlib import Path

import yaml

LESSON = Path(__file__).resolve().parents[1] / "lesson-9-agent-optimizer"
AGENT = LESSON / "onboarding-agent"
BASELINE = AGENT / ".agent_configs" / "baseline"
README = LESSON / "README.md"

# Flags of `azd ai agent optimize` and its subcommands in azure.ai.agents 1.3.1 (from --help).
OPTIMIZE_FLAGS = {
    "--agent", "--config", "--dataset", "--endpoint", "--eval", "--eval-config", "--eval-model",
    "--evaluator", "--goal", "--max-candidates", "--no-wait", "--optimize-model", "--poll-interval",
    "--project-endpoint", "--target-model", "--cwd", "--debug", "--environment", "--no-prompt",
    "--output", "--help", "--candidate", "--watch", "--file", "--target-path", "--limit", "--status",
}
SUBCOMMANDS = {"apply", "cancel", "deploy", "download", "list", "status"}


def fenced_blocks(text):
    return re.findall(r"```(\w+)?\n(.*?)```", text, flags=re.S)


def commands(text, prefix):
    """Shell commands that start with prefix, with line continuations joined."""
    found = []
    for lang, body in fenced_blocks(text):
        if lang not in {"bash", "powershell"}:
            continue
        joined = re.sub(r"\s*[\\`]\n\s*", " ", body)
        found += [line.strip() for line in joined.splitlines() if line.strip().startswith(prefix)]
    return found


class ReadmeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = README.read_text(encoding="utf-8")
        cls.optimize = commands(cls.text, "azd ai agent optimize")

    def test_documents_every_step_of_the_loop(self):
        verbs = {c.split()[4] for c in self.optimize if len(c.split()) > 4 and c.split()[4] in SUBCOMMANDS}
        self.assertEqual(verbs, SUBCOMMANDS)
        self.assertTrue(any(c.split()[4].startswith("--") for c in self.optimize), "no run command")
        self.assertIn("optimize cancel", self.text)
        self.assertIn("optimize download", self.text)

    def test_every_documented_flag_exists_in_the_cli(self):
        for command in self.optimize:
            for flag in re.findall(r"(?<=\s)--[a-z][a-z-]*", command):
                self.assertIn(flag, OPTIMIZE_FLAGS, f"{flag} in: {command}")

    def test_run_command_follows_course_policy(self):
        run = [c for c in self.optimize if c.split()[4].startswith("--")][0]
        self.assertIn("--dataset", run)
        self.assertIn("--evaluator", run)
        self.assertIn("--optimize-model gpt-5.1", run)
        self.assertIn("--eval-model gpt-5.1", run)
        self.assertLessEqual(int(re.search(r"--max-candidates (\d+)", run).group(1)), 2)
        self.assertIn("--no-prompt", run)

    def test_does_not_teach_the_legacy_eval_yaml(self):
        for command in self.optimize:
            self.assertNotRegex(command, r"--config\s+\S*eval\.yaml")
        self.assertIn("rejects the legacy agent `eval.yaml`", self.text)

    def test_every_shell_has_both_variants_for_the_init_step(self):
        langs = [lang for lang, body in fenced_blocks(self.text) if "azd ai agent init" in body]
        self.assertEqual(sorted(langs), ["bash", "powershell"])

    def test_states_preview_and_links_neighbours(self):
        self.assertIn("(preview)", self.text.splitlines()[0])
        self.assertIn("**Preview.**", self.text)
        self.assertIn("What is validated", self.text)
        self.assertIn("../lesson-3-agent-evals/README.md", self.text)
        self.assertIn("../lesson-12-production-monitoring/README.md", self.text)
        self.assertIn("https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview", self.text)

    def test_local_links_use_relative_paths(self):
        for target in re.findall(r"\]\((\.\./[^)#]+)", self.text):
            if "lesson-12" in target:  # written by a sibling lesson
                continue
            self.assertTrue((LESSON / target).resolve().exists(), target)


class BaselineTests(unittest.TestCase):
    def test_metadata_points_at_existing_files(self):
        meta = yaml.safe_load((BASELINE / "metadata.yaml").read_text(encoding="utf-8"))
        self.assertEqual(meta["model"], "gpt-5.1")
        self.assertTrue((BASELINE / meta["instruction_file"]).is_file())
        self.assertTrue((BASELINE / meta["tool_file"]).is_file(), "tool_file must be set to activate tool optimization")

    def test_instructions_are_not_empty(self):
        self.assertTrue((BASELINE / "instructions.md").read_text(encoding="utf-8").strip())

    def test_tools_json_is_openai_function_format(self):
        tools = json.loads((BASELINE / "tools.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(tools), 1)
        for tool in tools:
            self.assertEqual(tool["type"], "function")
            fn = tool["function"]
            self.assertTrue(fn["name"] and fn["description"])
            self.assertEqual(fn["parameters"]["type"], "object")
            for required in fn["parameters"].get("required", []):
                self.assertIn(required, fn["parameters"]["properties"])

    def test_tools_json_matches_the_python_tools(self):
        tree = ast.parse((AGENT / "onboarding_tools.py").read_text(encoding="utf-8"))
        code = {}
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and any("tool" in ast.unparse(d) for d in node.decorator_list):
                code[node.name] = (ast.get_docstring(node), [a.arg for a in node.args.args])
        declared = {t["function"]["name"]: t["function"] for t in json.loads((BASELINE / "tools.json").read_text(encoding="utf-8"))}
        self.assertEqual(set(code), set(declared))
        for name, (doc, params) in code.items():
            self.assertEqual(doc, declared[name]["description"], name)
            self.assertEqual(params, list(declared[name]["parameters"]["properties"]), name)

    def test_main_uses_load_config_and_tools_are_read_only(self):
        main = (AGENT / "main.py").read_text(encoding="utf-8")
        self.assertIn("from azure.ai.agentserver.optimization import load_config", main)
        self.assertIn("compose_instructions()", main)
        self.assertIn("apply_tool_descriptions", main)
        tools = (AGENT / "onboarding_tools.py").read_text(encoding="utf-8")
        for forbidden in ("requests.", "httpx", "open(", "os.remove", "subprocess"):
            self.assertNotIn(forbidden, tools)


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = AGENT / "data" / "onboarding-eval.jsonl"
        cls.rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def test_is_tiny(self):
        self.assertTrue(3 <= len(self.rows) <= 8)

    def test_rows_follow_the_task_schema(self):
        names = [r["name"] for r in self.rows]
        self.assertEqual(len(names), len(set(names)), "task names must be unique")
        for row in self.rows:
            self.assertEqual(set(row) - {"ground_truth"}, {"name", "query", "criteria"})
            self.assertTrue(row["query"].strip())
            self.assertTrue(row["criteria"])
            criterion_names = [c["name"] for c in row["criteria"]]
            self.assertEqual(len(criterion_names), len(set(criterion_names)))
            for criterion in row["criteria"]:
                self.assertEqual(set(criterion), {"name", "instruction"})
                self.assertRegex(criterion["instruction"], r"\b(must|should)\b")

    def test_covers_edge_cases(self):
        names = " ".join(r["name"] for r in self.rows)
        self.assertIn("out_of_scope", names)
        self.assertIn("unknown", names)


class ManifestTests(unittest.TestCase):
    def test_azure_yaml_is_a_hosted_responses_agent(self):
        doc = yaml.safe_load((AGENT / "azure.yaml").read_text(encoding="utf-8"))
        service = next(s for s in doc["services"].values() if s["host"] == "azure.ai.agent")
        self.assertEqual(service["kind"], "hosted")
        self.assertEqual([p["protocol"] for p in service["protocols"]], ["responses"])
        self.assertTrue((AGENT / service["codeConfiguration"]["entryPoint"]).is_file())

    def test_deploy_zip_keeps_the_baseline_and_drops_local_state(self):
        ignore = (AGENT / ".agentignore").read_text(encoding="utf-8").splitlines()
        self.assertNotIn(".agent_configs/", ignore)
        self.assertIn(".env", ignore)
        self.assertIn(".azure/", ignore)

    def test_requirements_pin_the_optimization_package(self):
        reqs = (AGENT / "requirements.txt").read_text(encoding="utf-8")
        self.assertRegex(reqs, r"azure-ai-agentserver-optimization==\S+")

    def test_no_identifiers_or_secrets_are_committed(self):
        guid = re.compile(r"(?!0{8}-0{4}-0{4}-0{4}-0{12})[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
        host = re.compile(r"https?://([a-z0-9-]+)\.(?:services\.ai|openai|cognitiveservices)\.azure\.com", re.I)
        secret = re.compile(r"(?:key|secret|password|token)\s*[:=]\s*[\"'][A-Za-z0-9+/_\-]{20,}[\"']", re.I)
        files = [p for p in LESSON.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"]
        self.assertTrue(files)
        for path in files:
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(LESSON)
            self.assertIsNone(guid.search(text), f"{rel}: GUID")
            for match in host.finditer(text):
                self.assertIn(match.group(1), {"account", "<account>"}, f"{rel}: hostname")
            self.assertIsNone(secret.search(text), f"{rel}: secret")


if __name__ == "__main__":
    unittest.main()
