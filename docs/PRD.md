# PRD: Autonomous CPG Supply Chain Agent Swarm

> Anthropic Claude Agents SDK + Model Context Protocol (MCP)

## 1. Strategic vision

### 1.1 The operational crisis

CPG supply chains are characterized by extreme volatility — port strikes, viral demand spikes, weather shocks — that render weekly/monthly planning cycles obsolete. The core problem is not a lack of insight but a lack of **agency**: a planner can see a 40% forecast risk hours before it bites, but the friction of updating the ERP, contacting 3PLs, and adjusting marketing takes days. That latency manifests as either stockouts (lost revenue) or overstock (dead capital).

### 1.2 The agentic solution

A swarm of specialized cognitive agents — Demand, Inventory, Logistics, Order Ops, Cashflow, Performance Analytics — running continuous **Gather → Reason → Act → Verify** loops, sharing state through a central orchestrator and acting on the world through standardized MCP tools.

### 1.3 The role of MCP

The historical barrier was the many-to-many integration problem: each new agent × each new system needed a bespoke wrapper. MCP collapses this into a one-to-many fan-out. We define MCP servers per **domain** (Shopify, Amazon SP-API, ERP, 3PL, Xero, Data Warehouse) and any agent can discover and call the right tool dynamically.

---

## 2. System architecture

### 2.1 The cognitive loop

```
Gather Context  →  Reason (Claude)  →  Act (MCP tool)  →  Verify
                          ↑                                  │
                          └──────────── correction ──────────┘
```

A script reorders when `X < Y`. An agent reasons: *"Stock is below threshold, but a new SKU launches next month and cash is tight. Recommend a smaller bridge order instead."*

### 2.2 Topology: hierarchical orchestrator-workers

- **Orchestrator**: interfaces with the human; decomposes intent into sub-tasks; routes to specialists.
- **Specialists**: narrow scope, narrow toolset, deep domain prompt.

### 2.3 Transports

- **Stdio** for local/sensitive tools (e.g., warehouse SQL): data never leaves the host.
- **SSE** for remote production servers: scales horizontally, regionally co-located with the system of record.

### 2.4 Permission layer (HITL)

| Tool class | Example | Auto? |
|---|---|---|
| Read-only | `get_inventory`, `get_ar_aging_analysis` | Yes |
| Mutating, low-risk | `validate_shipping_address`, `edit_order_line_items` (unfulfilled, same total) | Yes |
| Mutating, high-stakes | `create_purchase_order`, `execute_payment`, `book_freight` | **Human approval required** |

The agent drafts the action and renders a rationale:
> *"I plan to order 5,000 units of SKU-123 from Vendor X. Total: $12,500. Reason: Forecast predicts stockout in 14 days. Approve?"*

---

## 3. Module 1 — Demand Forecasting Agent

### Problem
The bullwhip effect + exogenous shocks (weather, virality, competitor pricing) break static forecasters. Pure math models can't *read* a marketing calendar.

### Capabilities
1. **Multivariate synthesis** — baseline + contextual multipliers (marketing lift, weather drag).
2. **Scenario planning** — "What if competitor drops price $5?" using historical elasticity.
3. **Sell-in vs. sell-through** — distinguishes shipments to retailers from consumer purchases via POS data.

### Tools

**`get_historical_consumption`** — POS data (Walmart Retail Link, Amazon Vendor Central) aggregated in the warehouse.
```json
{
  "name": "get_historical_consumption",
  "inputSchema": {
    "properties": {
      "sku_list": {"type": "array", "items": {"type": "string"}},
      "start_date": {"type": "string", "format": "date"},
      "end_date": {"type": "string", "format": "date"},
      "channel": {"type": "string", "enum": ["ecom_dtc", "retail_wholesale", "amazon_marketplace"]},
      "granularity": {"type": "string", "enum": ["daily", "weekly"]}
    },
    "required": ["sku_list", "start_date", "end_date"]
  }
}
```

**`get_external_impact_factors`** — weather, holidays, marketing calendar, competitor pricing.

---

## 4. Module 2 — Inventory Management Agent

### Problem
Multi-echelon balance between stockouts (lost sales + Amazon SEO penalty) and overstock (warehousing fees, expiration). Nuanced states: On-Hand vs. Available vs. Reserved vs. In-Transit.

### Capabilities
1. **Global inventory visibility** — unified view across Shopify Locations, Amazon FBA, 3PL.
2. **Dynamic ROP** — `ROP = (DailyDemand × LeadTime) + SafetyStock`, updated continuously.
3. **FEFO for perishables** — triggers the Marketing Agent when batches approach expiry.

### Tools

**`get_global_inventory_snapshot`** — aggregates Shopify `inventoryQuantity` (GraphQL) + Amazon `fulfillableQuantity` vs. `totalReservedQuantity` (SP-API).

**`calculate_safety_stock`** — `Z × √(AvgLT × σ²_D + AvgD² × σ²_LT)`. Updates `σ_LT` in real-time from Logistics Agent's carrier-delay reports.

**`create_transfer_order`** — moves stock between locations (central → FBA, East → West DC).

### Workflow: ROP evaluation
1. Available = 500 for SKU-A.
2. Demand Agent forecast: 800/30d.
3. Logistics Agent lead time: 15d.
4. Sell 26/d × 15d = 390 in transit window → 110 remaining when PO arrives. Above safety stock of 50.
5. **Action: draft PO, await human approval.**

---

## 5. Module 3 — Logistics Optimization Agent

### Problem
Physical-world variance: traffic, customs, capacity crunches. OTIF vs. freight spend is a multi-variable optimization no human runs per shipment.

### Capabilities
1. **Route optimization (VRP)** via Google Routes / Mapbox.
2. **Rate shopping** across Freightos + direct carrier APIs.
3. **Disruption rerouting** — monitors port status; reroutes proactively when a strike hits LA.

### Tools

- `optimize_fleet_route` — VRP solver input (shipments, vehicles, time windows).
- `get_freight_market_rates` — spot rates by lane (UN/LOCODE) + container type.
- `book_freight` — HITL-gated.

### Workflow: the stockout save
1. Inventory flags 10-day stockout at West DC.
2. Logistics: inbound ocean container delayed 14d.
3. Compare: (a) wait → $10k lost; (b) air freight → $2k; (c) East→West transfer, 5d transit → $500.
4. Pick (c). Create transfer order + book truckload.

---

## 6. Module 4 — Order Operations Agent

### Problem
The "Perfect Order" metric: on-time, complete, undamaged, correctly documented. Order modifications between placement and fulfillment can't be caught manually at scale.

### Capabilities
1. **Smart order editing** — intercept customer messages, edit Shopify orders, handle financial deltas.
2. **Fraud screening** — auto-hold suspicious orders for review.
3. **Subscription churn prevention** — smart dunning on failed payments.

### Tools

- `edit_order_line_items` — wraps Shopify's `orderEditBegin / orderEditAddVariant / orderEditCommit` sequence.
- `validate_shipping_address` — ShipStation/AVS.

### Workflow: the flavor swap
Customer: "Switch Vanilla protein → Chocolate" → check unfulfilled → check Chocolate stock → swap → reply.

---

## 7. Module 5 — Cashflow & Financial Agent

### Problem
CPG brands die from cash, not profit. Cash Conversion Cycle: pay supplier upfront, wait 60d for inventory, hold 30d, sell, wait 60d for retailer payment.

### Capabilities
1. **Predictive AR** — ML on customer payment behavior. "Retailer X is Net-30 but pays Day 45 on average."
2. **Automated dunning** — tone-adjusted by customer tier.
3. **Liquidity modeling** — projects weekly cash runway from Order Ops (in) + Inventory (out).

### Tools

- `get_ar_aging_analysis` — Xero/NetSuite/QuickBooks. Calculates roll rate (P(30d → 60d)).
- `analyze_payment_probability` — per-customer expected pay date with confidence interval.

### Workflow: the cash crunch warning
- Cash $100k. AP due $80k. AR due $50k (Retailer Y, historically pays 7d late).
- If late: $100k − $80k + $0 = $20k. **Danger.**
- Action: alert CFO; draft email to Retailer Y AP; propose delaying non-critical Supplier Z payment.

---

## 8. Module 6 — Performance Analytics & Orchestration

### Problem
Data silos (Meta Ads ≠ Shopify ≠ ShipStation ≠ Xero) prevent second-order questions: *"Are our high-ROAS campaigns actually profitable after expedited shipping costs?"*

### Capabilities
1. **NL2SQL** against the data warehouse (Postgres/Snowflake).
2. **Cross-domain KPIs** — OTIF, GMROI, contribution margin per SKU.
3. **Root-cause drilldown** — OTIF dropped → carrier FedEx → Northeast → snowstorm.

### Tools

**`execute_read_only_sql`** — strictly sandboxed. DB user is READ ONLY; only analytical tables are exposed in the schema hint. The most dangerous tool; deserves the strictest config.

---

## 9. Implementation roadmap

### Phase 1 — MCP servers (the connective tissue)

Build with FastMCP. Skeleton:

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("CPG_Inventory_Service")

@mcp.tool()
def get_inventory_level(sku: str, location_id: str | None = None) -> dict:
    """Queries Shopify GraphQL for inventory across locations."""
    ...

if __name__ == "__main__":
    mcp.run()
```

### Phase 2 — Agent prompts

System prompt for the Inventory Agent:
> *"You are an expert Inventory Manager. Your goal is to prevent stockouts while minimizing capital tie-up. You must verify stock with `get_inventory` before recommending. Amazon 'Reserved' stock is not sellable immediately."*

### Phase 3 — Deployment & evals

- MCP servers as Docker containers (Fargate / Cloud Run).
- Orchestrator as a stateless service calling the Claude API.
- Eval suite: stockout simulation, cash-crunch simulation, flavor-swap, disruption rerouting.

### Future modules

- **Carbon Agent** — Scope 3 emissions from Logistics data.
- **Visual QC** — Claude Vision on return photos to flag manufacturing defects.

---

## 10. Design principles

1. **Composability over duplication** — write each integration once as an MCP server; many agents reuse.
2. **Human-in-the-loop for any irreversible write** — drafts + rationale, never silent commits.
3. **Read-only by default, write-on-approval** — separate DB users, scoped schemas, idempotent endpoints.
4. **Verify, then trust** — every Act step is followed by reading back state, not assuming success.
5. **Narrow agents, deep prompts** — six specialists beat one generalist for operational reliability.
