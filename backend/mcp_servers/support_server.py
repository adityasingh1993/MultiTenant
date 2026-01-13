
from mcp.server.fastmcp import FastMCP

# Create an MCP server
mcp = FastMCP("Support Demo Server")

@mcp.tool()
def check_ticket_status(ticket_id: str) -> str:
    """Check the status of a support ticket."""
    if ticket_id == "TICKET-123":
        return "TICKET-123 is currently IN PROGRESS. Assigned to Agent Smith."
    elif ticket_id == "TICKET-999":
        return "TICKET-999 was CLOSED on 2023-10-15."
    return "Ticket ID not found."

@mcp.tool()
def search_knowledge_base(query: str) -> str:
    """Search the support knowledge base."""
    # Mock results
    return f"Found 2 articles for '{query}':\n1. How to reset password\n2. Troubleshooting connection issues"

if __name__ == "__main__":
    mcp.run()
