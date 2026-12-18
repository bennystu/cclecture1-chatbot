"""Run one half of the test set through the live prompt and save the replies for scoring.

Run from the project folder:
    .venv/bin/python evaluate.py held-out baseline   # writes results/baseline/replies.json
"""

import json
import sys
from pathlib import Path

import streamlit_app as app  # the same client, model, prompt and reply cap as the live app

half, name = sys.argv[1], sys.argv[2]
out = Path("results") / name
out.mkdir(parents=True, exist_ok=True)

cases = [c for c in json.loads(Path("test_set.json").read_text()) if c["half"] == half]
records = []
for case in cases:
    history, usage = [], {"input_tokens": 0, "output_tokens": 0}
    try:
        # Multi-turn cases send the whole conversation each time, exactly as the app does
        for message in case["messages"]:
            history.append({"role": "user", "content": message})
            response = app.client.chat.completions.create(
                model=app.MODEL,
                messages=[{"role": "system", "content": app.SYSTEM_PROMPT}] + history,
                max_tokens=app.MAX_REPLY_TOKENS,
                extra_body={"reasoning": {"enabled": False}},
            )
            history.append({"role": "assistant", "content": response.choices[0].message.content or ""})
            usage["input_tokens"] += response.usage.prompt_tokens
            usage["output_tokens"] += response.usage.completion_tokens
        records.append({"id": case["id"], "type": case["type"], "good_reply": case["good_reply"],
                        "conversation": history, **usage})
    except Exception as error:  # one failed case is recorded, the rest carry on
        records.append({"id": case["id"], "error": str(error)})
    print(case["id"], records[-1].get("error", "ok"), flush=True)

(out / "replies.json").write_text(json.dumps(records, indent=2, ensure_ascii=False))
print(f"saved {len(records)} cases ({sum('error' in r for r in records)} failed) to {out}/replies.json")
