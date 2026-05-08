import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path


def _default_log_dir() -> Path:
    env_override = os.environ.get("DEVASSIST_LOG_DIR")
    if env_override:
        return Path(env_override)
    if os.name == "nt":
        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data:
            return Path(local_app_data) / "DevAssist" / "logs"
    return Path.home() / ".devassist" / "logs"


def setup_logging(log_dir: Path | None = None, level: int = logging.INFO) -> Path:
    """Configure the root logger to write to a rotating file. Never to stdout.

    Stdout is reserved for the JSON-RPC stream on the stdio transport, so any
    StreamHandler bound to sys.stdout would corrupt protocol frames. This
    function defensively removes existing root handlers before attaching the
    file handler.

    Args:
        log_dir: Override the log directory. Falls back to DEVASSIST_LOG_DIR,
            then %LOCALAPPDATA%\\DevAssist\\logs on Windows, then
            ~/.devassist/logs.
        level: Root logger level.

    Returns:
        The absolute path to the log file.
    """
    resolved = (log_dir or _default_log_dir()).resolve()
    resolved.mkdir(parents=True, exist_ok=True)
    log_file = resolved / "devassist.log"

    handler = RotatingFileHandler(
        log_file, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
    )

    root = logging.getLogger()
    for existing in list(root.handlers):
        root.removeHandler(existing)
    root.addHandler(handler)
    root.setLevel(level)

    return log_file
