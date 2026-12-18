"""Mix several runs' replies under random labels so the scorer can't tell which version wrote which.

Run from the project folder:
    python3 blind.py v2-baseline v2-step5 v2-tuned
Writes results/v2-scoring/cases.json (for the scorer) and key.json (label -> run; the scorer never sees it).
"""

import json
import random
import sys
from pathlib import Path

out = Path("results/v2-scoring")
out.mkdir(parents=True, exist_ok=True)
cases, key = [], {}
for run in sys.argv[1:]:
    for r in json.loads((Path("results") / run / "replies.json").read_text()):
        cases.append({"case": r["id"], "type": r["type"], "good_reply": r["good_reply"],
                      "conversation": r.get("conversation", []), "app_errors": r.get("app_errors"),
                      "run": run})
random.Random(18122026).shuffle(cases)  # fixed seed, so the labels can be rebuilt
for i, c in enumerate(cases, 1):
    c["label"] = f"R{i:02d}"
    key[c["label"]] = c.pop("run")
(out / "cases.json").write_text(json.dumps(cases, indent=1, ensure_ascii=False))
(out / "key.json").write_text(json.dumps(key, indent=1))
print(len(cases), "replies blinded into", out / "cases.json")
