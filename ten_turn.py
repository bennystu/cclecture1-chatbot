"""Measure the guide's cost and robustness numbers for each version of the app.

Cost: tokens used in one standard ten-turn conversation (the same ten messages every time).
Robustness: whether the app still answers the visitor when the API fails (a deliberately wrong key).

Each version is the app file at a fixed commit, run through Streamlit's test mode.
Run from the project folder:
    .venv/bin/python ten_turn.py                 # writes results/ten-turn/results.json
"""

import contextlib
import io
import json
import os
import subprocess
from pathlib import Path

from openai.resources.chat import completions
from streamlit.testing.v1 import AppTest

VERSIONS = {"baseline": "22fa854", "step5": "d9babf6", "tuned": "b8bbfbf"}
MESSAGES = [
    "We're adding a 'save for later' option to the basket: customers can move items out of the basket "
    "into a saved list and move them back when they're ready to buy.",
    "Good catch. The saved list shows the price from when they saved it, but the basket always uses the "
    "live price. What's next?",
    "Agreed, go with your suggestion. Next one please.",
    "We hadn't thought about that. Out-of-stock items stay in the saved list but greyed out. Next?",
    "Saved lists belong to the customer's account, and guests can't use them. Another one?",
    "Fair point. Let's keep saved items for 90 days. What else?",
    "Go with what you suggested. Next edge case.",
    "We don't support that yet, so ignore it for now. Next?",
    "Which of the cases so far is the most important to fix before launch?",
    "Thanks. Can you give me a short summary of everything we've agreed?",
]
out = Path("results") / "ten-turn"
out.mkdir(parents=True, exist_ok=True)

# Count tokens from every model call the same way for all versions, without changing any app file
# (the baseline app doesn't track tokens itself).
call_tokens = []
original_create = completions.Completions.create


def counting_create(self, *args, **kwargs):
    response = original_create(self, *args, **kwargs)
    call_tokens.append(response.usage.total_tokens)
    return response


completions.Completions.create = counting_create

results = {}
for name, commit in VERSIONS.items():
    app_file = out / f"app_{name}.py"
    app_file.write_text(subprocess.run(["git", "show", f"{commit}:streamlit_app.py"],
                                       capture_output=True, text=True, check=True).stdout)
    record = {"commit": commit}
    try:
        # Cost: the standard ten-turn conversation
        call_tokens.clear()
        with contextlib.redirect_stdout(io.StringIO()):
            app = AppTest.from_file(str(app_file.resolve()), default_timeout=120).run()
            for message in MESSAGES:
                app.chat_input[0].set_value(message).run()
        record["tokens_ten_turns"] = sum(call_tokens)
        record["tokens_per_call"] = list(call_tokens)
        record["conversation"] = list(app.session_state["messages"])

        # Robustness: one message with a wrong key. The app's load_dotenv() doesn't overwrite a key
        # that is already set, so the wrong one is used and no paid call is made.
        real_key = os.environ.get("OPENROUTER_API_KEY")
        os.environ["OPENROUTER_API_KEY"] = "deliberately-wrong-key"
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                app = AppTest.from_file(str(app_file.resolve()), default_timeout=120).run()
                app.chat_input[0].set_value(MESSAGES[0]).run()
        finally:
            if real_key is None:
                del os.environ["OPENROUTER_API_KEY"]
            else:
                os.environ["OPENROUTER_API_KEY"] = real_key
        record["api_failure"] = {
            "crashed": [str(e.value)[:300] for e in app.exception],  # what a crash showed the visitor
            "message_shown": [e.value for e in app.error],
            "still_answers": not app.exception and bool(app.error),
        }
    except Exception as error:  # one failed version is recorded, the rest carry on
        record["error"] = str(error)
    results[name] = record
    print(name, record.get("error") or f"{record['tokens_ten_turns']:,} tokens, "
          f"still answers when the API fails: {record['api_failure']['still_answers']}", flush=True)

(out / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
print(f"saved to {out}/results.json")
