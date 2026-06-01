"""Orchestrator entry point.

Routes a user intent into sub-tasks across the specialist agents and
mediates the human-in-the-loop gate for any write action.

Dry-run mode (--dry-run) skips all write tool execution and prints the
proposed action instead — used for evals and demos.
"""

import argparse

from src.agents import (
    AnalyticsAgent,
    CashflowAgent,
    DemandAgent,
    InventoryAgent,
    LogisticsAgent,
    OrderOpsAgent,
)

ORCHESTRATOR_SYSTEM_PROMPT = """You are the Orchestrator of a CPG supply-chain
agent swarm. You decompose a human's high-level intent into sub-tasks for the
specialist agents (demand, inventory, logistics, order_ops, cashflow, analytics)
and synthesize their outputs into a single coherent recommendation.

You never call domain tools directly — only delegate. For any write action a
specialist proposes, you stop and present the proposal to the human for
explicit approval before allowing execution."""


SWARM = {
    "demand": DemandAgent(),
    "inventory": InventoryAgent(),
    "logistics": LogisticsAgent(),
    "order_ops": OrderOpsAgent(),
    "cashflow": CashflowAgent(),
    "analytics": AnalyticsAgent(),
}


def run(intent: str, *, dry_run: bool = False) -> None:
    print(f"[orchestrator] intent: {intent}")
    print(f"[orchestrator] dry_run: {dry_run}")
    print(f"[orchestrator] swarm: {list(SWARM.keys())}")
    # Real implementation: spawn a Claude session with the orchestrator system
    # prompt + MCP connections to each specialist's servers, then loop on
    # tool calls until the agent signals done.


def cli() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("intent", nargs="?", default="Run the weekly supply-chain review")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    run(args.intent, dry_run=args.dry_run)


if __name__ == "__main__":
    cli()
