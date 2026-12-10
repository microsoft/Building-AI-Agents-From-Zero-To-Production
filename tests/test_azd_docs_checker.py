"""Offline tests for the documentation checker in .github/scripts/check_azd_docs.py.

The checker normally asks the installed azd for its help text. These tests give it trimmed copies of
real help output instead, in both layouts azd prints (core commands and extension commands).
"""

import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / ".github" / "scripts" / "check_azd_docs.py"
spec = importlib.util.spec_from_file_location("check_azd_docs", SCRIPT)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)

ROOT_HELP = """
Usage
  azd [command]

Commands
  Getting started
    init      \t: Initialize a new application.
    up        \t: Provision and deploy your project to Azure with a single command.

  Beta commands
    extension \t: Manage azd extensions.

  Enabled extensions commands 
    ai        \t: Commands for the ai extension namespace.

Flags
    -C, --cwd string         \t: Sets the current working directory.
    -e, --environment string \t: The name of the environment to use.
"""
AI_HELP = """
Usage
  azd ai [command]

Available Commands
  agent     \t: Ship prompt, hosted, and voice agents with Microsoft Foundry from your terminal.
  eval      \t: Define and run Foundry evaluations from your terminal. (Beta)
"""
MISSING_EXTENSION_HELP = """Command 'ai eval' isn't available. Install the required extension to use this command.

Extension required: Foundry evaluations (Beta)
  ID:           azure.ai.evaluations
"""
AGENT_HELP = """Ship prompt, hosted, and voice agents.

Usage:
  azd ai agent [command]

Available Commands:
  init        Initialize a new AI agent project.
  invoke      Send a message to your prompt or hosted agent.
  sessions    Manage sessions for a hosted agent endpoint.

Flags:
  -h, --help   help for agent
"""
INIT_HELP = """Usage:
  azd ai agent init [flags]

Flags:
      --deploy-mode string   Deployment mode.
  -t, --template string      Adopt an azure.yaml.
  -h, --help                 help for init

Global Flags:
  -C, --cwd string           Sets the current working directory.
  -e, --environment string   The name of the environment to use.
      --no-prompt            Runs without prompts.
"""
INVOKE_HELP = """Send a message to your prompt or hosted agent.

Usage:
  azd ai agent invoke [name] [message] [flags]

Flags:
      --new-session   Force a new session.
  -h, --help          help for invoke
"""
SESSIONS_HELP = """Usage:
  azd ai agent sessions [command]

Available Commands:
  create      Create a session.
  list        List sessions.
"""
LIST_HELP = """Usage:
  azd ai agent sessions list [flags]

Flags:
      --agent-name string   Select an agent.
"""
EXTENSION_HELP = """
Usage
  azd extension [command]

Available Commands
  install   \t: Installs specified extensions.
"""
INSTALL_HELP = """
Usage
  azd extension install <extension-id> [flags]

Flags
        --source string \t: The extension source to use for installs
        --version string\t: The version of the extension to install
"""

HELP = {
    (): ROOT_HELP,
    ("ai",): AI_HELP,
    ("ai", "agent"): AGENT_HELP,
    ("ai", "agent", "init"): INIT_HELP,
    ("ai", "agent", "invoke"): INVOKE_HELP,
    ("ai", "agent", "sessions"): SESSIONS_HELP,
    ("ai", "agent", "sessions", "list"): LIST_HELP,
    ("ai", "eval"): MISSING_EXTENSION_HELP,
    ("extension",): EXTENSION_HELP,
    ("extension", "install"): INSTALL_HELP,
}


def problems_for(command):
    # A KeyError here means the resolver asked for help it should not have needed.
    return checker.Checker(lambda path: HELP[tuple(path)]).check(checker.tokenize(command))


class ExtractionTests(unittest.TestCase):
    def test_finds_commands_in_code_blocks_and_inline_code_but_honors_the_skip_marker(self):
        text = "\n".join([
            "Run `azd up` to deploy.",                         # 1 inline
            "```bash",                                         # 2
            "azd ai agent init --template ./azure.yaml \\",    # 3 starts a continued command
            "  --deploy-mode code",                            # 4
            "echo not azd",                                    # 5
            "```",                                             # 6
            "```powershell",                                   # 7
            "PS> azd env set NAME value",                      # 8 prompt prefix
            "```",                                             # 9
            "<!-- docs-check: skip -->",                       # 10
            "```bash",                                         # 11
            "azd ai agent init --manifest old.yaml",           # 12 deliberately skipped
            "```",                                             # 13
            "Retired: `azd old command` docs-check: skip",     # 14 skipped inline
        ])
        self.assertEqual(
            [
                (1, "azd up"),
                (3, "azd ai agent init --template ./azure.yaml --deploy-mode code"),
                (8, "azd env set NAME value"),
            ],
            list(checker.azd_commands(text)),
        )

    def test_tokenizing_stops_at_shell_operators_and_drops_the_executable(self):
        self.assertEqual(
            ["ai", "agent", "show", "--output", "json"],
            checker.tokenize("azd ai agent show --output json | python -c 'print(1)'"),
        )
        self.assertEqual(["up"], checker.tokenize("azd up && echo done"))


class WorkflowExtractionTests(unittest.TestCase):
    def test_reads_commands_from_run_blocks_and_inline_run_values(self):
        text = "\n".join([
            "jobs:",
            "  deploy:",
            "    steps:",
            "      - run: azd deploy --no-prompt",
            "      - name: cleanup",
            "        run: |",
            "          if ! azd ai agent delete \"$SERVICE\" --force \\",
            "            --no-prompt); then",
            "            echo \"azd exit code was nonzero\"",
            "          fi",
            "          # azd old command",
        ])
        self.assertEqual(
            [
                (4, "azd deploy --no-prompt"),
                (7, "azd ai agent delete '$SERVICE' --force --no-prompt"),
            ],
            list(checker.workflow_azd_commands(text)),
        )

    def test_does_not_treat_echo_or_comments_as_commands(self):
        text = "\n".join([
            "steps:",
            "  - run: |",
            "      echo \"azd deploy --force\"",
            "      jq -r '\"azd exit code: \\(.gate.exit_code)\"' result.json",
            "      # azd ai eval delete old",
        ])
        self.assertEqual([], list(checker.workflow_azd_commands(text)))


class ResolutionTests(unittest.TestCase):
    def test_valid_commands_pass(self):
        for command in (
            "azd ai agent init --template ./azure.yaml --deploy-mode code -e dev",
            'azd ai agent invoke --new-session "Say hello"',
            "azd ai agent sessions list --agent-name demo",
            "azd extension install microsoft.foundry --source azd",
            "azd ai agent <command>",
        ):
            with self.subTest(command=command):
                self.assertEqual([], problems_for(command))

    def test_aliases_resolve_to_the_canonical_command(self):
        self.assertEqual([], problems_for("azd ext install microsoft.foundry --version 1.0.0"))
        self.assertEqual(["azd extension install: unknown flag --nonsense"], problems_for("azd ext install x --nonsense"))

    def test_unknown_flags_are_reported_including_short_flags(self):
        self.assertEqual(
            ["azd ai agent init: unknown flag --manifest"],
            problems_for("azd ai agent init --manifest old.yaml"),
        )
        self.assertEqual(["azd ai agent init: unknown flag -z"], problems_for("azd ai agent init -z"))

    def test_unknown_subcommands_are_reported(self):
        self.assertEqual(
            ["azd ai agent sessions: no subcommand 'remove'"],
            problems_for("azd ai agent sessions remove abc123"),
        )
        self.assertEqual(["azd ai: no subcommand 'agnet'"], problems_for("azd ai agnet init"))

    def test_arguments_after_a_command_without_subcommands_are_not_treated_as_subcommands(self):
        self.assertEqual([], problems_for('azd ai agent invoke "Where are you running?"'))

    def test_a_missing_extension_is_reported_instead_of_hiding_the_command(self):
        self.assertEqual(
            ["azd ai eval: the extension is not installed; add it to .github/azd-extensions.txt"],
            problems_for("azd ai eval run"),
        )

    def test_help_text_parsers_read_both_layouts(self):
        self.assertEqual(["init", "up", "extension", "ai"], checker.parse_subcommands(ROOT_HELP))
        self.assertEqual(["init", "invoke", "sessions"], checker.parse_subcommands(AGENT_HELP))
        self.assertEqual(
            ({"deploy-mode", "template", "help", "cwd", "environment", "no-prompt"}, {"t", "h", "C", "e"}),
            checker.parse_flags(INIT_HELP),
        )


if __name__ == "__main__":
    unittest.main()
