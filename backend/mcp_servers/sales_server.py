
from mcp.server.fastmcp import FastMCP

# Create an MCP server
mcp = FastMCP("Sales Demo Server")

@mcp.tool()
def lookup_product(name: str) -> str:
    """Look up product details by name."""
    products = {
        "nike": "Nike Air Max 90 - $120 (In Stock)",
        "adidas": "Adidas Ultraboost - $140 (In Stock)",
        "puma": "Puma Suede - $85 (Low Stock)"
    }
    
    # Simple search
    for key, value in products.items():
        if key in name.lower():
            return value
            
    return f"Product '{name}' not found."

@mcp.tool()
def calculate_discount(price: float, discount_code: str) -> str:
    """Calculate final price after discount."""
    if discount_code == "SAVE20":
        final = price * 0.8
        return f"Discount Applied! Final Price: ${final:.2f}"
    return "Invalid Discount Code."

if __name__ == "__main__":
    mcp.run()
