import sys

from devassist.server import mcp

def main() -> None:
    if "--http" in sys.argv:
        import uvicorn
        uvicorn.run("devassist.app:app", host="127.0.0.1", port=8765, log_level="info")
    else:
        mcp.run(transport="stdio")

if __name__ == "__main__":
    main()