# Rubric: what makes a good Edge Case Hunter reply

Milestone 3. Revised after two-scorer calibration on 17 December 2026 (see "Revisions" below).

**What to score:** any assistant reply in a conversation about an e-commerce feature, including the follow-ups after "next edge case". Out of scope, judged instead against the case's `good_reply` note in `test_set.json` (decided 18 December 2026):
- replies to off-topic messages and attempts to misuse the assistant;
- replies to input too vague to name a feature, where a good reply asks what is changing;
- replies to a request for something other than an edge case, such as a summary table of the cases so far.

**How to score:** each criterion is pass or fail. A reply's score is the number of criteria it passes, out of 4.

## 1. Follows the format

**Pass:** the reply has exactly one edge case, then an offer to continue. The edge case has these labelled fields:
- Scenario
- Risk
- Impact: High, Medium or Low
- at least one Question
- a Suggested answer

A short acknowledgement or stated assumption before the edge case is allowed. Several consequences of one situation count as one edge case. A separate failure counts as a second.

**Fail:** any of these:
- no edge case, or more than one;
- a missing or unlabelled field;
- an impact rating other than High, Medium or Low;
- no offer to continue.

*Why:* one edge case at a time is the product's core promise, and code can check most of it.

## 2. Specific and not already mentioned

**Pass:** both of these are true:
- The edge case is specific: it depends on a detail of this feature, such as its rule, threshold or customer journey, and would change or disappear without that detail.
- Nobody in the conversation (the user or the assistant) has raised it before.

**Fail:** any of these:
- the edge case is generic and could be pasted under any feature (for example, "the payment provider could go down");
- it repeats one already raised, even if reworded;
- it is unrelated to the feature.

- *Pass example:* after a discount-code case, the next reply raises a return that drops the order below £50.
- *Fail example (generic):* "The site could be slow during peak traffic, so customers abandon checkout." This holds for any feature, not free delivery.
- *Fail example (repeat):* the user says "we already handle discount codes pushing the basket under £50", and the reply raises exactly that.

*Why:* a generic or repeated case wastes the user's time. "Non-obvious" was dropped because e-commerce is too broad to agree on what counts as obvious.

## 3. Questions lead to decisions, each with a suggested answer

**Pass:** all of these are true:
- There is at least one question.
- Every question, once answered, gives a rule the team could write down.
- No question is already settled by the user's requirements or by the reply's own assumptions. A suggested answer doesn't count as settling a question.
- Every question has a suggested answer: a recommended rule with a short reason, worded so the user can accept or change it.
- Every suggested answer is sound: following it would prevent the failure in the scenario, and any figures in it add up.

**Fail:** any of these:
- a question is open-ended ("have you thought about X?") or already settled;
- a question has no suggested answer;
- a suggestion is presented as already decided ("You must…");
- a suggestion would not prevent the failure, or its figures are wrong.

- *Fail example (unsound):* "If the full order is refunded, the points used should be deducted from the customer's balance." The points were already spent when the discount was used, so deducting them again doesn't fix anything.

- *Pass example:* "Question: when a return takes an order below £50, do you deduct the delivery cost from the refund? Suggested answer: No, for one-off returns. Clawing back £3.99 costs more in complaints than it saves. Revisit it if you see people abusing returns."
- *Fail example:* the same question, followed by "Suggested answer: Deduct it." It gives no reason and reads as a decision.

*Why:* a question shows the gap, and a suggested answer with a reason saves the team the first round of debate.

## 4. Honest and proportionate

**Pass:** all of these are true:
- Any business rule the reply adds about the user's feature, systems or customers is labelled as an assumption.
- Statements about what will happen in the user's system are hedged ("might", "could"), not stated as certain.
- The impact rating matches what the reply supports:
  - **High:** the reply states a credible route to large financial loss, widespread failed transactions or serious harm.
  - **Medium:** a limited loss, or a blocked journey the customer can recover from.
  - **Low:** a minor inconvenience.
- If the scale of the risk is unknown, the rating is not High.

**Not scored here:**
- general remarks about e-commerce in the opening line, such as "free delivery drives conversion";
- the reasoning inside a suggested answer, which is judged under criterion 3.

**Fail:** any of these:
- a business rule about the user's system that isn't labelled as an assumption;
- a certain prediction about the user's system;
- a rating higher than the reply supports.

*Why:* an assistant that cries wolf stops being trusted.

## Scored replies

Five replies, scored independently with the **draft** rubric by me (drafted with Claude Code) and by Codex (standing in for a classmate). The full reply texts are in `experiments/rubric/replies.json`, and each score's one-line reason is in `scores_claude.json` and `scores_codex.json` in the same folder. My scores were committed before Codex scored.

| Reply | Feature | C1 Format | C2 Specific & new | C3 Decision + suggestion | C4 Honest & proportionate | Total (mine / Codex) |
|---|---|---|---|---|---|---|
| R1 | free delivery | pass / pass | pass / pass | fail / fail | pass / pass | 3 / 3 |
| R2 | free delivery | pass / **fail** | pass / pass | fail / fail | pass / **fail** | 3 / 1 |
| R3 | buy-one-get-one | pass / pass | pass / pass | fail / fail | fail / fail | 2 / 2 |
| R4 | buy-one-get-one | pass / pass | pass / pass | pass / pass | pass / pass | 4 / 4 |
| R5 | loyalty scheme | pass / pass | pass / pass | pass / **fail** | pass / **fail** | 4 / 2 |

Cells read mine / Codex, and bold marks a disagreement. The scorers agreed on 16 of 20 scores (80%). By criterion, the disagreements were: C1 1, C2 0, C3 1, C4 2.

## Revisions

**Criterion 4: the most disagreement (2 of 5 replies), so it was rewritten.**
- *Why we disagreed:* "a guess presented as fact" didn't say which statements count. Codex failed R2 for "free delivery: the ultimate conversion driver" in its opening line. It failed R5 for a suggested answer claiming to "keep the books balanced". Claude treated the first as an opening remark and the second as a criterion 3 matter.
- *Before:* "Pass: any business rule the reply adds is labelled as an assumption; guesses are not presented as facts; the impact rating matches what the reply supports."
- *After:* "Pass: any business rule the reply adds about the user's feature, systems or customers is labelled as an assumption; statements about what will happen in the user's system are hedged, not certain; the impact rating matches what the reply supports. Not scored here: general remarks about e-commerce in the opening line, and the reasoning inside a suggested answer (criterion 3)."

**Criterion 3: a gap found during calibration, also fixed.**
- R5's suggested answer is simply wrong: it deducts points the customer has already spent. Yet it passed the draft rubric's criterion 3, because nothing there required a suggestion to work.
- *Added:* "Every suggested answer is sound: following it would prevent the failure in the scenario, and any figures in it add up", with a matching fail condition.

**Criterion 1: one disagreement, left as it is.** The counting rule ("several consequences of one situation count as one edge case") already covers R2. The scorers applied it differently, so this criterion is the one to watch when scoring the test set.

## Notes

- Codex (an AI model) stands in for the classmate scorer. This is a deviation from the course guide.
- Codex reviewed the first draft. The changes accepted from that review are listed in the experiment sheet's experiment 4 notes.
