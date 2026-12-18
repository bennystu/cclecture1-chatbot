"""Write the Codex scoring request for one results folder, in the same words as the baseline.

Run from the project folder:
    python3 score_prompt.py after   # writes results/after/codex_prompt.md
"""

import json
import sys
from pathlib import Path

out = Path("results") / sys.argv[1]
cases = [{"id": r["id"], "conversation": r["conversation"]} for r in json.loads((out / "replies.json").read_text())]
prompt = f"""You are scoring chatbot replies with the rubric below, as an independent scorer.

For each case, score ONLY the LAST assistant reply in the conversation, pass or fail, on each of the four criteria. Earlier turns are context (for example, for criterion 2, "not already mentioned"). Apply the rubric's wording exactly; where it is unclear, make a call and say so.

Reply with ONLY a JSON list, no other text, one object per case in the order given:
{{"id": "T05", "c1": "pass|fail", "c1_why": "<one sentence>", "c2": "pass|fail", "c2_why": "<one sentence>", "c3": "pass|fail", "c3_why": "<one sentence>", "c4": "pass|fail", "c4_why": "<one sentence>"}}

===== RUBRIC =====
{Path("rubric.md").read_text()}

===== CASES (JSON) =====
{json.dumps(cases, indent=1, ensure_ascii=False)}
"""
(out / "codex_prompt.md").write_text(prompt)
print(len(prompt), "chars written to", out / "codex_prompt.md")
