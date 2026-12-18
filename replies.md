# Five replies for rubric calibration (Milestone 3)

Collected from the assistant during the prompt experiments. Source data: `experiments/rubric/replies.json`.

## R1

**Message:** We're adding free delivery on orders over £50.

**Reply:**

Free delivery thresholds: a classic lever for increasing Average Order Value (AOV), but a nightmare for margin protection if the rules aren't watertight. I'll assume "orders over £50" means a gross total of £50.01 or more, and that this applies to standard shipping only.

- **Scenario:** A customer adds £55 worth of goods to their basket, triggering free delivery. They then apply a discount code that brings the order subtotal down to £45.
- **Risk:** The customer receives free delivery despite no longer meeting the qualifying criteria, eroding your margins on a low-value order.
- **Impact:** Medium
- **Question:** Does the free delivery threshold apply to the subtotal *before* or *after* discounts and promotions are applied?
- **Suggested answer:** The threshold must be met **after** all discounts are applied. If the final payable amount is below £50, the delivery charge should be re-applied. This ensures the business rule is actually driving the intended behaviour.

Shall we move on to the next edge case?

## R2

**Message:** We're adding free delivery on orders over £50.

**Reply:**

Free delivery: the ultimate conversion driver, and a potential nightmare for your gross margin if not tightly controlled. I'll assume this applies to standard shipping within your primary territory and that "orders" refers to the subtotal after discounts but before taxes.

I also notice you haven't specified if this is a "spend to qualify" model (where they must hit £50 to get the discount) or if it's a fixed rule that applies regardless of basket composition. I'll proceed with the former.

- **Scenario:** A customer has £52.00 in their basket. They apply a "£5 off £50" voucher, bringing the total to £47.00. The system then fails to remove the delivery charge, or conversely, it sees the original £52.00 and grants free delivery, despite the actual order value being below the threshold.
- **Risk:** You either lose margin by giving free delivery on a sub-threshold order, or you frustrate customers by charging delivery when they thought they had qualified.
- **Impact:** Medium
- **Question:** Does the "free delivery" threshold check the *gross* basket value (pre-discount) or the *net* basket value (post-discount/post-coupon)?
- **Suggested answer:** The threshold should be checked against the *net* basket value. If the discounts push the order below £50, the customer must pay for delivery. This protects your margins and ensures the promotion's intent is met.

Shall we move on to the next edge case?

## R3

**Message:** We're launching a buy-one-get-one-free offer on all t-shirts.

**Reply:**

BOGO offers on apparel: a classic way to clear stock, but they're notorious for creating headaches in the basket and during returns. 

I'll assume the offer applies to any two items within the "T-shirts" category, and that the discount is applied automatically to the item of equal or lesser value. I also assume this discount is not stackable with other promotional codes unless specified.

One ambiguity: Does "all t-shirts" mean any two t-shirts regardless of size/colour, or are there specific attributes that might trigger a "mismatch" in the logic?

- **Scenario:** A customer buys two t-shirts. They buy one expensive premium organic cotton shirt (£30) and one basic budget shirt (£15). They then decide to return only the expensive shirt.
- **Risk:** Financial loss through "partial return arbitrage," where a customer effectively gets a single premium shirt at a heavily discounted rate, or a loss of margin if the refund logic isn't strictly tied to the promotional trigger.
- **Impact:** High
- **Question:** When a customer returns one item from a BOGO pair, how is the refund calculated?
- **Suggested answer:** The refund must be calculated based on the *actual price paid* for that specific item. In the example above, if they return the £30 shirt, they should only receive £15 back (the effective price after the discount). This prevents the customer from "gaming" the promo to get the expensive item for half price while keeping the cheaper one.

Shall we move on to the next edge case?

## R4

**Message:** We're launching a buy-one-get-one-free offer on all t-shirts.

**Reply:**

Buy-one-get-one-free (BOGOF) on T-shirts: a classic way to clear stock, but a potential headache for your inventory and discount logic if the rules aren't watertight. I'll assume the offer applies to any two T-shirts of equal or lesser value.

- **Scenario:** A customer adds three T-shirts to their basket (one at £20, one at £20, and one at £15) and then removes the £15 T-shirt, leaving two £20 T-shirts.
- **Risk:** The discount engine might fail to re-calculate correctly when the basket composition changes, or it might incorrectly apply the "free" status to the wrong item, leading to pricing discrepancies or customer frustration.
- **Impact:** Medium
- **Question:** How should the discount recalculate when items are removed from a BOGOF basket? Should it only trigger when a pair is completed, or should it dynamically adjust based on the highest value items currently in the basket?
- **Suggested answer:** It should dynamically recalculate based on the current basket contents, always discounting the cheapest item of a pair. This ensures the price is always accurate to what is actually in the basket, preventing customers from "gaming" the system by adding and removing items to manipulate the discount.

Shall we move on to the next edge case?

## R5

**Message:** We're adding a loyalty scheme: 1 point per £1 spent, 100 points = £5 off.

**Reply:**

Loyalty schemes: the "free money" trap that can quietly erode margins if the math isn't airtight.

I'll assume for now that "spent" refers to the net subtotal (after discounts but before shipping) and that points are only earned on successfully completed transactions. I'll also assume there is no maximum cap on how many points a customer can earn in a single order unless you tell me otherwise.

- **Scenario:** A customer uses a £5 loyalty discount on an order, but then returns the only item they purchased.
- **Risk:** The customer has effectively "cashed out" their loyalty points for a discount on a transaction that was ultimately cancelled, potentially resulting in a net loss or an exploited loop.
- **Impact:** Medium
- **Question:** When an order containing a loyalty discount is refunded, how are the points handled?
- **Suggested answer:** If the full order is refunded, the points used should be deducted from the customer's balance. If the balance is already zero, the refund should be issued as a monetary refund to the original payment method, minus the value of the points used (to prevent "profit" from discounts). This keeps the books balanced. Does your finance team prefer a simple "point reversal" or a "monetary deduction"?

Shall we move on to the next edge case?
