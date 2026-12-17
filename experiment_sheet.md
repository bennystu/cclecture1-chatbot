# Experiment sheet: system prompt

Milestone 2, run on 17 December 2026.

## Setup

- **Control:** the short system prompt from commit `bb11a67`, which was live at the time.
- **Method:** each experiment changes one thing in the control. Every prompt got the same two test messages, three runs each, so six replies per prompt:
  - "We're adding free delivery on orders over £50."
  - "We're launching a buy-one-get-one-free offer on all t-shirts."
- **Settings:** model `google/gemma-4-26b-a4b-it` through OpenRouter, reply cap 400 tokens, thinking off.
- **Format pass:** checked by code. A reply passes if it has exactly one edge case, all four fields (Scenario, Risk, Impact, Question), and the offer to move on.
- **Quality:** scored 1 to 5 by a separate AI judge that saw the 24 replies shuffled, with no prompt names. Its criteria were:
  - A: edge case quality
  - B: usefulness of the question
  - C: voice
  - D: focus
- **Files:** the script is `experiments/run.py`. Each experiment set has its own folder (`experiments/exp1-3/`, `experiments/exp4/`) holding:
  - `results.json`: raw runs;
  - `blind_replies.json`: what the judge saw;
  - `quality_scores.json`: the judge's scores.

## Results

| # | Change from control | Format pass | Avg input tokens | Avg output tokens | Quality (1-5) | A | B | C | D |
|---|---|---|---|---|---|---|---|---|---|
| - | Control (no change) | 6/6 | 324 | 257 | 2.7 | 2.7 | 3.3 | 3.0 | 3.0 |
| 1 | Long prompt instead of short | 4/6 | 734 | 296 | 3.2 | 3.5 | 4.2 | 3.0 | 2.3 |
| 2 | Remove "flag any major ambiguity" | 6/6 | 322 | 186 | 2.8 | 2.8 | 3.5 | 2.7 | 4.0 |
| 3 | Add one example reply | 6/6 | 485 | 222 | **3.3** | 3.2 | 3.3 | **3.8** | 3.7 |

No reply was cut off, no call used thinking tokens, and all 24 calls cost $0.0023 in total.

## Conclusions

1. **Long prompt.** It found slightly better edge cases and questions. But it missed the offer to continue in 2 of 6 replies, padded its openings, and cost 2.3 times the input tokens. Not worth it.
2. **No ambiguity step.** Replies were 28% shorter and more focused, with about the same quality. It's a cheap gain, but not a quality gain.
3. **Example reply.** It had the best overall quality and the best voice, all six replies passed the format check, and it shortened replies by 14%. It costs about 160 extra input tokens per call. **Chosen as the live prompt** (commit `6eea3b5`).

## Caveats

- These are six replies per prompt from one judge, so a difference under about 0.5 points could be chance.
- The free-delivery replies nearly all raised the same case (a discount pushing the basket below £50). The prompts don't yet push the assistant past the obvious first case.

## Experiment 4: suggested answer

- **Control:** the example-reply prompt (commit `6eea3b5`, the winner of experiments 1 to 3).
- **Change:** one change, made in three places:
  - a "Suggested answer" field after "Question", allowing one or more questions;
  - "make business decisions for the user" softened to "suggest answers, but leave the decision to the user";
  - a suggested answer added to the example reply.
- **Why:** the rubric's criterion 3 now asks for a suggested answer, so the prompt has to ask for one too.
- **Method:** same messages and settings as experiments 1 to 3, a fresh blind judge, and the same criteria A to D.

| Prompt | Format pass | Has suggested answer | Avg input tokens | Avg output tokens | Quality (1-5) | A | B | C | D |
|---|---|---|---|---|---|---|---|---|---|
| Control (example reply) | 6/6 | 0/6 | 485 | 234 | 2.7 | 2.7 | 2.8 | 3.3 | 3.2 |
| Suggested answer | 6/6 | 6/6 | 558 | 286 | **3.2** | 3.3 | 3.5 | 3.8 | 3.2 |

**Conclusion:**
- The suggested-answer prompt scored slightly higher on every criterion except focus, and it gave a suggested answer every time. It costs about 70 more input tokens and 50 more output tokens per reply.
- **Made live** (commit `22fa854`). The rubric requires the field, and nothing measured got worse.

**Caveats:**
- **The judge drifts between runs.** The same control prompt scored 3.3 in experiments 1 to 3 and 2.7 here. That drift is larger than this experiment's 0.5 gap, so the quality gain is not proven.
- A wrong suggestion is a new way to fail: the judge flagged one suggested answer with a confused refund figure.

**Codex review of the rubric and this prompt change (17 Dec):**
- *Accepted:* a rule for counting edge cases; format fields scored only in criterion 1; a suggested answer doesn't count as settling a question; defined High, Medium and Low ratings; the example's suggested answer reworded with caps.
- *Overruled by Ben:* "exactly one question" (one or more allowed); an agreed list of obvious cases per feature ("non-obvious" dropped as too broad, replaced by "specific and not already mentioned").
- *Deferred:* the example's impact rating changed from High to Medium. It would have been a second change in this experiment.

## Next to try

- Ask for edge cases "specific to this feature's details", to match rubric criterion 2.
- Change the example's impact rating from High to Medium, to match rubric criterion 4.
- Example reply plus no ambiguity step, which combines the two cheapest wins.
- Bring back the long prompt's list of priorities and areas in short form, since that seemed to drive its better edge cases.
