"""UTF-8 file operations; called by workers, independent of widgets."""
from dataclasses import dataclass
from pathlib import Path
import os
import re
import stat
import tempfile

SEPARATORS = re.compile(r"\r\n|\r|\n|\u2029")


@dataclass(frozen=True)
class LoadedFile:
    text: str
    endings: tuple[str, ...]
    default_ending: str = "\n"
    bom: bool = False


def read_file(path: Path) -> LoadedFile:
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig" if bom else "utf-8")
    endings = tuple(SEPARATORS.findall(text))
    default = max(dict.fromkeys(endings), key=endings.count) if endings else "\n"
    return LoadedFile(SEPARATORS.sub("\n", text), endings, default, bom)


def encode_file(text: str, endings: tuple[str, ...], default: str, bom: bool) -> bytes:
    parts = text.split("\n")
    result = "".join(part + (endings[i] if i < len(endings) else default)
                     for i, part in enumerate(parts[:-1])) + parts[-1]
    return (b"\xef\xbb\xbf" if bom else b"") + result.encode("utf-8")


def write_file(path: Path, text: str, endings: tuple[str, ...], default: str, bom: bool):
    """Atomic replacement in the target directory, preserving existing permissions."""
    path = path.resolve()
    payload = encode_file(text, endings, default, bom)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            if path.exists():
                os.fchmod(stream.fileno(), stat.S_IMODE(path.stat().st_mode))
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
