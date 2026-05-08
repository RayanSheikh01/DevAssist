import pytest

from devassist.tools.shell import execute_shell_impl, CommandNotAllowed


def test_simple_stdout_capture():
    r = execute_shell_impl('python -c "print(\'Hello, World!\')"')
    assert r["stdout"] == "Hello, World!\n"
    assert r["stderr"] == ""
    assert r["exit_code"] == 0
    assert r["truncated"] is False
    assert r["duration_ms"] >= 0


def test_timeout_returns_minus_one():
    r = execute_shell_impl(
        'python -c "import time; time.sleep(5)"',
        timeout_seconds=1,
    )
    assert r["exit_code"] == -1
    assert "stdout" in r and "stderr" in r
    assert r["duration_ms"] >= 1000


def test_denied_command_raises():
    with pytest.raises(CommandNotAllowed):
        execute_shell_impl("rm -rf /")


def test_oversize_output_is_truncated():
    r = execute_shell_impl("python -c \"print('A' * 300000)\"")
    assert r["truncated"] is True
    assert len(r["stdout"].encode("utf-8")) <= 200_000
    assert r["exit_code"] == 0


def test_nonzero_exit_code_is_propagated():
    r = execute_shell_impl('python -c "import sys; sys.exit(42)"')
    assert r["exit_code"] == 42
    assert r["stdout"] == ""


def test_unicode_stdout_decodes_as_utf8():
    r = execute_shell_impl("python -c \"print('Café')\"")
    assert r["stdout"] == "Café\n"
    assert r["exit_code"] == 0
