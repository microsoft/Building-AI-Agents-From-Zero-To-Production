"""Offline tests for lesson 14 (long-term memory and reusable skills, preview). No network needed."""

import importlib
import re
import unittest
import zipfile
import io
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "lesson-14-memory-and-skills"
README = (LESSON / "README.md").read_text(encoding="utf-8")
skills = importlib.import_module("lesson-14-memory-and-skills.manage_skill")
memory = importlib.import_module("lesson-14-memory-and-skills.memory_agent")

GUID = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)
FORBIDDEN = ["gpt-4o", "gpt-4.1", "AzureAIClient", "AzureAIAgentClient", "AzureOpenAIChatClient",
             "Azure AI Foundry", "models.github.ai"]


def steps(version):
    text = (LESSON / "skills" / "dev-onboarding" / version / "SKILL.md").read_text(encoding="utf-8")
    return len(re.findall(r"^\d+\. ", text, re.M))


class SkillFolders(unittest.TestCase):
    def test_versions_parse_and_grow(self):
        for version in ("v1", "v2"):
            text = (LESSON / "skills" / "dev-onboarding" / version / "SKILL.md").read_text(encoding="utf-8")
            meta = skills.parse_skill_md(text)
            self.assertEqual(meta["name"], "dev-onboarding")
        self.assertGreater(steps("v2"), steps("v1"))

    def test_course_skill_front_matter(self):
        text = (ROOT / ".github" / "skills" / "agent-memory-skills" / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(skills.parse_skill_md(text)["name"], "agent-memory-skills")


class SkillHelpers(unittest.TestCase):
    def test_parse_errors(self):
        for bad in ("no front matter", "---\nname: x\n---\nbody", "---\nname: 'x'\ndescription: d\n---\nb",
                    "---\nname: x\ndescription: d\n---\n"):
            with self.assertRaises(ValueError):
                skills.parse_skill_md(bad)

    def test_name_validation(self):
        self.assertEqual(skills.validate_skill_name("ok-name1"), "ok-name1")
        for bad in ("Bad", "-x", "x-", "a--b", "a" * 65, ""):
            with self.assertRaises(ValueError):
                skills.validate_skill_name(bad)

    def test_package_skill(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "SKILL.md").write_text("---\nname: demo\ndescription: d\n---\nSteps\n", encoding="utf-8")
            data = skills.package_skill(folder, "demo")
            self.assertIn("SKILL.md", zipfile.ZipFile(io.BytesIO(data)).namelist())
            with self.assertRaises(ValueError):
                skills.package_skill(folder, "other")
            with self.assertRaises(ValueError):
                skills.package_skill(folder / "missing", "demo")

    def test_parser_commands(self):
        parser = skills.build_parser()
        self.assertEqual(parser.parse_args(["default", "n", "2"]).version, "2")
        with self.assertRaises(SystemExit):
            parser.parse_args(["nope"])


class MemoryHelpers(unittest.TestCase):
    def test_headers(self):
        self.assertEqual(memory.memory_headers("alice"), {"x-memory-user-id": "alice"})
        with self.assertRaises(ValueError):
            memory.memory_headers("")

    def test_tool_scope(self):
        tool = memory.build_memory_tool("store", 1)
        self.assertEqual(tool.scope, "{{$userId}}")
        self.assertEqual(tool.memory_store_name, "store")

    def test_missing_env(self):
        with patch.dict("os.environ", {}, clear=True), self.assertRaises(SystemExit):
            memory.require_env("MEMORY_STORE_NAME")


class ReadmeContract(unittest.TestCase):
    def test_azd_commands_use_singular_group(self):
        self.assertNotIn("azd ai skills", README)
        for sub in ("create", "update", "list", "show", "download", "delete"):
            self.assertIn(f"azd ai skill {sub}", README)
        for flag in ("--file", "--no-prompt", "--set-default-version", "--version", "--output-dir", "--force"):
            self.assertIn(flag, README)

    def test_both_shells_and_cleanup_last(self):
        langs = re.findall(r"```(\w+)\n", README)
        self.assertIn("powershell", langs)
        self.assertIn("bash", langs)
        self.assertIn("## What is validated", README)
        self.assertLess(README.index("python memory_agent.py setup"), README.index("## 4. Clean up"))

    def test_preview_and_links(self):
        self.assertIn("(preview)", README.splitlines()[0])
        for target in ("lesson-5-hosted-agents-production", "lesson-6-toolbox"):
            self.assertIn(target, README)


class Hygiene(unittest.TestCase):
    def test_no_secrets_ids_or_retired_terms(self):
        files = [p for p in LESSON.rglob("*") if p.is_file() and p.suffix in {".py", ".md", ".example"}]
        files.append(ROOT / ".github" / "skills" / "agent-memory-skills" / "SKILL.md")
        for path in files:
            text = path.read_text(encoding="utf-8")
            self.assertFalse([g for g in GUID.findall(text) if set(g) - set("0-")], f"{path.name}: GUID")
            for term in FORBIDDEN:
                self.assertNotIn(term, text, f"{path.name}: forbidden term")
            self.assertIsNone(re.search(r"https://(?!<)[\w-]+\.(services\.ai|openai)\.azure\.com", text), path.name)


if __name__ == "__main__":
    unittest.main()
