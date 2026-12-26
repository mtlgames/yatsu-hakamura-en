"""check.py: the one-command check (the pre-commit hook runs it). Exit 1 on any failing test or text that doesn't fit."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-X", "utf8"]


def run(cmd):
    # stdin=DEVNULL: a harness with an invalid stdin handle makes Popen raise WinError 6 on inherit
    return subprocess.run(PY + cmd, cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


if __name__ == "__main__":
    # the test files share nothing, so they run side by side
    jobs = [["tools/widths.py"], ["tools/batches.py", "lint"]] +[["-m", "pytest", "-q", str(p)] for p in sorted((ROOT / "tests").glob("test_*.py"))]
    with ThreadPoolExecutor(4) as pool:
        done = list(zip(jobs, pool.map(run, jobs)))
    for cmd, r in done:
        print(f"== {' '.join(cmd)}: exit {r.returncode}\n{(r.stdout + r.stderr).strip()}")
    sys.exit(any(r.returncode for _, r in done))
