# Edge Case Hunter: project write-up

**Live app:** https://edgecasehunter.streamlit.app

## What it is

A chatbot for people planning an e-commerce feature. You describe the feature; it plays an experienced QA specialist with a product manager's mindset and raises one edge case at a time (scenario, risk, impact, a question, a suggested answer), then offers to move on. Model: Gemma 4 26B (`google/gemma-4-26b-a4b-it`) through OpenRouter.

## How I measured it

- **Test set (`test_set.json`):** 22 cases taken from chats run through the real app (`chats/`), split 11 for tuning and 11 held out, balanced by kind (typical, awkward, follow-up, vague, off-topic, attempts to break it, long). I did not read the held-out replies while tuning.
- **Rubric (`rubric.md`):** four pass/fail checks per reply: format; specific and new; asks for a decision and suggests a sound answer; honest and proportionate. Vague, summary, off-topic and misuse cases are instead judged against each case's note of what a good reply does.
- **Three versions**, each run from a frozen copy of the app on the 11 held-out cases:
  - **Baseline:** the app before hardening.
  - **Hardened:** adds a history limit of 20 messages that always keeps the first exchange, 3 automatic retries with a 60-second time limit and a friendly error, cost tracking, and a reply cap raised from 400 to 700 tokens. Same prompt.
  - **Tuned:** hardened, plus a prompt tuned in two rounds on the tuning half only.
- **Scoring:** one fresh AI judge scored all 33 replies in a single pass, shuffled, with the version hidden (`blind.py`, then `unblind.py` to rejoin the labels).

## Before and after (held-out half)

| | Baseline | Hardened | Tuned |
|---|---|---|---|
| **Quality:** rubric checks passed (5 cases × 4) | 15/20 (75%) | 13/20 (65%) | **18/20 (90%)** |
| **Quality:** other cases matching their note (6) | 3/6 | 5/6 | 5/6 |
| **Robustness:** replies cut off | 7 | 0 | 0 |
| **Robustness:** crashes / errors shown to the visitor | 0 / 0 | 0 / 0 | 0 / 0 |
| **Cost:** all 11 cases | not measured | $0.0036 | $0.0036 |
| **Cost:** tokens, all 11 cases | not measured | 45,751 | 49,300 |

Full breakdown by check: `results/v2-scoring/summary.md`.

## What I learned

1. **Hardening fixed robustness, not quality.** Cut-off replies went from 7 to 0. The drop from 75% to 65% is two checks on the same prompt with one run per case, which is within normal run-to-run variation. Retries and the friendly error were tested with a deliberately wrong key (the visitor saw the apology, the error went to the log, no paid call was made); no real outage happened during the runs.
2. **Prompt tuning mostly improved honesty.** The rise from 65% to 90% came almost entirely from the "honest and proportionate" check (3/5 → 5/5): the tuned prompt labels its assumptions, asks questions the user can actually decide, words suggestions as recommendations rather than orders, and rates impact in one word. The "decision and sound suggestion" check stayed at 3/5.
3. **Cost is negligible.** All 11 cases cost well under one cent; tuning added about 8% more tokens for no measurable cost change.
4. **Small prompt changes were testable one at a time.** Earlier experiments (`experiment_sheet.md`) changed one thing per run; adding one example reply gave the best quality and voice for about 160 extra input tokens.

## Limits and next steps

- The 90% rests on 5 rubric cases, one run each and one judge. It points to a real gain without proving it. Next: 3 runs per held-out case.
- Remaining tuned failures: an unsound refund rule (C04), a question the user had already settled (C09), and a refusal to pick the most important edge case (C20). Next: fix these using tuning-half evidence only, so the held-out half stays unseen.
