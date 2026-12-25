"""check.py: the one-command check (the pre-commit hook runs it). Exit 1 on any failing test."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", "-m", "pytest", "-q", "tests"], cwd=ROOT).returncode)
