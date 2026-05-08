import logging
import sys

from devassist.logging_setup import setup_logging


def _clear_root_handlers():
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)


def test_setup_logging_attaches_no_stdout_handler(tmp_path):
    _clear_root_handlers()
    setup_logging(log_dir=tmp_path)
    for handler in logging.getLogger().handlers:
        assert not (
            isinstance(handler, logging.StreamHandler)
            and getattr(handler, "stream", None) is sys.stdout
        ), "stdout handler would corrupt the JSON-RPC stream on stdio transport"


def test_setup_logging_creates_log_file_on_first_record(tmp_path):
    _clear_root_handlers()
    log_file = setup_logging(log_dir=tmp_path)
    logging.getLogger("devassist").info("hello")
    for handler in logging.getLogger().handlers:
        handler.flush()
    assert log_file == tmp_path / "devassist.log"
    assert log_file.exists()
    assert "hello" in log_file.read_text(encoding="utf-8")


def test_setup_logging_honors_env_override(tmp_path, monkeypatch):
    _clear_root_handlers()
    monkeypatch.setenv("DEVASSIST_LOG_DIR", str(tmp_path))
    log_file = setup_logging()
    assert log_file.parent == tmp_path.resolve()


def test_setup_logging_replaces_prior_handlers(tmp_path):
    _clear_root_handlers()
    stale = logging.StreamHandler(sys.stdout)
    logging.getLogger().addHandler(stale)
    setup_logging(log_dir=tmp_path)
    assert stale not in logging.getLogger().handlers
