"""Run one half of the test set through the real app and save the replies for scoring.

Each case is typed into streamlit_app.py's chat box using Streamlit's test mode, so
every change to the app (history limit, retries, error messages) is what gets tested.

Run from the project folder:
    .venv/bin/python evaluate.py held-out baseline   # writes results/baseline/replies.json
"""

import json
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

half, name = sys.argv[1], sys.argv[2]
out = Path("results") / name
out.mkdir(parents=True, exist_ok=True)

cases = [c for c in json.loads(Path("test_set.json").read_text()) if c["half"] == half]
records = []
for case in cases:
    try:
        app = AppTest.from_file("streamlit_app.py", default_timeout=120).run()
        errors = []
        for message in case["messages"]:
            app.chat_input[0].set_value(message).run()
            errors += [e.value for e in app.error]  # anything the app showed the visitor as an error
        records.append({"id": case["id"], "type": case["type"], "good_reply": case["good_reply"],
                        "conversation": list(app.session_state["messages"]), "app_errors": errors,
                        "tokens": app.session_state["tokens"], "cost": app.session_state["cost"]})
    except Exception as error:  # one failed case is recorded, the rest carry on
        records.append({"id": case["id"], "error": str(error)})
    print(case["id"], records[-1].get("error") or records[-1]["app_errors"] or "ok", flush=True)

(out / "replies.json").write_text(json.dumps(records, indent=2, ensure_ascii=False))
print(f"saved {len(records)} cases ({sum('error' in r for r in records)} failed) to {out}/replies.json")
