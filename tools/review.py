"""review.py [--story] NAME .. [--agent SPEC]: the read-only review agent on pairs files work/review/NAME.txt (reviewer brief)
or, with --story, on chapter files work/qa/story/chapters/NAME.txt (story brief). Up to 4 at a time.

The report lands beside the pairs file as NAME.report.md, or in work/qa/story/reports/. Exit 1 if one is missing.
review.py --fixes REPORT ..: the report's suggested lines as id<TAB>English in fix_NAME.tsv beside it: read and prune
them, then `batches.py fix`.
"""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]


def review(name, story, agent):
    if story:
        source, brief, out = f"work/qa/story/chapters/{name}.txt", "docs/story-reviewer-brief.md", f"work/qa/story/reports/{name}.md"
    else:
        source, brief, out = f"work/review/{name}.txt", "docs/reviewer-brief.md", f"work/review/{name}.report.md"
    (ROOT / out).parent.mkdir(parents=True, exist_ok=True)
    prompt = (f"Read {brief} and follow it for {source}. Read files in parts of about 150 lines, with python -X utf8 or "
              "Get-Content -Encoding utf8, until the last line. Your final message is the whole report, nothing else.")
    r = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), agent, "--out", out],
                       cwd=ROOT, input=prompt, capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok = r.returncode == 0 and (ROOT / out).exists()
    return f"{name}: {'ok' if ok else 'FAILED ' + (r.stdout + r.stderr)[-400:]} -> {out}", ok


def fixes(report):
    issue = re.compile(r"^(?:- )?`?([\w/.]+:\d+)`?.*`([^`]+)`\s*$")
    path = Path(report)
    lines = path.read_text(encoding="utf-8").splitlines()
    rows = {m[1]: m[2] for m in map(issue.match, lines) if m}
    left = [line[:90] for line in lines if line.startswith("- ") and not issue.match(line)]
    out = path.with_name(f"fix_{path.name.split('.')[0]}.tsv")
    out.write_text("".join(f"{i}\t{en}\n" for i, en in rows.items()), encoding="utf-8", newline="\n")
    print("\n".join([f"{len(rows)} rows in {out.name}; {len(left)} issues without a ready line", *left]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="+")
    ap.add_argument("--story", action="store_true")
    ap.add_argument("--agent", default="codex")
    ap.add_argument("--fixes", action="store_true")
    a = ap.parse_args()
    if a.fixes:
        for name in a.names:
            fixes(name)
        sys.exit(0)
    with ThreadPoolExecutor(4) as pool:
        done = list(pool.map(lambda n: review(n, a.story, a.agent), a.names))
    print("\n".join(line for line, _ in done))
    sys.exit(not all(ok for _, ok in done))
