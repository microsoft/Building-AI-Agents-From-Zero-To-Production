#!/usr/bin/env python3
"""Check azd commands in course Markdown and GitHub Actions run blocks against the installed CLI.

The Foundry azd extensions change quickly (for example ``--manifest`` became ``--template``), so a lesson
can silently teach a flag that no longer exists. This script reads Markdown sources and GitHub Actions
workflow ``run`` blocks, resolves each command against ``azd ... --help`` and reports unknown
subcommands and flags. It needs no Azure sign-in and makes no network calls beyond azd itself.

Mark a deliberate exception by putting ``docs-check: skip`` on the line before a code block, or on the
same line as an inline command. CHANGELOG.md and MIGRATION-GUIDE.md describe retired commands on
purpose and are not checked.
"""

from __future__ import annotations

import argparse
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

SKIPPED_DOCUMENTS = {"CHANGELOG.md", "MIGRATION-GUIDE.md"}
SKIP_MARKER = "docs-check: skip"
ALIASES = {"ext": "extension"}
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
PROMPT = re.compile(r"^(?:\$|>|PS>|PS [^>]*>)\s+")
NAME = re.compile(r"[a-z][a-z0-9-]*")
SHELL_BREAKS = {"|", "||", "&&", ";", ">", ">>", "2>&1", "<"}
COMMAND_HEADER = re.compile(r"^(?:Available Commands|Commands):?\s*$")
SECTION_HEADER = re.compile(r"^[A-Z][A-Za-z &/-]{1,40}:?\s*$")
COMMAND_LINE = re.compile(r"^\s{2,6}([a-z][a-z0-9-]*)(?:\s+|\t)(?::\s*)?\S")
LONG_FLAG = re.compile(r"^\s+(?:-[A-Za-z],\s+)?--([a-z][a-z0-9-]*)")
SHORT_FLAG = re.compile(r"^\s+-([A-Za-z])(?:,|\s)")
MISSING_EXTENSION = "isn't available. Install the required extension"


def parse_subcommands(help_text):
    names, in_block = [], False
    for line in help_text.splitlines():
        if COMMAND_HEADER.match(line):
            in_block = True
        elif in_block and SECTION_HEADER.match(line):
            in_block = False
        elif in_block and (match := COMMAND_LINE.match(line)):
            names.append(match.group(1))
    return names


def parse_flags(help_text):
    longs, shorts = set(), set()
    for line in help_text.splitlines():
        if match := LONG_FLAG.match(line):
            longs.add(match.group(1))
        if match := SHORT_FLAG.match(line):
            shorts.add(match.group(1))
    return longs, shorts


def azd_commands(text):
    """Yield (line number, command text) for azd commands in code blocks and inline code."""
    lines = text.splitlines()
    fence, skipping, index = None, False, 0
    while index < len(lines):
        raw = lines[index]
        marker = FENCE.match(raw)
        if marker:
            if fence is None:
                fence = marker.group(1)[0]
                previous = next((line for line in reversed(lines[:index]) if line.strip()), "")
                skipping = SKIP_MARKER in previous
            elif marker.group(1)[0] == fence:
                fence, skipping = None, False
            index += 1
            continue
        if fence is not None:
            command = PROMPT.sub("", raw.strip())
            if not skipping and re.match(r"azd(\s|$)", command):
                start = index
                while command.endswith(("\\", "`")) and index + 1 < len(lines):
                    command = command[:-1].rstrip() + " " + lines[index + 1].strip()
                    index += 1
                yield start + 1, command
        elif SKIP_MARKER not in raw:
            for span in re.findall(r"`([^`\n]+)`", raw):
                if re.match(r"azd\s+\S", span.strip()):
                    yield index + 1, span.strip()
        index += 1


def workflow_azd_commands(text):
    """Yield azd commands from GitHub Actions YAML ``run`` scalars."""
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        raw = lines[index]
        match = re.match(r"^(\s*)(?:-\s*)?run\s*:\s*(.*)$", raw)
        if not match:
            index += 1
            continue

        base_indent = len(match.group(1))
        value = match.group(2).strip()
        if value in {"|", "|-", "|+", ">", ">-", ">+"}:
            index += 1
            while index < len(lines):
                current = lines[index]
                if current.strip() and len(current) - len(current.lstrip()) <= base_indent:
                    break
                command_line = current.strip()
                start = index
                while command_line.rstrip().endswith("\\") and index + 1 < len(lines):
                    command_line = command_line.rstrip()[:-1].rstrip() + " " + lines[index + 1].strip()
                    index += 1
                command = _workflow_azd_command(command_line)
                if command:
                    yield start + 1, command
                index += 1
        else:
            command = _workflow_azd_command(value.strip("\"'"))
            if command:
                yield index + 1, command
            index += 1


def _workflow_azd_command(line):
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    line = re.split(r"\)\s*;\s*then\b|;\s*then\b", line, maxsplit=1)[0].rstrip()
    try:
        parts = shlex.split(line, comments=True)
    except ValueError:
        return None
    try:
        command_index = parts.index("azd")
    except ValueError:
        return None
    command = parts[command_index:]
    for index, token in enumerate(command):
        if token in SHELL_BREAKS:
            command = command[:index]
            break
    return shlex.join(command) if command else None


def tokenize(command):
    try:
        parts = shlex.split(command, comments=True, posix=True)
    except ValueError:
        parts = command.split()
    tokens = []
    for part in parts:
        if part in SHELL_BREAKS:
            break
        tokens.append(part)
    return tokens[1:] if tokens and tokens[0] == "azd" else tokens


def describe(path):
    return " ".join(["azd", *path])


class Checker:
    def __init__(self, help_for):
        self.help_for = help_for
        self.cache = {}
        self.commands_checked = 0
        self.distinct = set()

    def help(self, path):
        key = tuple(path)
        if key not in self.cache:
            self.cache[key] = self.help_for(list(path))
        return self.cache[key]

    def check(self, tokens):
        """Return the problems found in one command (an empty list when it is valid)."""
        path, index = [], 0
        while index < len(tokens):
            token = tokens[index]
            if token.startswith(("-", "<", "$", "[", "{", '"', "'")) or not NAME.fullmatch(token) or "..." in token:
                break
            help_text = self.help(path)
            if MISSING_EXTENSION in help_text:
                return [f"{describe(path)}: the extension is not installed; add it to .github/azd-extensions.txt"]
            subcommands = parse_subcommands(help_text)
            if not subcommands:
                break
            token = ALIASES.get(token, token) if not path else token
            if token not in subcommands:
                return [f"{describe(path)}: no subcommand '{token}'"]
            path.append(token)
            index += 1
        help_text = self.help(path)
        if MISSING_EXTENSION in help_text:
            return [f"{describe(path)}: the extension is not installed; add it to .github/azd-extensions.txt"]
        self.commands_checked += 1
        self.distinct.add(" ".join(path))
        longs, shorts = parse_flags(help_text)
        problems = []
        for token in tokens[index:]:
            if token == "--":
                break
            if token.startswith("--") and len(token) > 2:
                flag = token[2:].split("=", 1)[0]
                if flag not in longs:
                    problems.append(f"{describe(path)}: unknown flag --{flag}")
            elif re.fullmatch(r"-[A-Za-z]", token) and token[1:] not in shorts:
                problems.append(f"{describe(path)}: unknown flag {token}")
        return problems


def run_azd_help(path, azd="azd"):
    result = subprocess.run(
        [azd, *path, "--help"], capture_output=True, text=True, encoding="utf-8", errors="replace",
        stdin=subprocess.DEVNULL, timeout=120, check=False,
    )
    return (result.stdout or "") + (result.stderr or "")


def documents(root):
    listing = subprocess.run(
        [
            "git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--",
            "*.md", ".github/workflows/*.yml", ".github/workflows/*.yaml",
            "lesson-*/workflows/*.yml", "lesson-*/workflows/*.yaml",
            ":!translations", ":!translated_images",
        ],
        capture_output=True, text=True, encoding="utf-8", cwd=root, check=True,
    ).stdout
    names = (name for name in listing.split("\0") if name)
    return sorted(Path(root, name) for name in names if Path(name).name not in SKIPPED_DOCUMENTS)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".", help="repository root (default: current directory)")
    parser.add_argument("--azd", default="azd", help="azd executable")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    checker = Checker(lambda path: run_azd_help(path, args.azd))
    problems = []
    for document in documents(root):
        text = document.read_text(encoding="utf-8")
        commands = azd_commands(text) if document.suffix == ".md" else workflow_azd_commands(text)
        for number, command in commands:
            for problem in checker.check(tokenize(command)):
                problems.append(f"{document.relative_to(root).as_posix()}:{number}: {problem}")
    print(f"Checked {checker.commands_checked} documented azd commands ({len(checker.distinct)} distinct).")
    if checker.commands_checked == 0:
        print("No azd commands were found; the checker is not reading the documents.")
        return 1
    for problem in problems:
        print(f"::error::{problem}" if "GITHUB_ACTIONS" in os.environ else problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
