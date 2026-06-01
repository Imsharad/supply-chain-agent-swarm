# Supply Chain Agent Swarm

Autonomous multi-agent system for CPG (Consumer Packaged Goods) supply chain operations, built on the **Claude Agents SDK** and **Model Context Protocol (MCP)**.

The system replaces static planning cycles with a swarm of specialized cognitive agents that continuously sense, reason, act, and verify across demand, inventory, logistics, orders, cash, and analytics — with human-in-the-loop gates on any high-stakes write action.

## Why

CPG brands don't lack data — they lack *agency*. Demand planners see a forecast risk; reacting in the ERP, contacting 3PLs, and adjusting marketing takes days. That latency is the silent killer of CPG margins: stockouts on one side, dead capital on the other.

This system is the supply-chain management layer, not a dashboard over it.

## Architecture

```
                           ┌─────────────────────────────┐
                           │   Orchestrator (Claude)     │
                           │   - intent → sub-tasks      │
                           │   - global state            │
                           │   - HITL gate               │
                           └─────────────┬───────────────┘
                                         │
        ┌────────────┬────────────┬──────┴──────┬─────────────┬──────────────┐
        ▼            ▼            ▼             ▼             ▼              ▼
   ┌────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐  ┌────────────┐
   │ Demand │  │ Inventory│  │ Logistics│  │ Order Ops│  │ Cashflow│  │ Analytics  │
   └───┬────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬────┘  └─────┬──────┘
       │            │             │             │             │             │
       └────────────┴─────────────┴──────┬──────┴─────────────┴─────────────┘
                                         │
                                         ▼  (MCP)
            ┌──────────────────────────────────────────────────────┐
            │   MCP Servers (composable, single integration point) │
            │   Shopify · Amazon SP-API · ERP · 3PL · Xero · DW    │
            └──────────────────────────────────────────────────────┘
```

Six specialized sub-agents under a hierarchical orchestrator. Each sub-agent has a narrow toolset surfaced through MCP servers — meaning a tool like `get_inventory` is written once and reused across the Inventory, Cashflow, and Logistics agents.

## Agents

| Agent | Responsibility | Key tools |
|---|---|---|
| **Demand** | Probabilistic forecasting with exogenous signals (weather, marketing calendar, competitor pricing) | `get_historical_consumption`, `get_external_impact_factors` |
| **Inventory** | Multi-echelon stock visibility, dynamic ROP, FEFO for perishables | `get_global_inventory_snapshot`, `calculate_safety_stock`, `create_transfer_order` |
| **Logistics** | Route optimization (VRP), rate shopping, disruption rerouting | `optimize_fleet_route`, `get_freight_market_rates`, `book_freight` |
| **Order Ops** | Smart order editing, fraud screening, dunning, address validation | `edit_order_line_items`, `validate_shipping_address` |
| **Cashflow** | Predictive AR/AP, liquidity modeling, automated collections | `get_ar_aging_analysis`, `analyze_payment_probability` |
| **Analytics** | NL-to-SQL, cross-domain KPIs (OTIF, GMROI, P&L per SKU), root-cause drilldown | `execute_read_only_sql` |

## MCP integration model

Tools are exposed as **composable MCP servers**, not bespoke agent integrations.

- **Local / sensitive** (e.g., warehouse SQL) → stdio transport
- **Remote / production** (e.g., Shopify, Amazon SP-API) → SSE microservices

Built with [FastMCP](https://github.com/modelcontextprotocol/python-sdk). One MCP server per system of record; many agents can call it.

## Human-in-the-loop

Read-only tools execute autonomously. Write tools (`create_purchase_order`, `execute_payment`, `book_freight`) interrupt the loop and require explicit operator approval, with a one-paragraph rationale from the agent.

## Status

This repo is a **public design + reference scaffold**. The original implementation was an internal prototype; this version reconstructs the architecture and tool surface from the PRD so others can build on it.

- [x] Architecture & PRD ([`docs/PRD.md`](docs/PRD.md))
- [x] MCP server scaffolds (6 domains, FastMCP)
- [x] Agent skeletons with system prompts
- [ ] End-to-end orchestration loop
- [ ] Eval suite (stockout, cash-crunch, flavor-swap scenarios)
- [ ] Deployment (Docker + Fargate)

## Quickstart

```bash
# Install
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt

# Run a single MCP server locally
python -m mcp_servers.shopify.server

# Run the orchestrator (dry-run mode — no writes)
python -m src.orchestrator.main --dry-run
```

## Why this exists

A reference architecture for anyone building **production agentic systems on Claude + MCP** — specifically in operations-heavy domains where the failure modes (financial loss, perishable spoilage, customer churn) matter more than chat fluency.

## License

MIT — see [LICENSE](LICENSE).
