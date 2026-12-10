"""Run the same employee-directory setup as the repository-root entry point."""

import runpy
from pathlib import Path

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "setup_vector_store.py"), run_name="__main__")
