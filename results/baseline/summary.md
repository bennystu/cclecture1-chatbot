# Baseline: held-out half

Milestone 4. Run on 18 December 2026.

## Setup

- **Prompt:** the live prompt at commit `22fa854`, the one with the suggested-answer field.
- **Cases:** the 9 held-out cases from `test_set.json`. The runner is `evaluate.py held-out baseline`.
- **Scorer:** Codex, using `rubric.md` as revised in milestone 3. Only the last reply in each conversation is scored.
- **Files:** replies in `replies.json`; scores and one-line reasons in `scores_codex.json`.

## Result

| Measure | Baseline |
|---|---|
| **Rubric pass rate (criterion checks passed)** | **21/36 = 58%** |
| Replies passing all 4 criteria | 0/9 |
| C1 Format | 8/9 |
| C2 Specific & not already mentioned | 8/9 |
| C3 Decision + sound suggestion | 2/9 |
| C4 Honest & proportionate | 3/9 |

## Main failures

- **C3 (7 fails):**
  - suggestions worded as decided ("must");
  - suggestions that would not fix the scenario (T07, E04, F05);
  - a question already settled by the reply's own assumption (F04).
- **C4 (6 fails):** risks stated as certain outcomes ("the customer is overcharged") instead of hedged, and High given without the scale being shown.
- **E05:** asked for the next edge case, the assistant asked the user for another feature instead of continuing. That fails C1, C2 and C3 at once, and it is a new failure, not seen before.

## Caveats

- Nine cases is small: one reply flipping moves the pass rate by several points.
- There was one scorer, and it read the rubric strictly. For example, it failed C4 for any unhedged risk sentence.
