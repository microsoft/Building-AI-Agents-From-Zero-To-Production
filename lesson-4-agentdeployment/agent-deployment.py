"""Run the Lesson 4 container deployment CLI (see hosted-agent/deploy.py --help)."""

import runpy
from pathlib import Path

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).with_name("hosted-agent") / "deploy.py"), run_name="__main__")
