import shlex
import subprocess
import time

from devassist.config import settings
from devassist.security.commands import is_command_allowed
from devassist.security.paths import resolve_within_root


class CommandNotAllowed(Exception):
    """Raised when a command is not allowed by the security policy."""


def _cap(text: str, cap: int) -> tuple[str, bool]:
    """Cap a UTF-8 string to ``cap`` bytes, return (capped_text, was_truncated)."""
    encoded = (text or "").encode("utf-8")
    if len(encoded) <= cap:
        return text or "", False
    return encoded[:cap].decode("utf-8", errors="replace"), True


def execute_shell_impl(
    command: str,
    timeout_seconds: int = 30,
    cwd: str = ".",
) -> dict:
    """Run a shell command in the project root and capture its output.

    Returns a dict with keys: exit_code, stdout, stderr, duration_ms, truncated.
    Raises CommandNotAllowed if the command's first token is not on the
    allowlist (or matches the denylist). On timeout the process is killed and
    a result dict with exit_code=-1 is returned with any partial output.
    """
    tokens = shlex.split(command)
    first = tokens[0] if tokens else ""
    if any(sep in first for sep in ("/", "\\", ".")) or first.startswith("."):
        raise CommandNotAllowed(
            f"Command '{first}' is not allowed because it appears to be a path."
        )
    if not is_command_allowed(tokens):
        raise CommandNotAllowed(f"Command '{first}' is not in the allowlist.")

    resolved_cwd = resolve_within_root(cwd, settings.project_root)
    timeout = min(timeout_seconds, settings.shell_timeout_max)
    cap = settings.shell_output_cap_bytes

    started = time.perf_counter()
    try:
        result = subprocess.run(
            tokens,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            cwd=str(resolved_cwd),
            env=settings.shell_env_allowlist,
            shell=False,
        )
        duration_ms = int((time.perf_counter() - started) * 1000)
        stdout, stdout_trunc = _cap(result.stdout, cap)
        stderr, stderr_trunc = _cap(result.stderr, cap)
        return {
            "exit_code": result.returncode,
            "stdout": stdout,
            "stderr": stderr,
            "duration_ms": duration_ms,
            "truncated": stdout_trunc or stderr_trunc,
        }
    except subprocess.TimeoutExpired as exc:
        duration_ms = int((time.perf_counter() - started) * 1000)
        partial_out = exc.stdout.decode("utf-8", errors="replace") if exc.stdout else ""
        partial_err = exc.stderr.decode("utf-8", errors="replace") if exc.stderr else ""
        stdout, stdout_trunc = _cap(partial_out, cap)
        stderr, stderr_trunc = _cap(partial_err, cap)
        return {
            "exit_code": -1,
            "stdout": stdout,
            "stderr": stderr,
            "duration_ms": duration_ms,
            "truncated": stdout_trunc or stderr_trunc,
        }
