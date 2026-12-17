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
- **Files:** script `experiments/run.py`, raw runs `experiments/results.json`, judge scores `experiments/quality_scores.json`.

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

## Next to try

- Example reply plus no ambiguity step, which combines the two cheapest wins.
- Bring back the long prompt's list of priorities and areas in short form, since that seemed to drive its better edge cases.
