"""Amazon SP-API MCP server — FBA inventory + Vendor Central consumption."""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("CPG_Amazon_Service")


@mcp.tool()
async def get_fba_inventory(sku: str) -> dict:
    """Query GET /fba/inventory/v1/summaries.

    Returns fulfillableQuantity vs. totalReservedQuantity. Reserved stock
    is typically in-flight between FCs and not sellable immediately.
    """
    return {
        "sku": sku,
        "fulfillable_quantity": 0,
        "total_reserved_quantity": 0,
        "inbound_working": 0,
        "inbound_shipped": 0,
    }


@mcp.tool()
async def get_vendor_consumption(sku_list: list[str], start_date: str, end_date: str) -> dict:
    """POS-equivalent consumption data from Amazon Vendor Central."""
    return {"sku_list": sku_list, "start_date": start_date, "end_date": end_date, "rows": []}


if __name__ == "__main__":
    mcp.run()
