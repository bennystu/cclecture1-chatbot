"""System prompt experiments: send the same test messages to each prompt variant several times.

Run from the project folder:
    .venv/bin/python experiments/run.py            # make the API calls, save results
    .venv/bin/python experiments/run.py summary    # print the table once quality scores exist
"""

import ast
import json
import random
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import streamlit_app as app  # reuses the app's client, model, prompt and reply cap

RUNS = 3
MESSAGES = [
    "We're adding free delivery on orders over £50.",
    "We're launching a buy-one-get-one-free offer on all t-shirts.",
]
FIELDS = ["Scenario", "Risk", "Impact", "Question"]

RESULTS = HERE / "results.json"  # everything, including which variant wrote each reply
BLIND = HERE / "blind_replies.json"  # shuffled replies with no variant names, for the quality judge
SCORES = HERE / "quality_scores.json"  # written by the quality judge


def prompt_at(commit):
    """The SYSTEM_PROMPT as it was in an earlier commit."""
    source = subprocess.check_output(["git", "show", f"{commit}:streamlit_app.py"], text=True, cwd=HERE.parent)
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == "SYSTEM_PROMPT":
            return node.value.value


EXAMPLE = """
Example of a good reply, for a different feature:

User: We're letting customers pay with gift cards at checkout.

You: Gift cards: loved by customers, quietly feared by finance teams. I'll assume a gift card can be combined with a bank card for any remainder.

- **Scenario:** A customer pays £30 by gift card and £20 by bank card, then returns one item worth £25.
- **Risk:** Refund to the wrong method and you either turn gift card value into cash or strand money on a card the customer no longer has.
- **Impact:** High
- **Question:** On partial returns of split-payment orders, which payment method is refunded first?

Shall we move on to the next edge case?
"""

CONTROL = prompt_at("bb11a67")  # the short prompt that was live when these experiments ran
NO_AMBIGUITY = CONTROL.replace("Briefly acknowledge it and flag any major ambiguity.", "Briefly acknowledge it.")
assert NO_AMBIGUITY != CONTROL, "the ambiguity line was not found in the prompt"

VARIANTS = {
    "control": CONTROL,
    "long": prompt_at("d42b9b8"),  # the long prompt, already set to one edge case per reply
    "no-ambiguity": NO_AMBIGUITY,
    "example": CONTROL + EXAMPLE,
}


def check_format(reply):
    """Automatic checks: exactly one edge case, all four fields, and the offer to continue."""
    counts = {f: len(re.findall(rf"\*\*{f}:?\*\*", reply)) for f in FIELDS}
    return {
        "one_edge_case": counts["Scenario"] == 1,
        "all_fields": all(counts.values()),
        "offers_next": "next edge case" in reply.lower(),
    }


def call(system_prompt, message):
    response = app.client.chat.completions.create(
        model=app.MODEL,
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": message}],
        max_tokens=app.MAX_REPLY_TOKENS,
        extra_body={"reasoning": {"enabled": False}},
    )
    usage = response.usage
    reply = response.choices[0].message.content or ""
    return {
        "provider": getattr(response, "provider", None),
        "finish_reason": response.choices[0].finish_reason,
        "input_tokens": usage.prompt_tokens,
        "output_tokens": usage.completion_tokens,
        "reasoning_tokens": usage.completion_tokens_details.reasoning_tokens,
        "cost": getattr(usage, "cost", None),
        "reply": reply,
        **check_format(reply),
    }


def run():
    records = []
    for variant, prompt in VARIANTS.items():
        for message in MESSAGES:
            for attempt in range(1, RUNS + 1):
                try:
                    result = call(prompt, message)
                except Exception as error:  # one failed call is recorded, the rest carry on
                    result = {"error": str(error)}
                records.append({"variant": variant, "message": message, "run": attempt, **result})
                print(variant, attempt, result.get("finish_reason") or result.get("error"), flush=True)

    ids = random.Random(17).sample(range(1, len(records) + 1), len(records))
    for record, reply_id in zip(records, ids):
        record["id"] = reply_id
    RESULTS.write_text(json.dumps(records, indent=2, ensure_ascii=False))
    blind = sorted(
        ({"id": r["id"], "message": r["message"], "reply": r["reply"]} for r in records if "reply" in r),
        key=lambda r: r["id"],
    )
    BLIND.write_text(json.dumps(blind, indent=2, ensure_ascii=False))
    failed = sum("error" in r for r in records)
    print(f"saved {len(records)} runs ({failed} failed) to {RESULTS.name} and {BLIND.name}")


def summary():
    records = json.loads(RESULTS.read_text())
    scores = {s["id"]: s for s in json.loads(SCORES.read_text())} if SCORES.exists() else {}
    print("| Variant | Runs | Format pass | Avg input tokens | Avg output tokens | Cut off | Avg quality (1-5) |")
    print("|---|---|---|---|---|---|---|")
    for variant in VARIANTS:
        rows = [r for r in records if r["variant"] == variant and "reply" in r]
        if not rows:
            print(f"| {variant} | 0 | - | - | - | - | - |")
            continue
        passed = sum(r["one_edge_case"] and r["all_fields"] and r["offers_next"] for r in rows)
        cut = sum(r["finish_reason"] == "length" for r in rows)
        quality = [scores[r["id"]]["score"] for r in rows if r["id"] in scores]
        avg_quality = f"{sum(quality) / len(quality):.1f}" if quality else "-"
        avg = lambda key: round(sum(r[key] for r in rows) / len(rows))
        print(f"| {variant} | {len(rows)} | {passed}/{len(rows)} | {avg('input_tokens')} | {avg('output_tokens')} | {cut} | {avg_quality} |")


if __name__ == "__main__":
    summary() if sys.argv[1:] == ["summary"] else run()
