import sys
import logging


from devassist.server import mcp
from devassist.logging_setup import setup_logging

log_file = setup_logging()
logger = logging.getLogger("devassist")
logger.info("Starting DevAssist application transport=%s log_file=%s", "stdio" if "--http" not in sys.argv else "http", log_file)



def main() -> None:
    if "--http" in sys.argv:
        import uvicorn
        uvicorn.run("devassist.app:app", host="127.0.0.1", port=8765, log_level="info")
    else:
        mcp.run(transport="stdio")

if __name__ == "__main__":
    main()