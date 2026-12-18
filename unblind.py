"""Join blind scores to their runs and print the before/after table as Markdown.

Run from the project folder, after the scorer has written results/v2-scoring/scores.json:
    python3 unblind.py v2-baseline v2-step5 v2-tuned > results/v2-scoring/table.md
"""

import json
import sys
from pathlib import Path

runs = sys.argv[1:]
folder = Path("results/v2-scoring")
key = json.loads((folder / "key.json").read_text())
scores = json.loads((folder / "scores.json").read_text())
assert len(scores) == len(key), "every blinded reply needs a score"


def passes(run, checks):
    got = [s[c] == "pass" for s in scores if key[s["label"]] == run for c in checks if c in s]
    return f"{sum(got)}/{len(got)} = {sum(got) / len(got):.0%}" if got else "n/a"


def total(run, field):
    values = [r.get(field) for r in json.loads((Path("results") / run / "replies.json").read_text())]
    return None if any(v is None for v in values) else sum(values)


rows = [
    ("**Rubric checks passed (5 in-scope cases × 4)**", lambda r: passes(r, ["c1", "c2", "c3", "c4"])),
    ("C1 Format", lambda r: passes(r, ["c1"])),
    ("C2 Specific & new", lambda r: passes(r, ["c2"])),
    ("C3 Decision + sound suggestion", lambda r: passes(r, ["c3"])),
    ("C4 Honest & proportionate", lambda r: passes(r, ["c4"])),
    ("**Other cases matching their note (6)**", lambda r: passes(r, ["note"])),
    ("Cases that crashed", lambda r: str(sum("error" in x for x in json.loads((Path("results") / r / "replies.json").read_text())))),
    ("Errors shown to the visitor", lambda r: str(sum(len(x.get("app_errors") or []) for x in json.loads((Path("results") / r / "replies.json").read_text())))),
    ("Replies cut off", lambda r: str(total(r, "cut_off_replies"))),
    ("Tokens, all 11 cases", lambda r: f"{total(r, 'tokens'):,}" if total(r, "tokens") is not None else "not measured"),
    ("Cost, all 11 cases", lambda r: f"${total(r, 'cost'):.4f}" if total(r, "cost") is not None else "not measured"),
]
print("| Measure | " + " | ".join(runs) + " |")
print("|---" * (len(runs) + 1) + "|")
for name, cell in rows:
    print(f"| {name} | " + " | ".join(cell(r) for r in runs) + " |")
