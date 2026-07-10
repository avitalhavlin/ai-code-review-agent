from pathlib import Path

import pytest

from src.services.file_service import FileService


def test_read_file_returns_file_contents_for_existing_text_file(tmp_path):
    """Happy path: a normal text file should be read and returned as a string."""
    file_path = tmp_path / "sample.py"
    file_path.write_text("print('hello')\n", encoding="utf-8")

    content = FileService.read_file(str(file_path))

    assert content == "print('hello')\n"


def test_read_file_raises_file_not_found_for_missing_file(tmp_path):
    """Error handling: a missing file path should raise FileNotFoundError."""
    missing_file = tmp_path / "does_not_exist.py"

    with pytest.raises(FileNotFoundError, match=r"The file at .* does not exist\."):
        FileService.read_file(str(missing_file))


def test_read_file_raises_value_error_for_directory_path(tmp_path):
    """Edge case: a directory path should not be treated as a readable file."""
    directory_path = tmp_path / "subdir"
    directory_path.mkdir()

    with pytest.raises(ValueError, match=r"The path .* is a directory, not a file\."):
        FileService.read_file(str(directory_path))


def test_read_file_raises_io_error_when_open_fails(tmp_path, monkeypatch):
    """Error handling: file read failures should be wrapped as IOError with context."""
    file_path = tmp_path / "sample.txt"
    file_path.write_text("data", encoding="utf-8")

    def failing_open(*args, **kwargs):
        raise OSError("disk error")

    monkeypatch.setattr("builtins.open", failing_open)

    with pytest.raises(IOError, match=r"Could not read file .*: disk error"):
        FileService.read_file(str(file_path))


@pytest.mark.parametrize(
    ("file_path", "expected_language"),
    [
        ("script.py", "Python"),
        ("script.js", "JavaScript"),
        ("script.ts", "TypeScript"),
        ("script.go", "Go"),
        ("script.java", "Java"),
        ("script.cpp", "C++"),
        ("script.cs", "C#"),
    ],
)
def test_get_language_from_extension_returns_expected_language_for_supported_files(file_path, expected_language):
    """Happy path: supported extensions should map to the expected language names."""
    assert FileService.get_language_from_extension(file_path) == expected_language


@pytest.mark.parametrize(
    ("file_path", "expected_language"),
    [
        ("SCRIPT.PY", "Python"),
        ("Script.JS", "JavaScript"),
        ("MyFile.TS", "TypeScript"),
    ],
)
def test_get_language_from_extension_is_case_insensitive(file_path, expected_language):
    """Edge case: extension matching should be case-insensitive."""
    assert FileService.get_language_from_extension(file_path) == expected_language


@pytest.mark.parametrize("file_path", ["archive.tar", "README", "", "file.unknown"])
def test_get_language_from_extension_returns_unknown_for_unknown_or_empty_extensions(file_path):
    """Edge case: unsupported or empty extensions should return 'Unknown'."""
    assert FileService.get_language_from_extension(file_path) == "Unknown"
