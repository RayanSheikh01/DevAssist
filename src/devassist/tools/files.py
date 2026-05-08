from pathlib import Path

from devassist.security.paths import resolve_within_root


class FileNotFound(Exception):
    """Raised when a requested file does not exist or is not a regular file."""


class FileTooLarge(Exception):
    """Raised when a file's size exceeds the requested max_bytes."""


class EncodingError(Exception):
    """Raised when a file cannot be decoded with the requested encoding."""


class NotADirectory(Exception):
    """Raised when list_directory targets something that is not a directory."""


class NotFound(Exception):
    """Raised when list_directory targets a path that does not exist."""


def read_file_impl(
    path: str,
    max_bytes: int = 200_000,
    encoding: str = "utf-8",
    root: Path = Path("."),
) -> dict:
    """Read a UTF-8 text file inside the configured project root."""
    resolved = resolve_within_root(path, root)

    if not resolved.exists():
        raise FileNotFound(f"File '{path}' not found.")
    if not resolved.is_file():
        raise FileNotFound(f"'{path}' is not a regular file.")

    size = resolved.stat().st_size
    if size > max_bytes:
        raise FileTooLarge(
            f"File '{path}' is {size} bytes, exceeds max_bytes={max_bytes}."
        )

    try:
        content = resolved.read_text(encoding=encoding)
    except UnicodeDecodeError as exc:
        raise EncodingError(
            f"Could not decode '{path}' as {encoding}: {exc}"
        ) from exc

    return {
        "path": str(resolved),
        "content": content,
        "truncated": False,
        "size": size,
    }


def list_directory_impl(
    path: str = ".",
    include_hidden: bool = False,
    root: Path = Path("."),
) -> dict:
    """List one directory's immediate children inside the project root."""
    resolved = resolve_within_root(path, root)

    if not resolved.exists():
        raise NotFound(f"Path '{path}' does not exist.")
    if not resolved.is_dir():
        raise NotADirectory(f"'{path}' is not a directory.")

    entries = []
    for entry in sorted(resolved.iterdir()):
        if not include_hidden and entry.name.startswith("."):
            continue
        if entry.is_symlink():
            entry_type = "symlink"
        elif entry.is_dir():
            entry_type = "dir"
        else:
            entry_type = "file"
        try:
            size = entry.stat().st_size
        except OSError:
            size = 0
        entries.append({
            "name": entry.name,
            "type": entry_type,
            "size": size,
        })

    return {"path": str(resolved), "entries": entries}
