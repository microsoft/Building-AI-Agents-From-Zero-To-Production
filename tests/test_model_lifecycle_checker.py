"""Offline tests for the model lifecycle guard in .github/scripts/check_model_lifecycle.py.

The guard normally reads Microsoft Learn's retirement schedule. These tests give it a small copy of that
table, so no network is needed.
"""

import datetime
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / ".github" / "scripts" / "check_model_lifecycle.py"
spec = importlib.util.spec_from_file_location("check_model_lifecycle", SCRIPT)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

SCHEDULE_HTML = """
<table><thead><tr><th>Model</th><th>Version</th><th>Lifecycle</th><th>Retirement date</th><th>Replacement</th></tr></thead>
<tbody>
<tr><td>gpt-4o</td><td>2024-08-06</td><td>Deprecated</td><td>2027-04-14<sup>3</sup></td><td>gpt-5.1</td></tr>
<tr><td>gpt-5-codex</td><td>2025-09-15</td><td>GA</td><td>2027-03-17</td><td>&mdash;</td></tr>
<tr><td>gpt-5.1</td><td>2025-11-13</td><td>GA</td><td>2027-07-13</td><td>&mdash;</td></tr>
<tr><td>gpt-old</td><td>1</td><td>Retired</td><td>2026-01-01</td><td>&mdash;</td></tr>
<tr><td>multi</td><td>1</td><td>GA</td><td>2027-01-01</td><td>&mdash;</td></tr>
<tr><td>multi</td><td>2</td><td>GA</td><td>2027-09-01</td><td>&mdash;</td></tr>
<tr><td>undated-preview</td><td>1</td><td>Preview</td><td>&mdash;</td><td>&mdash;</td></tr>
</tbody></table>
<table><tr><th>Model</th><th>Version</th><th>Training retirement date</th><th>Deployment retirement date</th></tr>
<tr><td>gpt-4.1</td><td>2025-04-14</td><td>No earlier than 2027-04-14<sup>1</sup></td><td>2027-10-14</td></tr></table>
"""
SCHEDULE = guard.parse_schedule(SCHEDULE_HTML)
USED = {"gpt-5-codex": ["lesson-2/coding-agent.py"], "gpt-5.1": ["README.md"]}


def day(text):
    return datetime.date.fromisoformat(text)


class ParsingTests(unittest.TestCase):
    def test_schedule_rows_ignore_footnote_markers_and_other_tables(self):
        self.assertEqual(
            {"gpt-4o", "gpt-5-codex", "gpt-5.1", "gpt-old", "multi", "undated-preview"}, set(SCHEDULE)
        )
        self.assertEqual([("2024-08-06", "Deprecated", day("2027-04-14"))], SCHEDULE["gpt-4o"])
        self.assertEqual([("1", "Preview", None)], SCHEDULE["undated-preview"])

    def test_course_models_skip_history_tests_translations_and_forbidden_names(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            files = {
                "README.md": "Use `gpt-5.1`. A GPT-5 series model. Never `gpt-4o`.",
                "lesson/app.py": 'MODEL = "gpt-5-codex"  # embeddings: text-embedding-3-small.',
                "CHANGELOG.md": "Earlier we used gpt-9-history.",
                "tests/test_app.py": "gpt-9-tests",
                "translations/fr/README.md": "gpt-9-translated",
                "lesson/notes.png": "gpt-9-binary",
            }
            for name, text in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            self.assertEqual(
                {
                    "gpt-5-codex": ["lesson/app.py"],
                    "gpt-5.1": ["README.md"],
                    "text-embedding-3-small": ["lesson/app.py"],
                },
                guard.course_models(root),
            )


class AssessmentTests(unittest.TestCase):
    def test_warns_inside_180_days_fails_inside_60_and_reports_retired_models(self):
        early = guard.assess(USED, SCHEDULE, day("2026-12-10"))
        self.assertEqual(["warning"], [level for level, _ in early])
        self.assertIn("gpt-5-codex retires on 2027-03-17 (97 days)", early[0][1])
        self.assertIn("lesson-2/coding-agent.py", early[0][1])

        soon = guard.assess(USED, SCHEDULE, day("2027-01-20"))
        self.assertEqual(
            [("error", "gpt-5-codex"), ("warning", "gpt-5.1")],
            [(level, message.split(" ")[0]) for level, message in soon],
        )

        after = guard.assess(USED, SCHEDULE, day("2027-03-18"))
        self.assertIn(("error", "gpt-5-codex is retired. Used in lesson-2/coding-agent.py"), after)

    def test_retired_status_wins_and_the_latest_version_decides_for_multi_version_models(self):
        used = {"gpt-old": ["a.md"], "multi": ["b.md"]}
        findings = guard.assess(used, SCHEDULE, day("2027-01-20"))
        self.assertEqual([("error", "gpt-old is retired. Used in a.md")], findings)

    def test_unknown_undated_and_family_names_are_ignored(self):
        used = {"undated-preview": ["a.md"], "gpt-5-series": ["b.md"], "text-embedding-3-small": ["c.py"]}
        self.assertEqual([], guard.assess(used, SCHEDULE, day("2030-01-01")))


if __name__ == "__main__":
    unittest.main()
