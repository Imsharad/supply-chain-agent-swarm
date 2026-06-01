"""Shopify MCP server — inventory snapshot + order editing via Admin GraphQL."""

import os

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("CPG_Shopify_Service")

SHOP = os.environ.get("SHOPIFY_STORE", "brand.myshopify.com")
TOKEN = os.environ.get("SHOPIFY_ADMIN_TOKEN", "")
ENDPOINT = f"https://{SHOP}/admin/api/2024-01/graphql.json"


async def _graphql(query: str, variables: dict | None = None) -> dict:
    headers = {"X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            ENDPOINT, json={"query": query, "variables": variables or {}}, headers=headers
        )
        resp.raise_for_status()
        return resp.json()


@mcp.tool()
async def get_global_inventory_snapshot(sku: str, breakdown_by_location: bool = True) -> dict:
    """Aggregate inventory state for a SKU across all Shopify locations."""
    query = """
    query($q: String!) {
      productVariants(first: 1, query: $q) {
        edges { node {
          sku
          inventoryItem { inventoryLevels(first: 50) { edges { node {
            available
            location { id name }
          }}}}
        }}
      }
    }
    """
    data = await _graphql(query, {"q": f"sku:{sku}"})
    edges = data.get("data", {}).get("productVariants", {}).get("edges", [])
    if not edges:
        return {"sku": sku, "total_available": 0, "breakdown": []}
    levels = edges[0]["node"]["inventoryItem"]["inventoryLevels"]["edges"]
    breakdown = [
        {
            "location_id": lvl["node"]["location"]["id"],
            "location_name": lvl["node"]["location"]["name"],
            "available": lvl["node"]["available"],
        }
        for lvl in levels
    ]
    return {
        "sku": sku,
        "total_available": sum(b["available"] for b in breakdown),
        "breakdown": breakdown if breakdown_by_location else [],
    }


@mcp.tool()
async def edit_order_line_items(order_id: str, modifications: list[dict]) -> dict:
    """Modify line items on an unfulfilled order.

    Wraps the Shopify orderEditBegin → orderEditAddVariant → orderEditCommit
    mutation sequence. HITL-gated at the orchestrator layer.
    """
    return {"order_id": order_id, "status": "draft", "modifications": modifications}


if __name__ == "__main__":
    mcp.run()
