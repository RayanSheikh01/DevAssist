from contextlib import asynccontextmanager
from fastapi import FastAPI
from devassist.server import mcp

@asynccontextmanager
async def lifespan(_: FastAPI):
    async with mcp.session_manager.run():
        yield


app = FastAPI(lifespan=lifespan)

@app.get("/status")
async def status() -> dict:
    tools = await mcp.list_tools()
    return {"status": "ok", "tools": [t.name for t in tools]}


app.mount("/mcp", mcp.streamable_http_app())