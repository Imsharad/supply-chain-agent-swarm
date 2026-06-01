"""Analytics MCP server — sandboxed read-only SQL against the warehouse.

Security model:
  - Connects with a database role that has SELECT only on the analytics schema.
  - This Python layer additionally rejects any statement that does not start
    with `SELECT` after stripping whitespace and comments.
  - The OLTP production tables are NOT in the exposed schema.
"""

import os
import re

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("CPG_Analytics_Service")

DW_URL = os.environ.get("DW_POSTGRES_URL", "")
_LEADING_COMMENT = re.compile(r"^(\s|--[^\n]*\n|/\*.*?\*/)+", re.DOTALL)


def _is_select_only(sql: str) -> bool:
    stripped = _LEADING_COMMENT.sub("", sql).strip().lower()
    return stripped.startswith("select") or stripped.startswith("with")


@mcp.tool()
async def execute_read_only_sql(sql_query: str, explanation: str) -> dict:
    """Execute a SELECT against the analytics warehouse.

    `explanation` is required — agents must justify the query shape, which
    aids review and debugging.
    """
    if not _is_select_only(sql_query):
        return {"error": "Only SELECT / WITH queries are permitted.", "explanation": explanation}
    # Real implementation: open a connection with the read-only role and stream
    # the rows back. Stubbed here for the scaffold.
    return {"sql_query": sql_query, "explanation": explanation, "rows": [], "row_count": 0}


if __name__ == "__main__":
    mcp.run()
