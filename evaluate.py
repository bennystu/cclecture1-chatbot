"""Run one half of the test set through the real app and save the replies for scoring.

Each case is typed into the app's chat box using Streamlit's test mode, so every
change to the app (history limit, retries, error messages) is what gets tested.

Run from the project folder:
    .venv/bin/python evaluate.py held-out baseline                # writes results/baseline/replies.json
    .venv/bin/python evaluate.py held-out baseline old_app.py     # same, for another version of the app
"""

import contextlib
import io
import json
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

half, name = sys.argv[1], sys.argv[2]
app_file = str(Path(sys.argv[3] if len(sys.argv) > 3 else "streamlit_app.py").resolve())
out = Path("results") / name
out.mkdir(parents=True, exist_ok=True)

cases = [c for c in json.loads(Path("test_set.json").read_text()) if c["half"] == half]
records = []
for case in cases:
    log = io.StringIO()  # the app prints each reply's finish reason; "length" means it was cut off
    try:
        with contextlib.redirect_stdout(log):
            app = AppTest.from_file(app_file, default_timeout=120).run()
            errors = []
            for message in case["messages"]:
                app.chat_input[0].set_value(message).run()
                errors += [e.value for e in app.error]  # anything the app showed the visitor as an error
        state = app.session_state
        records.append({"id": case["id"], "type": case["type"], "good_reply": case["good_reply"],
                        "conversation": list(state["messages"]), "app_errors": errors,
                        "cut_off_replies": log.getvalue().count("length"),
                        "tokens": state["tokens"] if "tokens" in state else None,  # older app versions
                        "cost": state["cost"] if "cost" in state else None})
    except Exception as error:  # one failed case is recorded, the rest carry on
        records.append({"id": case["id"], "error": str(error)})
    print(case["id"], records[-1].get("error") or records[-1]["app_errors"] or "ok", flush=True)

(out / "replies.json").write_text(json.dumps(records, indent=2, ensure_ascii=False))
print(f"saved {len(records)} cases ({sum('error' in r for r in records)} failed) to {out}/replies.json")
