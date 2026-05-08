import logging

from mcp.server.fastmcp import FastMCP

from devassist.config import settings
from devassist.tools.files import list_directory_impl, read_file_impl
from devassist.tools.search import web_search_impl
from devassist.tools.shell import execute_shell_impl

logger = logging.getLogger("devassist.tools")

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
    logger.info("read_file path=%s", path)
    try:
        result = read_file_impl(path, max_bytes, encoding, settings.project_root)
    except Exception as exc:
        logger.exception("read_file failed path=%s error=%s", path, type(exc).__name__)
        raise
    logger.info(
        "read_file ok path=%s size=%s truncated=%s",
        path, result.get("size"), result.get("truncated"),
    )
    return result


@mcp.tool()
def list_directory(path: str = ".", include_hidden: bool = False) -> dict:
    """List one directory's immediate children inside the project root."""
    logger.info("list_directory path=%s", path)
    try:
        result = list_directory_impl(path, include_hidden, settings.project_root)
    except Exception as exc:
        logger.exception(
            "list_directory failed path=%s error=%s", path, type(exc).__name__
        )
        raise
    logger.info(
        "list_directory ok path=%s entries=%s", path, len(result.get("entries", []))
    )
    return result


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
    logger.info("execute_shell command=%r", command)
    try:
        result = execute_shell_impl(command, timeout_seconds=timeout_seconds, cwd=cwd)
    except Exception as exc:
        logger.exception(
            "execute_shell failed command=%r error=%s", command, type(exc).__name__
        )
        raise
    logger.info(
        "execute_shell ok command=%r exit_code=%s duration_ms=%s truncated=%s",
        command, result.get("exit_code"), result.get("duration_ms"),
        result.get("truncated"),
    )
    return result


@mcp.tool()
def web_search(query: str, timeout_seconds: int = 10) -> dict:
    """Perform a web search for the query and return structured results."""
    short_query = query if len(query) <= 200 else query[:200] + "..."
    logger.info("web_search query=%r", short_query)
    try:
        result = web_search_impl(query, timeout_seconds=timeout_seconds)
    except Exception as exc:
        logger.exception(
            "web_search failed query=%r error=%s", short_query, type(exc).__name__
        )
        raise
    logger.info(
        "web_search ok query=%r results=%s",
        short_query, len(result.get("results", [])),
    )
    return result
