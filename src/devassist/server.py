from mcp.server.fastmcp import FastMCP

from devassist.config import settings
from devassist.tools.files import list_directory_impl, read_file_impl

mcp = FastMCP("devassist")


@mcp.tool()
def ping() -> str:
    """A simple tool to check if the server is responsive."""
    return "Pong!"


@mcp.tool()
def read_file(
    path: str,
    max_bytes: int = 200_000,
    encoding: str = "utf-8",
) -> dict:
    """Read a UTF-8 text file inside the configured project root."""
    return read_file_impl(path, max_bytes, encoding, settings.project_root)


@mcp.tool()
def list_directory(path: str = ".", include_hidden: bool = False) -> dict:
    """List one directory's immediate children inside the project root."""
    return list_directory_impl(path, include_hidden, settings.project_root)
