"""Prose tokens with exact code-point ranges; normalization never edits input."""
import re
import unicodedata
from dataclasses import dataclass

EXCLUDED = re.compile(r"```[\s\S]*?```|~~~[\s\S]*?~~~|`[^`\n]*`|(?:https?://|www\.)[^\s<>]+|[\w.+-]+@[\w.-]+\.[\w-]+|\]\([^\n)]*\)")

@dataclass(frozen=True)
class Token:
    start: int
    end: int
    text: str


def key(word):
    return unicodedata.normalize('NFC', word.replace('’', "'")).casefold()


def tokens(text):
    excluded = iter(EXCLUDED.finditer(text))
    skip = next(excluded, None)
    i = 0
    while i < len(text):
        if skip and i >= skip.start():
            i = max(i, skip.end())
            skip = next(excluded, None)
            continue
        if not text[i].isalnum():
            i += 1
            continue
        start = i
        i += 1
        while i < len(text):
            c = text[i]
            if c.isalnum() or unicodedata.category(c).startswith('M') or c == '_':
                i += 1
            elif c in "'’-" and i + 1 < len(text) and text[i+1].isalnum():
                i += 1
            else:
                break
        yield Token(start, i, text[start:i])
