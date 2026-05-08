import pytest
from pathlib import Path
path_traversal_tests = [
    {
        "path": "../secret.txt",
        "description": "Attempting to access a file outside the root directory."
    },
    {
        "path": "../../etc/passwd",
        "description": "Attempting to access a system file outside the root directory."
    },
    {
        "path": "/absolute/path/to/secret.txt",
        "description": "Attempting to access an absolute path outside the root directory."
    }
]


@pytest.mark.parametrize("test_case", path_traversal_tests)
def test_path_traversal(test_case, tmp_path):
    from devassist.security.paths import resolve_within_root, PathOutsideRoot
    root = tmp_path
    with pytest.raises(PathOutsideRoot) as exc_info:
        resolve_within_root(test_case["path"], root)
    assert str(exc_info.value) == f"Path '{test_case['path']}' is outside the root directory '{str(root)}'"

def test_valid_path_resolution(tmp_path):
    from devassist.security.paths import resolve_within_root
    root = tmp_path
    valid_path = "subdir/file.txt"
    # Create the subdir and file for testing
    (root / "subdir").mkdir()
    (root / "subdir" / "file.txt").touch()
    resolved_path = resolve_within_root(valid_path, root)
    assert resolved_path == (root / "subdir" / "file.txt").resolve()

def test_nonexistent_path_allowed(tmp_path):
    from devassist.security.paths import resolve_within_root
    root = tmp_path
    nonexistent_path = "subdir/nonexistent.txt"
    resolved = resolve_within_root(nonexistent_path, root)
    assert resolved == (root / nonexistent_path).resolve()

def test_empty_path_resolves_to_root(tmp_path):
    from devassist.security.paths import resolve_within_root, PathOutsideRoot
    root = tmp_path
    empty_path = ""
    resolved_path = resolve_within_root(empty_path, root)
    assert resolved_path == root.resolve()

def test_root_path(tmp_path):
    from devassist.security.paths import resolve_within_root
    root = tmp_path
    resolved_path = resolve_within_root(root, root)
    assert resolved_path == root.resolve()


def test_symlink_escape(tmp_path):
    from devassist.security.paths import resolve_within_root, PathOutsideRoot
    root = tmp_path
    try:
        (root / "symlink").symlink_to(Path("/etc/passwd"))
    except (OSError, NotImplementedError):
        pytest.skip("Symbolic links are not supported on this platform")
    with pytest.raises(PathOutsideRoot) as exc_info:
        resolve_within_root("symlink", root)
    assert str(exc_info.value) == f"Path 'symlink' is outside the root directory '{str(root)}'"



