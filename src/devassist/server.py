from mcp.server.fastmcp import FastMCP

mcp = FastMCP("devassist")

@mcp.tool("ping", description="A simple tool to check if the server is responsive.")

def ping():
    """
    A simple tool to check if the server is responsive.
    """
    return "Pong!"

