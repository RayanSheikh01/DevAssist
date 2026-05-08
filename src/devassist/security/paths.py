from pathlib import Path

class PathOutsideRoot(Exception):
    """Raised when a path is outside the root directory."""
    pass


def resolve_within_root(candidate: str, root: Path) -> Path:
    """Resolve a candidate path and ensure it is within the root directory."""
    resolved = (root / candidate).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError:
        raise PathOutsideRoot(f"Path '{candidate}' is outside the root directory '{root}'")
    return resolved