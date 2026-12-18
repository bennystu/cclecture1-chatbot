# Baseline: held-out half

Milestone 4. Run on 18 December 2026.

## Setup

- **Prompt:** the live prompt at commit `22fa854`, the one with the suggested-answer field.
- **Cases:** the 9 held-out cases from `test_set.json`.
- **How replies were made:** `evaluate.py held-out baseline` runs each case through the real app (`streamlit_app.py`) using Streamlit's test mode. It types each message into the chat box exactly as a visitor would.
- **Scorer:** Codex, using `rubric.md` as revised in milestone 3. Only the last reply in each conversation is scored.
- **Files:** replies in `replies.json`; scores and one-line reasons in `scores_codex.json`.

## Result

| Measure | Baseline |
|---|---|
| **Rubric pass rate (criterion checks passed)** | **22/36 = 61%** |
| Replies passing all 4 criteria | 1/9 |
| C1 Format | 6/9 |
| C2 Specific & not already mentioned | 8/9 |
| C3 Decision + sound suggestion | 2/9 |
| C4 Honest & proportionate | 6/9 |

## Main failures

- **C3 (7 fails):** suggestions worded as decided ("must"), suggestions that would not fix the scenario, and questions already settled by the reply's own assumptions.
- **C1 (3 fails):**
  - Two replies (E04, F04) packed two separate failures into one "edge case".
  - E05 gave no edge case at all.
- **E05:** asked for the next edge case, the assistant replied "I'm ready. Please describe the next feature…" instead of continuing. It fails C1, C2 and C3 at once, and it happened in both baseline runs.

## Caveats

- **An earlier run is superseded.** It made the same model call from a copy of the code instead of through the app, and scored 58% (21/36). That is close to this result. The copy could not test Step 5's changes, so the app-based run replaces it.
- Nine cases, one run each: one reply flipping moves the pass rate by several points, and most of the 58% to 61% difference is chance.
- There was one scorer, and it read the rubric strictly, especially on how to count edge cases (C1) and on unhedged risks (C4).
