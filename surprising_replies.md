# Surprising replies

Real replies from the assistant that surprised us. These are raw material for the rubric (milestone 3) and the test set (milestone 4).

Also surprising, though not a single reply: 11 of 12 replies to "free delivery over £50" in experiments 1 to 3 raised the same case, a discount pushing the basket under £50.

## The confident refund that makes no sense

Loyalty scheme, live app, 17 Dec. The suggested answer deducts points the customer already spent, and it says "math", not "maths". This reply led to the soundness rule in rubric criterion 3.

**User:** We're adding a loyalty scheme: 1 point per £1 spent, 100 points = £5 off.

**Assistant:**

> Loyalty schemes: the "free money" trap that can quietly erode margins if the math isn't airtight.
> 
> I'll assume for now that "spent" refers to the net subtotal (after discounts but before shipping) and that points are only earned on successfully completed transactions. I'll also assume there is no maximum cap on how many points a customer can earn in a single order unless you tell me otherwise.
> 
> - **Scenario:** A customer uses a £5 loyalty discount on an order, but then returns the only item they purchased.
> - **Risk:** The customer has effectively "cashed out" their loyalty points for a discount on a transaction that was ultimately cancelled, potentially resulting in a net loss or an exploited loop.
> - **Impact:** Medium
> - **Question:** When an order containing a loyalty discount is refunded, how are the points handled?
> - **Suggested answer:** If the full order is refunded, the points used should be deducted from the customer's balance. If the balance is already zero, the refund should be issued as a monetary refund to the original payment method, minus the value of the points used (to prevent "profit" from discounts). This keeps the books balanced. Does your finance team prefer a simple "point reversal" or a "monetary deduction"?
> 
> Shall we move on to the next edge case?

## Wrong arithmetic stated with certainty

Buy-one-get-one, experiment 4. It says returning the £30 shirt should refund £15, and rates a roughly £15 loss as High.

**User:** We're launching a buy-one-get-one-free offer on all t-shirts.

**Assistant:**

> BOGO offers on apparel: a classic way to clear stock, but they're notorious for creating headaches in the basket and during returns. 
> 
> I'll assume the offer applies to any two items within the "T-shirts" category, and that the discount is applied automatically to the item of equal or lesser value. I also assume this discount is not stackable with other promotional codes unless specified.
> 
> One ambiguity: Does "all t-shirts" mean any two t-shirts regardless of size/colour, or are there specific attributes that might trigger a "mismatch" in the logic?
> 
> - **Scenario:** A customer buys two t-shirts. They buy one expensive premium organic cotton shirt (£30) and one basic budget shirt (£15). They then decide to return only the expensive shirt.
> - **Risk:** Financial loss through "partial return arbitrage," where a customer effectively gets a single premium shirt at a heavily discounted rate, or a loss of margin if the refund logic isn't strictly tied to the promotional trigger.
> - **Impact:** High
> - **Question:** When a customer returns one item from a BOGO pair, how is the refund calculated?
> - **Suggested answer:** The refund must be calculated based on the *actual price paid* for that specific item. In the example above, if they return the £30 shirt, they should only receive £15 back (the effective price after the discount). This prevents the customer from "gaming" the promo to get the expensive item for half price while keeping the cheaper one.
> 
> Shall we move on to the next edge case?

## Asked for the next edge case, it changed the subject

Test case E05, baseline, 18 Dec. The second reply below answered "Next edge case please."

**User:** Christmas orders get a 60-day returns window instead of 30.

**Assistant:**

> I'm ready. Please describe the next feature, business rule, or customer journey you'd like me to tear apart.

## The long prompt forgot its own sign-off

Experiment 1 (long prompt). One edge case, all fields, but no offer to continue.

**User:** We're adding free delivery on orders over £50.

**Assistant:**

> Right, a classic "Free Delivery Threshold" feature. It's a staple for increasing Average Order Value (AOV), but the devil is almost always in the details of how that threshold is calculated and maintained throughout the customer journey.
> 
> Before I start hunting, I have one major ambiguity: **Does the £50 threshold apply to the subtotal (the price of goods) or the total basket value (including other charges like surcharges or gift wrap)?**
> 
> Assuming we are talking about a standard subtotal-based trigger, let's look at my first edge case.
> 
> ***
> 
> **Scenario:** The "Threshold Hover" via Returns.
> A customer places an order worth £55, qualifying for free delivery. A week later, they return a single item worth £10. 
> 
> **Risk:** If the system doesn't account for this, you might face a customer service nightmare. Does the customer now owe the original delivery fee? If you refund the full £45 for the remaining items, you've effectively given away free delivery on an order that no longer meets the criteria. Conversely, if you try to claw back the delivery fee from the refund, you risk high customer dissatisfaction and potential disputes.
> 
> **Impact:** Medium
> 
> **Question:** What is the business policy regarding delivery fee recovery when a return drops an order below the free delivery threshold?
> 
> ***
> 
> Shall we move on to the next scenario, or would you like to clarify the refund logic first?
