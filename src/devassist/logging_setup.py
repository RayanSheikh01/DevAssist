from pathlib import Path
import logging
from logging.handlers import RotatingFileHandler
import sys
import tempfile

def setup_logging(log_dir: Path | None = None, level: int = logging.INFO) -> Path:
    """
    Set up logging for the application.

    Args:
        log_dir: Optional directory to store log files. If None, logs will be stored in a temporary directory.
        level: Logging level (e.g., logging.INFO, logging.DEBUG).
    Returns:
        The directory where log files are stored.
    """

    if log_dir is None:
        log_dir = Path(tempfile.mkdtemp(prefix="devassist_logs_"))
    else:
        log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / "devassist.log"

    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            RotatingFileHandler(log_file, maxBytes=1024*1024, backupCount=5),
            logging.StreamHandler(sys.stdout)
        ]
    )

    logging.info(f"Logging initialized. Log file: {log_file}")
    return log_dir