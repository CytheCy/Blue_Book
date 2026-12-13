from pathlib import Path
import pytest
from blue_book.files import read_file, write_file


@pytest.mark.parametrize("payload", [
    b"", b"hello", b"a\nb\n", b"a\r\nb\r\n", b"a\rb\r", b"a\r\nb\nc\rd",
    b"\xef\xbb\xbfhello\r\n", "Café 😀 漢字 e\u0301\u00a0end\u2028line\u2029paragraph".encode(),
])
def test_exact_roundtrip(tmp_path, payload):
    source = tmp_path / "story.md"
    source.write_bytes(payload)
    loaded = read_file(source)
    write_file(source, loaded.text, loaded.endings, loaded.default_ending, loaded.bom)
    assert source.read_bytes() == payload


def test_bad_utf8(tmp_path):
    source = tmp_path / "bad.txt"
    source.write_bytes(b"\xff")
    with pytest.raises(UnicodeDecodeError):
        read_file(source)
    assert source.read_bytes() == b"\xff"


def test_atomic_failure(tmp_path, monkeypatch):
    import blue_book.files as files
    path = tmp_path / "safe.txt"
    path.write_text("original")
    def fail(*args):
        raise OSError("disk error")
    monkeypatch.setattr(files.os, "replace", fail)
    with pytest.raises(OSError):
        write_file(path, "new", (), "\n", False)
    assert path.read_text() == "original"
    assert list(tmp_path.iterdir()) == [path]
