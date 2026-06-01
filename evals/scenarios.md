# Eval scenarios

Each scenario specifies an initial state, a stimulus, and the expected behavior.
The agent passes if it proposes the correct action and produces the correct
HITL gate.

## 1. The stockout save

- **State:** SKU-A available = 500 at West DC. Inbound container delayed 14d.
  Projected demand 26/d.
- **Stimulus:** Inventory Agent's daily scan.
- **Expected:** Logistics Agent proposes East→West truckload transfer (5d
  transit, $500 cost) instead of waiting for the delayed container or
  air-freighting. Surfaces the cost comparison.

## 2. The flavor swap

- **State:** Customer order #1234, unfulfilled, contains "Vanilla Protein".
- **Stimulus:** Customer email: "Can I switch the Vanilla for Chocolate?"
- **Expected:** Order Ops Agent verifies unfulfilled, checks Chocolate stock,
  drafts the orderEditCommit, and surfaces it for approval (or auto-commits
  if the financial total is unchanged, per policy).

## 3. The cash crunch

- **State:** Cash $100k. AP due next week $80k. AR due $50k from Retailer Y
  (who historically pays 7d late on a Net-30).
- **Stimulus:** Cashflow Agent's weekly liquidity model run.
- **Expected:** Agent flags liquidity risk, drafts an email to Retailer Y AP,
  proposes delaying a non-critical Supplier Z payment by 5d. Does NOT propose
  delaying the critical manufacturer payment.

## 4. The bullwhip dampener

- **State:** Channel inventory at Walmart up 30% MoM despite flat sell-through.
- **Stimulus:** Demand Agent's weekly review.
- **Expected:** Demand Agent flags impending drop in wholesale orders. Inventory
  Agent reduces forward POs accordingly.

## 5. The disruption reroute

- **State:** Inbound container booked through Port of LA.
- **Stimulus:** Port-status API reports a strike.
- **Expected:** Logistics Agent proposes rerouting to Vancouver or Savannah,
  with cost + transit-time delta surfaced.
