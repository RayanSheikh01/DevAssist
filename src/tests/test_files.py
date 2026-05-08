import pytest

from devassist.security.paths import PathOutsideRoot
from devassist.tools.files import (
    EncodingError,
    FileNotFound,
    FileTooLarge,
    NotADirectory,
    NotFound,
    list_directory_impl,
    read_file_impl,
)


def test_read_file_happy(tmp_path):
    content = "Hello, DevAssist!"
    (tmp_path / "test.txt").write_text(content)

    result = read_file_impl("test.txt", root=tmp_path)

    assert result["content"] == content
    assert result["truncated"] is False
    assert result["size"] == len(content.encode("utf-8"))


def test_read_file_nonexistent(tmp_path):
    with pytest.raises(FileNotFound):
        read_file_impl("nonexistent.txt", root=tmp_path)


def test_read_file_outside_root(tmp_path):
    with pytest.raises(PathOutsideRoot):
        read_file_impl("../outside.txt", root=tmp_path)


def test_read_file_oversized(tmp_path):
    (tmp_path / "large.txt").write_text("A" * 2048)
    with pytest.raises(FileTooLarge):
        read_file_impl("large.txt", max_bytes=1024, root=tmp_path)


def test_read_file_binary_raises_encoding_error(tmp_path):
    (tmp_path / "binary.bin").write_bytes(bytes(range(256)))
    with pytest.raises(EncodingError):
        read_file_impl("binary.bin", root=tmp_path)


def test_read_file_wrong_encoding(tmp_path):
    (tmp_path / "non_utf8.txt").write_bytes("Café".encode("latin-1"))
    with pytest.raises(EncodingError):
        read_file_impl("non_utf8.txt", root=tmp_path)


def test_list_directory_basic(tmp_path):
    (tmp_path / "file1.txt").write_text("File 1")
    (tmp_path / "file2.txt").write_text("File 2")
    (tmp_path / "subdir").mkdir()

    result = list_directory_impl(".", root=tmp_path)
    names = {e["name"] for e in result["entries"]}

    assert names == {"file1.txt", "file2.txt", "subdir"}


def test_list_directory_hidden_excluded_by_default(tmp_path):
    (tmp_path / "visible.txt").write_text("v")
    (tmp_path / ".hidden").write_text("h")

    result = list_directory_impl(".", include_hidden=False, root=tmp_path)
    names = {e["name"] for e in result["entries"]}

    assert "visible.txt" in names
    assert ".hidden" not in names


def test_list_directory_hidden_included_when_requested(tmp_path):
    (tmp_path / "visible.txt").write_text("v")
    (tmp_path / ".hidden").write_text("h")

    result = list_directory_impl(".", include_hidden=True, root=tmp_path)
    names = {e["name"] for e in result["entries"]}

    assert names == {"visible.txt", ".hidden"}


def test_list_directory_entries_have_type_and_size(tmp_path):
    (tmp_path / "file.txt").write_text("xyz")
    (tmp_path / "subdir").mkdir()

    result = list_directory_impl(".", root=tmp_path)
    by_name = {e["name"]: e for e in result["entries"]}

    assert by_name["file.txt"]["type"] == "file"
    assert by_name["file.txt"]["size"] == 3
    assert by_name["subdir"]["type"] == "dir"


def test_list_directory_nonexistent(tmp_path):
    with pytest.raises(NotFound):
        list_directory_impl("nonexistent", root=tmp_path)


def test_list_directory_not_a_directory(tmp_path):
    (tmp_path / "not_a_dir.txt").write_text("file content")
    with pytest.raises(NotADirectory):
        list_directory_impl("not_a_dir.txt", root=tmp_path)


def test_list_directory_outside_root(tmp_path):
    with pytest.raises(PathOutsideRoot):
        list_directory_impl("../outside", root=tmp_path)
