import os
from pathlib import Path


def _default_root() -> Path:
    # src/devassist/config.py -> project root is two parents up from src/
    return Path(__file__).resolve().parent.parent.parent


class Settings:
    project_root: Path = Path(
        os.environ.get("PROJECT_ROOT", str(_default_root()))
    ).resolve()


settings = Settings()
