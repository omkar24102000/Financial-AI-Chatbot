
import sqlite3
from mcp.server.mcpserver import MCPServer
from src.DB_func.db_operatios import  DB_PATH

# Initialize MCP server
mcp = MCPServer("Portfolio-Server")



@mcp.tool()
def get_portfolio(account_id: str) -> list:
    """Retrieve all portfolio holdings for an account ID."""

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT company_name, quantity, buy_price, buy_date
            FROM portfolio
            WHERE account_id = ?
        """, (account_id,))

        records = cursor.fetchall()

        return [dict(record) for record in records]

    finally:
        conn.close()


@mcp.tool()
def get_total_shares(account_id: str) -> int:
    """Calculate total shares for an account ID."""

    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COALESCE(SUM(quantity), 0)
            FROM portfolio
            WHERE account_id = ?
        """, (account_id,))

        return cursor.fetchone()[0]

    finally:
        conn.close()


if __name__ == "__main__":
    mcp.run(transport="stdio")