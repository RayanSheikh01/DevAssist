import os
from dotenv import load_dotenv
from pathlib import Path


load_dotenv()  # Load environment variables from .env file if it exists

def _default_root() -> Path:
    # src/devassist/config.py -> project root is two parents up from src/
    return Path(__file__).resolve().parent.parent.parent


class Settings:
    project_root: Path = Path(
        os.environ.get("PROJECT_ROOT", str(_default_root()))
    ).resolve()
    shell_mode: str = "restricted"  # or "unrestricted"
    shell_timeout_seconds: int = 30
    shell_timeout_max: int = 120  # Maximum allowed timeout for shell commands
    shell_output_cap_bytes = 200_000  # Cap on stdout/stderr bytes to prevent memory issues
    shell_env_allowlist = {
        "PATH": os.environ.get("PATH", ""),
        "USERPROFILE": os.environ.get("USERPROFILE", ""),
        "USERNAME": os.environ.get("USERNAME", ""),
        "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
        "COMSPEC": os.environ.get("COMSPEC", ""),
        "PATHEXT": os.environ.get("PATHEXT", ""),
        "PYTHONIOENCODING": "utf-8",
    }
    tavily_api_key: str | None = os.environ.get("TAVILY_API_KEY")
    duckduckgo_fallback: bool = os.environ.get("DUCKDUCKGO_FALLBACK", "true").lower() in ("1", "true", "yes")
    web_search_timeout_seconds: int = 10



settings = Settings()
shell_mode = os.environ.get("SHELL_MODE", "restricted").lower()
if shell_mode == "unrestricted":
    settings.shell_env_allowlist = {}  # Allow all environment variables in unrestricted mode
if shell_mode not in ("restricted", "unrestricted"):
    raise ValueError(f"Invalid SHELL_MODE '{shell_mode}'. Must be 'restricted' or 'unrestricted'.")
settings.shell_mode = shell_mode