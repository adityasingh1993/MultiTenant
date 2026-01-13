
from mcp.server.fastmcp import FastMCP
import platform
import os

# Create an MCP server
mcp = FastMCP("Internal Admin Server")

@mcp.tool()
def get_system_health() -> str:
    """Get current system health status."""
    return f"System Online. OS: {platform.system()}. CPU Load: Normal. database: Connected."

@mcp.tool()
def echo_admin(message: str) -> str:
    """Echo a message back (Admin test tool)."""
    return f"ADMIN ECHO: {message}"

if __name__ == "__main__":
    mcp.run()
