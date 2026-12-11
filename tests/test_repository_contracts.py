"""Offline repository contract tests (no Azure access, credentials or network).

They guard what ``py_compile`` and ``azd ai agent doctor --local-only`` cannot see:

* every azd definition points at files that exist and only reads documented variables;
* the CI workflow actually runs every test suite in the repository;
* sources keep to the course policy: no retired models, legacy clients or live identifiers.

Failure messages name the file and the rule, never the text that matched, so a leaked value is
not copied into CI logs.
"""

import functools
import os
import re
import unittest
from pathlib import Path, PurePosixPath

import yaml

ROOT = Path(__file__).resolve().parents[1]
THIS_FILE = Path(__file__).resolve()
SKIPPED_DIRECTORIES = {
    ".git", ".venv", "venv", "node_modules", ".azure", ".foundry",
    "translations", "translated_images", "__pycache__", "dist",
}
SKIPPED_FILES = {"package-lock.json"}
TEXT_SUFFIXES = {
    ".py", ".md", ".yaml", ".yml", ".json", ".toml", ".txt", ".bicep", ".bicepparam", ".sh",
    ".ps1", ".ts", ".tsx", ".js", ".jsx", ".html", ".css", ".example", ".cfg", ".ini",
}
TEXT_NAMES = {"Dockerfile", ".dockerignore", ".gitignore", ".agentignore"}

# Documents that explain what not to use, so they name the retired items on purpose.
POLICY_DOCUMENTS = {"README.md", "AGENTS.md", "CHANGELOG.md", "MIGRATION-GUIDE.md", "SUPPORT.md"}

AGENT_KINDS = {"hosted", "prompt", "voice", "prompt-voice"}
VARIABLE_REFERENCE = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)")

POLICY_RULES = {
    "retired model": re.compile(r"\bgpt-(?:4|3\.5|35)", re.IGNORECASE),
    "legacy client": re.compile(r"\b(?:AzureAIClient|AzureAIAgentClient|AzureOpenAIChatClient)\b"),
    "GitHub Models endpoint": re.compile(r"models\.github\.ai|models\.inference\.ai\.azure\.com", re.IGNORECASE),
    "old product name": re.compile(r"Azure AI Foundry", re.IGNORECASE),
}

GUID = r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
NOT_ALL_ZEROS = r"(?!0{8}-0{4}-0{4}-0{4}-0{12})"
SERVICE_HOST = re.compile(
    r"https?://([a-z0-9][a-z0-9-]*)\.(?:services\.ai\.azure\.com|openai\.azure\.com|"
    r"cognitiveservices\.azure\.com|search\.windows\.net|blob\.core\.windows\.net|vault\.azure\.net|"
    r"azurecr\.io|applicationinsights\.azure\.com|azure-api\.net)",
    re.IGNORECASE,
)
PLACEHOLDER_WORDS = ("example", "offline", "contoso", "your-", "sample", "placeholder", "fixture")
SECRET_LITERAL = (
    r"(?:password|passwd|secret|api[_-]?key|access[_-]?key)[\"']?\s*[:=]\s*[\"']"
    r"(?![^\"']*(?:your|example|placeholder|change|test|dummy|fake|redact|xxxx|<|\$|\{))"
    r"[A-Za-z0-9+/_\-]{16,}[\"']"
)
IDENTIFIER_RULES = {
    "subscription resource id": re.compile(rf"/subscriptions/{NOT_ALL_ZEROS}{GUID}", re.IGNORECASE),
    "tenant, subscription or client id": re.compile(
        rf"(?:tenant|subscription|client)[_-]?id[\"']?\s*[:=]\s*[\"']?{NOT_ALL_ZEROS}{GUID}", re.IGNORECASE
    ),
    "access key or token": re.compile(
        r"(?:AccountKey|SharedAccessKey)=[A-Za-z0-9+/=]{16,}"
        rf"|InstrumentationKey={NOT_ALL_ZEROS}{GUID}"
        r"|\bsk-[A-Za-z0-9]{32,}|\bsk-proj-[A-Za-z0-9_-]{40,}"
        r"|\bgh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,}"
        r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
        r"|\beyJ[A-Za-z0-9_-]{15,}\.eyJ[A-Za-z0-9_-]{15,}\."
        r"|[?&]sig=[A-Za-z0-9%]{30,}"
        r"|Bearer\s+[A-Za-z0-9._~+/-]{30,}"
    ),
    "hard-coded credential": re.compile(SECRET_LITERAL, re.IGNORECASE),
}


def relative(path):
    return path.relative_to(ROOT).as_posix()


def walk():
    for current, directories, files in os.walk(ROOT):
        directories[:] = sorted(d for d in directories if d not in SKIPPED_DIRECTORIES)
        for name in sorted(files):
            yield Path(current) / name


@functools.lru_cache(maxsize=1)
def text_sources():
    sources = []
    for path in walk():
        if path.name in SKIPPED_FILES or not (path.suffix in TEXT_SUFFIXES or path.name in TEXT_NAMES):
            continue
        if path.stat().st_size > 1_000_000:
            continue
        try:
            sources.append((path, path.read_text(encoding="utf-8").splitlines()))
        except UnicodeDecodeError:
            continue
    return tuple(sources)


def explains_policy(path):
    parts = path.relative_to(ROOT).parts
    return (
        (len(parts) == 1 and parts[0] in POLICY_DOCUMENTS)
        or parts[:2] == (".github", "skills")
        or "tests" in parts
    )


def identifier_findings(line):
    """Return the rule names a line breaks (never the matched text)."""
    findings = [name for name, pattern in IDENTIFIER_RULES.items() if pattern.search(line)]
    for match in SERVICE_HOST.finditer(line):
        if not any(word in match.group(1).lower() for word in PLACEHOLDER_WORDS):
            findings.append("live service endpoint")
    return findings


def documentation_for(directory):
    """README and .env.example text from a folder and every parent up to the repository root."""
    chunks = []
    for folder in (directory, *directory.parents):
        for name in ("README.md", ".env.example"):
            candidate = folder / name
            if candidate.is_file():
                chunks.append(candidate.read_text(encoding="utf-8"))
        if folder == ROOT:
            break
    return "\n".join(chunks)


class AzdDefinitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifests = sorted(path for path in walk() if path.name == "azure.yaml")

    def test_discovery_finds_the_known_definitions(self):
        found = {relative(path.parent) for path in self.manifests}
        self.assertLessEqual(
            {
                "lesson-4-agentdeployment/hosted-agent",
                "lesson-2-agent-development/saved-agents/managed-harness",
                "lesson-8-hosted-agents-on-aks",
            },
            found,
        )

    def test_agent_services_point_at_files_that_exist(self):
        for manifest in self.manifests:
            with self.subTest(manifest=relative(manifest)):
                document = yaml.safe_load(manifest.read_text(encoding="utf-8"))
                self.assertIsInstance(document, dict)
                self.assertTrue(document.get("name"), "missing name")
                services = document.get("services")
                self.assertTrue(services, "no services")
                for key, service in services.items():
                    for dependency in service.get("uses") or []:
                        self.assertIn(dependency, services, f"{key} uses an undefined service")
                    if service.get("host") != "azure.ai.agent":
                        continue
                    project = (manifest.parent / service.get("project", ".")).resolve()
                    self.assertTrue(
                        project.is_dir() and project.is_relative_to(manifest.parent.resolve()),
                        f"{key}: project folder is missing or outside the sample",
                    )
                    self.assertIn(service.get("kind"), AGENT_KINDS, f"{key}: unknown agent kind")
                    if service["kind"] != "hosted":
                        continue
                    self.assertTrue(service.get("protocols"), f"{key}: no protocols")
                    code = service.get("codeConfiguration")
                    if code:
                        self.assertTrue((project / code["entryPoint"]).is_file(), f"{key}: entry point is missing")
                        if str(code.get("runtime", "")).startswith("python"):
                            self.assertTrue((project / "requirements.txt").is_file(), f"{key}: requirements.txt is missing")
                    elif "image" not in service:
                        dockerfile = (service.get("docker") or {}).get("path", "Dockerfile")
                        self.assertTrue((project / dockerfile).is_file(), f"{key}: Dockerfile is missing")

    def test_every_variable_a_definition_reads_is_documented(self):
        for manifest in self.manifests:
            with self.subTest(manifest=relative(manifest)):
                referenced = set(VARIABLE_REFERENCE.findall(manifest.read_text(encoding="utf-8")))
                documentation = documentation_for(manifest.parent)
                self.assertEqual(
                    [],
                    sorted(name for name in referenced if name not in documentation),
                    "document these variables in the lesson README or .env.example",
                )


class ContinuousIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow_path = None
        for path in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
            document = yaml.safe_load(path.read_text(encoding="utf-8"))
            if "python-samples" in (document.get("jobs") or {}):
                cls.workflow_path = path
                cls.workflow = document
        assert cls.workflow_path is not None, "no workflow defines the python-samples job"

    def test_every_test_suite_runs_in_the_python_matrix(self):
        matrix = self.workflow["jobs"]["python-samples"]["strategy"]["matrix"]["include"]
        configured = {PurePosixPath(entry["directory"]).as_posix() for entry in matrix}
        on_disk = {
            relative(path.parent.parent)
            for path in walk()
            if path.parent.name == "tests" and path.name.startswith("test_") and path.suffix == ".py"
        }
        self.assertEqual([], sorted(on_disk - configured), "add these suites to the python-samples matrix")
        for directory in configured:
            self.assertTrue((ROOT / directory / "requirements.txt").is_file(), f"{directory}: requirements.txt")

    def test_smoke_test_targets_the_hosted_sample(self):
        manifest = yaml.safe_load(
            (ROOT / "lesson-4-agentdeployment/hosted-agent/azure.yaml").read_text(encoding="utf-8")
        )
        agent = next(s["name"] for s in manifest["services"].values() if s.get("kind") == "hosted")
        text = self.workflow_path.read_text(encoding="utf-8")
        self.assertIn(f"'{agent}'", text)
        tests_file = re.search(r"tests_file:\s*(\S+)", text)
        self.assertIsNotNone(tests_file, "the smoke test lost its tests_file")
        self.assertTrue((ROOT / tests_file.group(1)).is_file())

    def test_devcontainer_python_matches_the_course_matrix(self):
        dockerfile = (ROOT / ".devcontainer" / "Dockerfile").read_text(encoding="utf-8")
        image = re.search(
            r"^FROM mcr\.microsoft\.com/devcontainers/python:(?:\d+-)?(\d+\.\d+)-",
            dockerfile, re.MULTILINE,
        )
        self.assertIsNotNone(image, "cannot determine the dev container's Python version")
        matrix = self.workflow["jobs"]["python-samples"]["strategy"]["matrix"]["include"]
        course = next(entry for entry in matrix if entry["component"] == "course")
        self.assertEqual(
            image.group(1), course["python"],
            "change the dev container's Python version and the course CI matrix together",
        )


class SourcePolicyTests(unittest.TestCase):
    def test_sources_keep_to_the_course_policy(self):
        offences = [
            f"{relative(path)}:{number}: {rule}"
            for path, lines in text_sources()
            if not explains_policy(path)
            for number, line in enumerate(lines, 1)
            for rule, pattern in POLICY_RULES.items()
            if pattern.search(line)
        ]
        self.assertEqual([], offences)

    def test_sources_contain_no_live_identifiers_or_secrets(self):
        offences = [
            f"{relative(path)}:{number}: {rule}"
            for path, lines in text_sources()
            if path != THIS_FILE and "tests" not in path.relative_to(ROOT).parts
            for number, line in enumerate(lines, 1)
            for rule in identifier_findings(line)
        ]
        self.assertEqual([], offences)

    def test_identifier_detectors_flag_real_looking_values_and_ignore_placeholders(self):
        guid = "12345678-1234-1234-1234-123456789abc"
        flagged = {
            "subscription resource id": f"/subscriptions/{guid}/resourceGroups/rg",
            "tenant, subscription or client id": f'tenant_id = "{guid}"',
            "live service endpoint": "https://acme-prod.services.ai.azure.com/api/projects/p",
            "access key or token": "token " + "ghp_" + "a" * 36,
            "hard-coded credential": 'api_key = "' + "k" * 24 + '"',
        }
        for rule, line in flagged.items():
            with self.subTest(rule=rule):
                self.assertIn(rule, identifier_findings(line))
        ignored = [
            "https://<account>.services.ai.azure.com/api/projects/<project>",
            "https://offline.invalid/api/projects/sample",
            "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/offline",
            "AZURE_TENANT_ID=<tenant-id>",
            'api_key="test-only"',
            "InstrumentationKey=00000000-0000-0000-0000-000000000000",
        ]
        for line in ignored:
            with self.subTest(placeholder=line):
                self.assertEqual([], identifier_findings(line))


if __name__ == "__main__":
    unittest.main()
