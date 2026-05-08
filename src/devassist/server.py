from mcp.server.fastmcp import FastMCP

from devassist.config import settings
from devassist.tools.files import list_directory_impl, read_file_impl
from devassist.tools.search import web_search_impl
from devassist.tools.shell import execute_shell_impl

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

@mcp.tool()
def execute_shell(
    command: str,
    timeout_seconds: int = 30,
    cwd: str = ".",
) -> dict:
    """Run a shell command in the project root and capture its output.

    Returns {exit_code, stdout, stderr, duration_ms, truncated}. Raises
    CommandNotAllowed if the command's first token is not on the allowlist.
    On timeout the process is killed and exit_code is -1.
    """
    return execute_shell_impl(command, timeout_seconds=timeout_seconds, cwd=cwd)


@mcp.tool()
def web_search(query: str, timeout_seconds: int = 10) -> dict:
    """Perform a web search for the query and return structured results."""
    # Placeholder implementation - to be implemented in the future
    return web_search_impl(query, timeout_seconds=timeout_seconds)