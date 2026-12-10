#!/usr/bin/env python3
"""Fail when a model the course names is retired, or retires soon, according to Microsoft Learn.

The lessons tell learners which models to deploy. Models retire on a published schedule, so this check
reads Learn's "Model retirement schedule", finds every model name used in the course sources and reports
the ones that are close to retirement: a warning inside 180 days, a failure inside 60 days or once retired.
Models the course forbids (see AGENTS.md) are ignored because they only appear as "do not use"
guidance. CHANGELOG.md and MIGRATION-GUIDE.md are history and are not scanned.

It makes one request to learn.microsoft.com, so CI runs it on the weekly schedule, not on pull requests.
"""

from __future__ import annotations

import argparse
import datetime
import os
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

SCHEDULE_URL = "https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule"
LIFECYCLES = {"GA", "Preview", "Deprecated", "Legacy", "Retired"}
SKIPPED_DIRECTORIES = {
    ".git", ".venv", "venv", "node_modules", ".azure", ".foundry",
    "translations", "translated_images", "__pycache__", "dist", "tests",
}
SKIPPED_DOCUMENTS = {"CHANGELOG.md", "MIGRATION-GUIDE.md"}
SOURCE_SUFFIXES = {".py", ".md", ".yaml", ".yml", ".json", ".toml", ".txt", ".bicep", ".bicepparam", ".example", ".ts", ".tsx"}
MODEL_TOKEN = re.compile(r"\b(?:gpt-[0-9][a-z0-9.\-]*|text-embedding-[a-z0-9\-]+)")
FORBIDDEN = re.compile(r"^gpt-(?:4|3\.5|35)")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class ScheduleParser(HTMLParser):
    """Collect table rows as lists of cell text, ignoring footnote markers in <sup>."""

    def __init__(self):
        super().__init__()
        self.rows, self._row, self._cell, self._sup = [], None, None, 0

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._row = []
        elif tag in {"td", "th"} and self._row is not None:
            self._cell = []
        elif tag == "sup":
            self._sup += 1

    def handle_endtag(self, tag):
        if tag == "sup":
            self._sup = max(0, self._sup - 1)
        elif tag in {"td", "th"} and self._row is not None and self._cell is not None:
            self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._cell is not None and not self._sup:
            self._cell.append(data)


def parse_schedule(html):
    """Return {model name (lower case): [(version, lifecycle, retirement date or None), ...]}."""
    parser = ScheduleParser()
    parser.feed(html)
    schedule = {}
    for row in parser.rows:
        if len(row) < 4 or row[2] not in LIFECYCLES:
            continue
        retires = datetime.date.fromisoformat(row[3]) if DATE.match(row[3]) else None
        schedule.setdefault(row[0].lower(), []).append((row[1], row[2], retires))
    return schedule


def course_models(root):
    """Return {model name: [relative paths that mention it]} for the course sources."""
    found = {}
    for current, directories, files in os.walk(root):
        directories[:] = sorted(d for d in directories if d not in SKIPPED_DIRECTORIES)
        for name in sorted(files):
            path = Path(current, name)
            if path.suffix not in SOURCE_SUFFIXES or (path.parent == Path(root) and name in SKIPPED_DOCUMENTS):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for token in MODEL_TOKEN.findall(text):
                model = token.rstrip(".-")
                if not FORBIDDEN.match(model):
                    found.setdefault(model, set()).add(path.relative_to(root).as_posix())
    return {model: sorted(paths) for model, paths in sorted(found.items())}


def assess(models, schedule, today, warn_days=180, fail_days=60):
    """Return (level, message) pairs, level being 'error' or 'warning', for models near retirement."""
    findings = []
    for model, paths in models.items():
        rows = schedule.get(model)
        if not rows:
            continue
        dated = [retires for _, _, retires in rows if retires]
        retired = all(lifecycle == "Retired" for _, lifecycle, _ in rows)
        used_in = ", ".join(paths[:3]) + (f" and {len(paths) - 3} more" if len(paths) > 3 else "")
        if retired or (dated and max(dated) < today):
            findings.append(("error", f"{model} is retired. Used in {used_in}"))
        elif dated:
            days = (max(dated) - today).days
            level = "error" if days <= fail_days else "warning" if days <= warn_days else None
            if level:
                findings.append((level, f"{model} retires on {max(dated)} ({days} days). Used in {used_in}"))
    return findings


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "course-validation/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8", "replace")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".", help="repository root (default: current directory)")
    parser.add_argument("--warn-days", type=int, default=180)
    parser.add_argument("--fail-days", type=int, default=60)
    parser.add_argument("--today", type=datetime.date.fromisoformat, default=None, help="override today's date (YYYY-MM-DD)")
    args = parser.parse_args(argv)
    schedule = parse_schedule(fetch(SCHEDULE_URL))
    if len(schedule) < 20:
        print(f"Only {len(schedule)} models were read from the retirement schedule; its layout may have changed.")
        return 1
    models = course_models(Path(args.root).resolve())
    findings = assess(models, schedule, args.today or datetime.date.today(), args.warn_days, args.fail_days)
    known = sorted(model for model in models if model in schedule)
    print(f"Course models found in the schedule: {', '.join(known) or 'none'}")
    annotate = "GITHUB_ACTIONS" in os.environ
    for level, message in findings:
        print(f"::{level} title=Model retirement::{message}" if annotate else f"{level.upper()}: {message}")
    return 1 if any(level == "error" for level, _ in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
