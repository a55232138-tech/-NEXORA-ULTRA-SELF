from pathlib import Path
from zipfile import ZipFile

import pytest

from nexora.media_tools import create_zip, extract_zip


def test_zip_roundtrip(tmp_path: Path):
    source = tmp_path / "source"
    source.mkdir()
    (source / "hello.txt").write_text("سلام", encoding="utf-8")
    archive = create_zip(source, tmp_path / "data.zip")
    target = extract_zip(archive, tmp_path / "out")
    assert (target / "hello.txt").read_text(encoding="utf-8") == "سلام"


def test_zip_rejects_path_traversal(tmp_path: Path):
    archive = tmp_path / "bad.zip"
    with ZipFile(archive, "w") as zf:
        zf.writestr("../outside.txt", "bad")
    with pytest.raises(ValueError):
        extract_zip(archive, tmp_path / "out")
    assert not (tmp_path / "outside.txt").exists()


def test_zip_does_not_include_itself_when_output_is_inside_source(tmp_path: Path):
    source = tmp_path / "folder"
    source.mkdir()
    (source / "hello.txt").write_text("ok", encoding="utf-8")
    archive = create_zip(source, source / "bundle.zip")
    with ZipFile(archive) as zf:
        assert zf.namelist() == ["hello.txt"]
