"""Smoke tests — confirm the package imports and agents instantiate cleanly."""

from src.agents import (
    AnalyticsAgent,
    CashflowAgent,
    DemandAgent,
    InventoryAgent,
    LogisticsAgent,
    OrderOpsAgent,
)


def test_swarm_instantiates() -> None:
    agents = [
        DemandAgent(),
        InventoryAgent(),
        LogisticsAgent(),
        OrderOpsAgent(),
        CashflowAgent(),
        AnalyticsAgent(),
    ]
    names = {a.name for a in agents}
    assert names == {"demand", "inventory", "logistics", "order_ops", "cashflow", "analytics"}


def test_inventory_write_tools_gated() -> None:
    inv = InventoryAgent()
    assert inv.requires_human_approval("create_purchase_order")
    assert not inv.requires_human_approval("get_global_inventory_snapshot")
