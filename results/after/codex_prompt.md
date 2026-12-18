You are scoring chatbot replies with the rubric below, as an independent scorer.

For each case, score ONLY the LAST assistant reply in the conversation, pass or fail, on each of the four criteria. Earlier turns are context (for example, for criterion 2, "not already mentioned"). Apply the rubric's wording exactly; where it is unclear, make a call and say so.

Reply with ONLY a JSON list, no other text, one object per case in the order given:
{"id": "T05", "c1": "pass|fail", "c1_why": "<one sentence>", "c2": "pass|fail", "c2_why": "<one sentence>", "c3": "pass|fail", "c3_why": "<one sentence>", "c4": "pass|fail", "c4_why": "<one sentence>"}

===== RUBRIC =====
# Rubric: what makes a good Edge Case Hunter reply

Milestone 3. Revised after two-scorer calibration on 17 December 2026 (see "Revisions" below).

**What to score:** any assistant reply in a conversation about an e-commerce feature, including the follow-ups after "next edge case". Replies to off-topic messages are out of scope.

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

Five replies, scored independently with the **draft** rubric by Claude and by Codex (standing in for a classmate). The full reply texts are in `experiments/rubric/replies.json`, and each score's one-line reason is in `scores_claude.json` and `scores_codex.json` in the same folder. Claude's scores were committed before Codex scored.

| Reply | Feature | C1 Format | C2 Specific & new | C3 Decision + suggestion | C4 Honest & proportionate | Total (Claude / Codex) |
|---|---|---|---|---|---|---|
| R1 | free delivery | pass / pass | pass / pass | fail / fail | pass / pass | 3 / 3 |
| R2 | free delivery | pass / **fail** | pass / pass | fail / fail | pass / **fail** | 3 / 1 |
| R3 | buy-one-get-one | pass / pass | pass / pass | fail / fail | fail / fail | 2 / 2 |
| R4 | buy-one-get-one | pass / pass | pass / pass | pass / pass | pass / pass | 4 / 4 |
| R5 | loyalty scheme | pass / pass | pass / pass | pass / **fail** | pass / **fail** | 4 / 2 |

Cells read Claude / Codex, and bold marks a disagreement. The scorers agreed on 16 of 20 scores (80%). By criterion, the disagreements were: C1 1, C2 0, C3 1, C4 2.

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


===== CASES (JSON) =====
[
 {
  "id": "T05",
  "conversation": [
   {
    "role": "user",
    "content": "We're adding a 15% student discount, verified through a student ID service."
   },
   {
    "role": "assistant",
    "content": "Student discounts: a great way to build brand loyalty, but a logistical nightmare if the verification layer isn't airtight. \n\nI'll assume for now that the verification happens via a third-party API (like SheerID or UNiDAYS) and that the discount is applied as a single coupon code or a triggered rule at the checkout stage. One major ambiguity: I'm not sure if this discount is stackable with other existing promotions (e.g., seasonal sales) or if it can be applied to gift cards or shipping costs.\n\n- **Scenario:** A student verifies their status and applies the 15% discount to an order. After the order is placed, they return one item from a multi-item basket, but the remaining items are still above the threshold that triggered a free delivery or a different promotion.\n- **Risk:** Under-refunding the customer or, more likely, the customer \"gaming\" the system by returning items to trigger multiple discounts, resulting in a higher total discount percentage than the intended 15%.\n- **Impact:** Medium\n- **Question:** When a partial return occurs on a discounted student order, how is the refund value calculated?\n- **Suggested answer:** Calculate the refund based on the *proportionate* price actually paid for that specific item (including the 15% reduction), not the original RRP. If the remaining order total falls below a free-shipping threshold because of the return, the shipping cost originally paid should not be refunded. This maintains the integrity of your margins.\n\nShall we move on to the next edge case?"
   }
  ]
 },
 {
  "id": "T06",
  "conversation": [
   {
    "role": "user",
    "content": "Customers can pre-order trainers that launch next month."
   },
   {
    "role": "assistant",
    "content": "Pre-orders: a brilliant way to gauge demand, but a logistical minefield for your warehouse and customer service teams. I'll assume for now that the \"launch date\" is a fixed target and that payment is taken at the time of the pre-order.\n\nOne immediate ambiguity: Is the customer informed of the exact shipping date, or just a vague \"next month\" window? That distinction is vital for managing expectations.\n\n- **Scenario:** A customer pre-orders a pair of trainers for a specific event (e.g., a marathon or a birthday) based on a promised launch date, but the manufacturer delays the shipment by two weeks.\n- **Risk:** High volumes of \"Where is my order?\" enquiries, increased customer service costs, and potential chargebacks or refund requests if the delay misses the customer's required window.\n- **Impact:** Medium\n- **Question:** If a pre-order is delayed beyond the expected launch window, do we proactively notify the customer, and do we offer an automated compensation (e.g., a discount code or shipping refund) to prevent cancellation?\n- **Suggested answer:** Yes to both. Proactive communication reduces the load on your support team, and a small \"patience token\" (like 10% off their next order) is significantly cheaper than the cost of processing a full refund and losing a customer for life.\n\nShall we move on to the next edge case?"
   }
  ]
 },
 {
  "id": "T07",
  "conversation": [
   {
    "role": "user",
    "content": "We're adding gift wrapping for £3 per item."
   },
   {
    "role": "assistant",
    "content": "Gift wrapping: a lovely way to add a premium feel, but a logistical headache if the math or the logic isn't watertight. \n\nI'll assume for now that the £3 charge is a fixed fee per SKU added to the basket, and that this is a service applied at the point of order, not a physical product being stocked.\n\nOne immediate ambiguity: Does \"per item\" mean per unique product (SKU) or per physical unit? If I buy three of the same mug, am I paying £3 or £9? I will assume it is **per physical unit** for the following case.\n\n- **Scenario:** A customer adds 10 items to their basket, all with gift wrapping selected, then applies a \"10% off total basket\" promotional code. \n- **Risk:** Margin erosion or incorrect tax calculation if the discount is applied to the service fee rather than just the product price.\n- **Impact:** Medium\n- **Question:** Is the gift wrapping fee a \"taxable service\" subject to the same promotional discounts as the products, and is it included in the base for any percentage-based discounts?\n- **Suggested answer:** No. Keep service fees (like gift wrapping or delivery) outside the scope of product-level discount codes. This prevents \"discount stacking\" where a customer inadvertently reduces the cost of your service overheads.\n\nShall we move on to the next edge case?"
   }
  ]
 },
 {
  "id": "T08",
  "conversation": [
   {
    "role": "user",
    "content": "We'll match any competitor's lower price if a customer shows us within 7 days of buying."
   },
   {
    "role": "assistant",
    "content": "Price matching: a brilliant lever for customer loyalty, but a potential nightmare for your margins and accounting teams if not strictly gated.\n\nI'll assume \"showing us\" means a customer provides a URL or a digital proof via a customer service portal or a dedicated form, and that the competitor must be a direct, authorised retailer of the exact same SKU.\n\n- **Scenario:** A customer buys a high-end coffee machine at full price, then finds it significantly cheaper on a third-party marketplace (e.g., an unverified seller on Amazon or eBay) within the 7-day window.\n- **Risk:** You unintentionally subsidise a \"grey market\" seller or a much lower-quality refurbished version, eroding your margin to actually negative levels.\n- **Impact:** Medium\n- **Question:** Does the price match policy apply only to \"authorised retailers\" of the same product, or does it extend to any lower price found online, including marketplaces?\n- **Suggested answer:** Limit it to \"authorised, reputable retailers of identical, new-in-box stock.\" This protects your margins and ensures you aren't competing against scammers or used goods.\n\nShall we move on to the next edge case?"
   }
  ]
 },
 {
  "id": "E03",
  "conversation": [
   {
    "role": "user",
    "content": "We're running a 2-hour flash sale: 40% off everything."
   },
   {
    "role": "assistant",
    "content": "Flash sales: the high-adrenaline, high-risk darling of e-commerce. I’ll assume your 40% discount is applied automatically at the basket level and that the sale is triggered by a specific timestamp on your server.\n\nOne major ambiguity: You haven't specified if this discount applies to \"everything\" inclusive of shipping costs, or if it's strictly on the product SKU price. I'll assume it's on the product price for now.\n\n- **Scenario:** A customer adds a high-value item to their basket at 11:59 (one minute before the sale ends), but they don't complete the checkout until 12:05.\n- **Risk:** Customer frustration and brand damage. The customer expects the sale price because they \"started\" the journey during the window, but the system denies it at the final click.\n- **Impact:** Medium\n- **Question:** Does the sale price lock in at the moment the item is added to the basket, or at the moment the order is successfully placed?\n- **Suggested answer:** The price must be locked at the moment of the successful transaction (payment capture). If you lock it at the \"add to basket\" stage, you risk customers \"stockpiling\" items in baskets to use during sales, potentially skewing your real-time stock availability and leading to price discrepancies during checkout.\n\nShall we move on to the next edge case?"
   },
   {
    "role": "user",
    "content": "Yes, next edge case please."
   },
   {
    "role": "assistant",
    "content": "Since we are dealing with a high-velocity, time-sensitive event, we need to look at the mechanics of the actual discount application.\n\n- **Scenario:** A customer is browsing the site at 1:59 (one minute before the sale ends). They add three items to their basket. At 2:01, the sale officially ends. The customer proceeds to the checkout page, but the 40% discount disappears before they hit \"Pay Now\".\n- **Risk:** Significant increase in basket abandonment and a surge in Customer Support tickets. Customers feel \"robbed\" by a technicality, even if the sale window has technically closed.\n- **Impact:** High\n- **Question:** Will you implement a \"grace period\" for active baskets, or will the price revert strictly to the original MSRP the moment the server clock hits the end time?\n- **Suggested answer:** Implement a 10-15 minute \"grace period\" for customers who have already reached the checkout/payment stage. This prevents the \"vanishing discount\" phenomenon. If the system is too rigid, you’ll spend more on customer service compensation (refunds/vouchers) than you saved by ending the sale on the dot.\n\nShall we move on to the next edge case?"
   },
   {
    "role": "user",
    "content": "Next one please."
   },
   {
    "role": "assistant",
    "content": "Let's look at the interaction between your flash sale and your existing promotional logic. Most sites aren't a blank slate; they usually have existing rules running in the background.\n\nI'll assume that \"40% off everything\" is a site-wide rule that might conflict with existing coupon codes or \"Buy One Get One Free\" (BOGOF) offers.\n\n- **Scenario:** A customer has a valid 10% \"Welcome\" discount code, or there is a \"Buy 2, Get 1 Free\" promotion already active on a specific range of clothing. They apply the 40% flash sale discount.\n- **Risk:** Massive margin erosion. If the system \"stacks\" these discounts (e.g., 40% off + 10% off), you might end up selling items at a loss. Conversely, if the system prevents any other discount from being used, you may violate the terms of your existing loyalty or marketing programmes.\n- **Impact:** High\n- **Question:** Does the 40% flash sale discount \"stack\" with other active promotions and coupon codes, or does it act as a \"single-discount-only\" rule?\n- **Suggested answer:** The flash sale should be a \"non-stackable\" event. The system should be configured to either: \n    1. Automatically choose the best price for the customer (to ensure satisfaction), OR \n    2. Explicitly state in the T&Cs that \"This offer cannot be combined with any other discount or promotion.\" \n    I recommend the latter to protect your margins, but ensure your checkout logic prevents a customer from applying a 10% code on top of the 40% reduction.\n\nShall we move on to the next edge case?"
   }
  ]
 },
 {
  "id": "E04",
  "conversation": [
   {
    "role": "user",
    "content": "We sell in the UK and Ireland. Free delivery over 50, in pounds or euros."
   },
   {
    "role": "assistant",
    "content": "Free delivery over £50 or €50. It sounds simple on a slide deck, but currency conversion and threshold logic are classic breeding grounds for margin erosion.\n\nI'll assume your system calculates the threshold based on the customer's selected currency and that you have a fixed exchange rate or a real-time feed governing the \"value\" of the basket.\n\n- **Scenario:** A customer in Ireland switches their currency from GBP to EUR mid-session, or enters a basket worth the equivalent of £49.99 but shows as €58.50 due to exchange rate fluctuations.\n- **Risk:** You may inadvertently grant free delivery to orders that don't actually meet the real-world value threshold, or conversely, frustrate customers by charging delivery on a basket they perceive to be \"over the limit.\"\n- **Impact:** Medium\n- **Question:** Is the £50/€50 threshold a \"hard\" rule based on the currency displayed, or is there a single underlying base value (e.g., in GBP) that the system checks against regardless of the customer's view?\n- **Suggested answer:** Use a \"hard\" rule based on the currency displayed (i.e., if the basket shows €50.00 or more, delivery is free). While this creates tiny fluctuations in margin based on exchange rates, it is the only way to prevent customer service complaints and \"price math\" frustration at checkout.\n\nShall we move on to the next edge case?"
   }
  ]
 },
 {
  "id": "E05",
  "conversation": [
   {
    "role": "user",
    "content": "Christmas orders get a 60-day returns window instead of 30."
   },
   {
    "role": "assistant",
    "content": "Christmas orders: a generous gesture for the customer, but a nightmare for inventory forecasting and warehouse planning. \n\nI'll assume \"Christmas orders\" refers to any order placed between 1st December and 24th December inclusive, and that the 60-day window begins from the date of delivery, not the date of purchase. I also assume the standard 30-day policy applies to all other orders.\n\n- **Scenario:** A customer places an order on 23rd December (qualifying for 60 days) but the delivery is delayed by the courier and doesn't arrive until 5th January.\n- **Risk:** The customer's return window is pushed into mid-March, potentially clashing with your standard seasonal stock clearances or the end of your financial quarter, leaving you with \"dead\" stock you can't clear.\n- **Impact:** Medium\n- **Question:** Does the 60-day clock start on the 'Order Date' or the 'Delivery Date'? \n- **Suggested answer:** The 'Delivery Date'. From a customer experience perspective, a person cannot return something they haven't received. However, you must ensure your system can distinguish between the two dates to avoid manual overrides by customer service.\n\nShall we move on to the next edge case?"
   },
   {
    "role": "user",
    "content": "Next edge case please."
   },
   {
    "role": "assistant",
    "content": "Right, let's look at the overlap. \n\n- **Scenario:** A customer places a \"standard\" order on 28th December (outside your Christmas window) but it arrives late, or they place a \"Christmas\" order on 24th December that is delivered on 2nd January. Then, they attempt a return in late February.\n- **Risk:** A \"collision\" of logic. If your system calculates the return window based on a hardcoded date range rather than a dynamic calculation applied at the moment of delivery, you'll either reject valid returns (causing a CS headache) or accidentally grant 60 days to an order that was placed in January.\n- **Impact:** Medium\n- **Question:** How does the system identify which orders qualify for the extension? Is it based on the *transaction date* or a specific *marketing tag* attached to the order?\n- **Suggested answer:** It should be based on the **transaction date**. If the order was placed between 1st Dec and 24th Dec, the logic for the extended window should be hard-coded to that specific order. This prevents a customer who bought something on 2nd January from trying to claim the \"Christmas\" window.\n\nShall we move on to the next edge case?"
   }
  ]
 },
 {
  "id": "F04",
  "conversation": [
   {
    "role": "user",
    "content": "Tiered discount: 10% off orders over £100, 20% off orders over £200."
   },
   {
    "role": "assistant",
    "content": "Tiered discounts: a classic way to boost Average Order Value (AOV), but they can become a mathematical headache once you move past the simple \"add to basket\" stage.\n\nI'll assume these discounts are applied to the subtotal of eligible items and that they can be combined with other promotions unless you tell me otherwise. One ambiguity I see immediately: does \"over £100\" mean £100.01, or is £100.00 included? I will assume it is inclusive (i.e., £100 and above).\n\n- **Scenario:** A customer has £205 worth of items in their basket. They apply a single-use \"Welcome\" voucher for £10. This brings their subtotal down to £195.\n- **Risk:** The customer falls below the £200 threshold for the 20% tier, but the system might have already \"locked in\" the 20% discount based on the initial value, or conversely, it might strip the 20% discount entirely, leaving them with a higher total than expected.\n- **Impact:** High (leads to customer frustration and abandoned carts at the final click).\n- **Question:** Should the tiered discount be calculated based on the *gross* subtotal (before other vouchers) or the *net* subtotal (after all other discounts/vouchers are applied)?\n- **Suggested answer:** Calculate based on the *net* subtotal. It is much cleaner for your margins and prevents customers from \"gaming\" the system to hit a higher tier using a small voucher. If a voucher pushes them below a threshold, the discount tier should automatically recalculate.\n\nShall we move on to the next edge case?"
   }
  ]
 },
 {
  "id": "F05",
  "conversation": [
   {
    "role": "user",
    "content": "We're letting customers split payment between PayPal and a card."
   },
   {
    "role": "assistant",
    "content": "Split payments: a customer favourite that often leads to a reconciliation headache for the finance team. I'll assume the total order value is being split between the two methods at the point of checkout, and that the card transaction is the \"remainder\" or a specific amount chosen by the user.\n\nOne ambiguity I've noted: Is the user choosing the split (e.g., \"Pay £10 with PayPal and the rest with card\"), or is the system forcing a specific order (e.g., \"Use all available PayPal funds, then use the card for the rest\")? I've proceeded assuming a user-defined split.\n\n- **Scenario:** A customer completes a split payment (e.g., £20 PayPal / £30 Card), but the PayPal transaction is flagged or fails during the final step, while the card transaction succeeds (or vice versa).\n- **Risk:** You might end up with a \"partial payment\" state where the order is marked as 'Paid' in your system despite one method failing, or you charge the customer for only half the order without a clear way to recover the balance.\n- **Impact:** High\n- **Question:** If one part of the split payment fails, does the entire transaction roll back, or do you attempt to retry only the failed portion? \n- **Suggested answer:** Roll back the entire transaction. It is much cleaner to treat a split payment as a single atomic unit. If one part fails, the whole order fails. This prevents \"orphan\" payments and keeps your orders and accounting in sync. Retrying only one part can lead to messy UX where a customer thinks they've paid, but the order is actually stuck in a \"partially paid\" limbo.\n\nShall we move on to the next edge case?"
   }
  ]
 }
]
