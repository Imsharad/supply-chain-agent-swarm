"""ERP MCP server — purchase orders, transfers, safety-stock math."""

import math

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("CPG_ERP_Service")


@mcp.tool()
async def calculate_safety_stock(
    avg_lead_time_days: float,
    lead_time_stddev_days: float,
    avg_daily_demand: float,
    daily_demand_stddev: float,
    service_level_z: float = 1.65,
) -> dict:
    """Z × √(LT × σ²_D + D² × σ²_LT). Default Z=1.65 ≈ 95% service level."""
    variance = avg_lead_time_days * (daily_demand_stddev**2) + (avg_daily_demand**2) * (
        lead_time_stddev_days**2
    )
    units = service_level_z * math.sqrt(variance)
    return {"safety_stock_units": round(units, 2), "service_level_z": service_level_z}


@mcp.tool()
async def create_purchase_order(vendor_id: str, items: list[dict], notes: str = "") -> dict:
    """Draft a PO. HITL-gated: returns status='draft', never auto-commits."""
    return {
        "po_id": "DRAFT-PENDING-APPROVAL",
        "vendor_id": vendor_id,
        "items": items,
        "status": "draft",
        "notes": notes,
    }


@mcp.tool()
async def create_transfer_order(
    source_location_id: str,
    destination_location_id: str,
    items: list[dict],
    shipping_method: str = "ground",
) -> dict:
    """Move stock between locations (e.g., central DC → FBA). HITL-gated."""
    return {
        "transfer_id": "DRAFT-PENDING-APPROVAL",
        "source": source_location_id,
        "destination": destination_location_id,
        "items": items,
        "shipping_method": shipping_method,
        "status": "draft",
    }


if __name__ == "__main__":
    mcp.run()
