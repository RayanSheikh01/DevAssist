import sys
import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

@pytest.mark.asyncio
async def test_initialize_and_list_tools(tmp_path):
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "devassist"],
        env={"PROJECT_ROOT": str(tmp_path),
             "DEVASSIST_LOG_DIR": str(tmp_path / "logs")},
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            assert init.serverInfo.name == "devassist"
            listing = await session.list_tools()
            names = {t.name for t in listing.tools}
            assert {"ping", "read_file", "list_directory",
                    "execute_shell", "web_search"} <= names
