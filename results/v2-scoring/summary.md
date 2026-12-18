# Before and after: held-out half of the new test set

Run on 18 December 2026. Replaces `results/baseline/` and `results/after/`, which used the old, invented test set.

## Setup

- **Cases:** the 11 held-out cases in `test_set.json`. All 22 cases come from chats run through the real app (`chats/`), split 11/11 by kind. The held-out replies were not read while the prompt was tuned.
- **Versions**, each run from a frozen copy of the app file:
  - **baseline:** the app on `main` before Step 5 (no history limit, retries or cost tracking; 400-token reply cap).
  - **step5:** history limit of 20 that keeps the first exchange, 3 automatic retries with a 60-second time limit and a friendly error, cost tracking, 700-token reply cap. Same prompt as baseline.
  - **tuned:** step5 plus the prompt tuned in two rounds on the tuning half, against Ben's approved ideal answers.
- **Scorer:** a fresh Claude Sonnet subagent, scoring all 33 replies in one pass with the version hidden and the order shuffled (`blind.py`, `key.json`). Codex, the earlier scorer, could not be run from this session.
- **What was scored:**
  - Cases C02, C04, C06, C09 and C11 against the four criteria in `rubric.md`.
  - Cases C13, C15, C17, C19, C20 and C22 against each case's `good_reply` note, because the rubric's scope rules exclude them.

## Results table

| Measure | baseline | step5 | tuned |
|---|---|---|---|
| **Rubric checks passed (5 cases × 4)** | 15/20 = 75% | 13/20 = 65% | 18/20 = 90% |
| C1 Format | 5/5 | 5/5 | 5/5 |
| C2 Specific & new | 5/5 | 4/5 | 5/5 |
| C3 Decision + sound suggestion | 3/5 | 1/5 | 3/5 |
| C4 Honest & proportionate | 2/5 | 3/5 | 5/5 |
| **Other cases matching their note (6)** | 3/6 | 5/6 | 5/6 |
| Cases that crashed | 0 | 0 | 0 |
| Errors shown to the visitor | 0 | 0 | 0 |
| Replies cut off | 7 | 0 | 0 |
| Tokens, all 11 cases | not measured | 45,751 | 49,300 |
| Cost, all 11 cases | not measured | $0.0036 | $0.0036 |

## Experiment 1: Step 5 hardening

**Hypothesis:** the history limit, retries, friendly error and a higher reply cap make the app more robust and its cost visible, without changing reply quality.

**Conclusion:** Robustness improved and cost is now measured. Cut-off replies fell from 7 to 0, and nothing crashed. Quality didn't change: 75% against 65% is a difference of 2 checks, with the same prompt and one run per case, which is within normal run-to-run variation. The retries and friendly error were tested only with a deliberately wrong key, because no real outage happened during these runs.

**Results:**
- Cut-off replies: 7 → 0.
- Rubric checks: 15/20 → 13/20.
- Cases matching their note: 3/6 → 5/6.
- Cost of all 11 cases: $0.0036.
- Wrong-key test: the visitor saw the friendly apology, the error went to the log, and no paid call was made.

## Experiment 2: prompt tuned on the tuning half

**Hypothesis:** targeted prompt rules make replies pass more rubric checks on unseen cases: labelled assumptions, questions that ask for a rule, suggestions worded as recommendations, a one-word impact rating, and rules for vague input and follow-ups.

**Conclusion:** Rubric checks rose from 65% to 90%, almost all from honesty (criterion 4, 3/5 → 5/5). Criterion 3 stayed at 3/5. The evidence is 5 cases, one run each and one scorer, so it points to a real gain without proving one.

**Results:**
- Rubric checks: 13/20 → 18/20.
- C4: 3/5 → 5/5. C3: 1/5 → 3/5, the same as baseline.
- Cases matching their note: 5/6 → 5/6.
- Cost of all 11 cases: $0.0036 → $0.0036.
- Remaining failures in the tuned version:
  - **C04:** an unsound refund rule (a partial refund that "exceeds the total order value").
  - **C09:** a question already settled by the user's requirement.
  - **C20:** declined to pick the most important edge case.
