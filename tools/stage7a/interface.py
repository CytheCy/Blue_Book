"""Experimental request, result, and untrusted-output validation. No GUI imports."""
from dataclasses import dataclass, field
from difflib import SequenceMatcher
import hashlib
import json
import re
from typing import Protocol

from blue_book_engine.catalog import METADATA


CATEGORIES = ("spelling", "commas", "punctuation", "grammar", "dialogue", "style")
VERDICTS = ("supported", "probably_supported", "probably_unnecessary",
            "acceptable_as_written", "insufficient_context")
CLASSES = ("probable_error", "ambiguity", "preference")
MAX_RESPONSE = 16384


@dataclass(frozen=True)
class Anchor:
    start: int
    end: int
    category: str
    rule_id: str | None = None
    explanation: str = ""


@dataclass(frozen=True)
class Request:
    text: str
    revision: int
    mode: str = "B"
    category: str | None = None
    preceding: str = ""
    following: str = ""
    profile: str = "General Fiction"
    guidance: tuple[str, ...] = ()
    findings: tuple[Anchor, ...] = ()
    protected: tuple[tuple[int, int], ...] = ()
    document_offset: int = 0

    def validate(self):
        if type(self.revision) is not int or self.revision < 0 or self.mode not in ("A", "B", "C"):
            raise ValueError("Invalid mode or document revision")
        if type(self.document_offset) is not int or self.document_offset < 0:
            raise ValueError("Invalid document offset")
        if not all(isinstance(x, str) for x in (self.text, self.preceding, self.following)):
            raise ValueError("Expected text fields")
        if not self.text.strip() or len(self.text) > 4200 or len(self.text.split()) > 650:
            raise ValueError("Empty or oversized selection")
        if max(len(self.preceding), len(self.following)) > 750:
            raise ValueError("Oversized surrounding context")
        if self.category not in (*CATEGORIES, None):
            raise ValueError("Unknown analysis category")
        if self.profile not in ("General Fiction", "Custom Author Profile", "Strict Copy Editing"):
            raise ValueError("Unknown profile")
        if len(self.guidance) > 3 or any(key not in METADATA for key in self.guidance):
            raise ValueError("Unverified rule guidance")
        if self.mode == "A" and len(self.findings) != 1:
            raise ValueError("Review requires exactly one existing finding")
        if self.mode != "A" and self.findings:
            raise ValueError("Independent analysis cannot see existing findings")
        for start, end in self.protected:
            if not 0 <= start < end <= len(self.text):
                raise ValueError("Invalid protected range")
        for item in self.findings:
            if not 0 <= item.start <= item.end <= len(self.text) or item.category not in CATEGORIES:
                raise ValueError("Invalid finding anchor")
            if item.rule_id is not None and item.rule_id not in METADATA:
                raise ValueError("Unverified anchor rule")
        for part in (self.text, self.preceding, self.following):
            part.encode("utf-8", errors="strict")


@dataclass(frozen=True)
class Finding:
    id: str
    category: str
    original_text: str
    start: int
    end: int
    classification: str
    explanation: str | None = None
    suggested_replacement: str | None = None
    rule_id: str | None = None
    uncertain: bool = False
    source_url: str | None = None
    document_start: int = 0
    document_end: int = 0


@dataclass
class Result:
    revision: int
    findings: list[Finding] = field(default_factory=list)
    abstain: bool = False
    problems: list[str] = field(default_factory=list)
    raw: str = ""
    metrics: dict = field(default_factory=dict)
    status: str = "ok"
    document_offset: int = 0

    def require_current(self, request, revision, current_text, document_offset=0):
        if (self.revision != revision or request.revision != revision or request.text != current_text
                or self.document_offset != document_offset or request.document_offset != document_offset):
            raise ValueError("Stale analysis result")


class Provider(Protocol):
    def analyze(self, request: Request) -> Result: ...
    def close(self) -> None: ...


def unique_fields(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("Duplicate JSON key")
        obj[key] = value
    return obj


def object_schema(properties, optional=()):
    return {"type": "object", "properties": properties,
            "required": [key for key in properties if key not in optional],
            "additionalProperties": False}


def schema(mode):
    string = {"type": "string"}
    if mode == "A":
        return object_schema({"verdict": {"enum": list(VERDICTS)}, "why": string})
    finding = object_schema({
        "quote": string, "category": {"enum": list(CATEGORIES)},
        "kind": {"enum": list(CLASSES)}, "why": string,
        "edit": {"type": ["string", "null"]},
        "before": string, "rule": string,
    }, optional=("before", "rule"))
    return object_schema({"findings": {"type": "array", "items": finding,
                                       "maxItems": 4 if mode == "C" else 1},
                          "abstain": {"type": "boolean"}})


def matches(text, quote):
    start = text.find(quote)
    while start >= 0:
        yield start
        start = text.find(quote, start + 1)


def make_finding(req, start, end, category, kind, why=None, edit=None, rule=None):
    data = (req.revision, req.document_offset, req.text, start, end, category, kind)
    key = hashlib.sha256(repr(data).encode()).hexdigest()[:20]
    source = (METADATA[rule].get("source_url") or None) if rule else None
    return Finding(key, category, req.text[start:end], start, end, kind, why, edit, rule,
                   kind in ("ambiguity", "probably_unnecessary", "insufficient_context",
                            "probably_supported", "unclassified_edit"), source,
                   req.document_offset + start, req.document_offset + end)


def changes(original, replacement):
    return [(i, j, replacement[k:l])
            for op, i, j, k, l in SequenceMatcher(None, original, replacement, autojunk=False).get_opcodes()
            if op != "equal"]


def protected_edit(req, start, original, replacement):
    # Permit adjacent quote/tag punctuation while protecting words, interior whitespace and clause content.
    for i, j, value in changes(original, replacement):
        for lo, hi in req.protected:
            if max(start + i, lo) < min(start + j, hi):
                return True
            if i == j and value:
                boundary = start + i
                if lo < boundary < hi or (boundary == lo and value[-1].isalnum()) or (
                    boundary == hi and value[0].isalnum()
                ):
                    return True
    return False


def validate_output(req, raw, metrics=None):
    req.validate()
    result = Result(req.revision, raw=raw[:MAX_RESPONSE], metrics=metrics or {},
                    document_offset=req.document_offset)
    form = schema(req.mode)
    try:
        if len(raw.encode()) > MAX_RESPONSE:
            raise ValueError("Oversized output")
        data = json.loads(raw, object_pairs_hook=unique_fields)
        if not isinstance(data, dict) or data.keys() != set(form["required"]):
            raise ValueError("Invalid result fields")
        if req.mode == "A":
            verdict, why = data["verdict"], data["why"]
            if verdict not in VERDICTS or not isinstance(why, str) or not 0 < len(why) <= 600:
                raise ValueError("Invalid review verdict")
            if re.search(r"(?:https?://|\bBlue Book rule\b)", why, re.I):
                raise ValueError("Unsupported source attribution")
            why.encode("utf-8", errors="strict")
            item = req.findings[0]
            result.findings.append(make_finding(req, item.start, item.end, item.category, verdict,
                                                why, rule=item.rule_id))
            result.abstain = verdict == "insufficient_context"
            return result
        rows = data["findings"]
        if type(data["abstain"]) is not bool or not isinstance(rows, list) or len(rows) > form["properties"]["findings"]["maxItems"]:
            raise ValueError("Invalid findings array")
        if data["abstain"] and rows:
            raise ValueError("Abstention with findings")
        result.abstain = data["abstain"]
    except (ValueError, RecursionError) as exc:
        result.status = "invalid_output"
        result.problems.append(str(exc))
        return result
    fields = form["properties"]["findings"]["items"]
    for row in rows:
        try:
            finding = validate_finding(req, row, fields)
            if any(f.start < finding.end and finding.start < f.end for f in result.findings):
                raise ValueError("Overlapping findings")
            result.findings.append(finding)
        except (ValueError, UnicodeError) as exc:
            result.problems.append(str(exc))
    if result.problems:
        result.status = "rejected_fields"
    return result


def validate_finding(req, row, fields):
    if not isinstance(row, dict) or not set(fields["required"]) <= row.keys() <= fields["properties"].keys():
        raise ValueError("Invalid finding fields")
    quote, category, kind, why, edit = (row[key] for key in ("quote", "category", "kind", "why", "edit"))
    if not all(isinstance(x, str) for x in (quote, category, kind, why)):
        raise ValueError("Invalid field types")
    if not 0 < len(quote) <= 650 or not 0 < len(why) <= 600 or kind not in CLASSES or category not in CATEGORIES:
        raise ValueError("Invalid finding content")
    if req.category is not None and category != req.category:
        raise ValueError("Unexpected category")
    before = row.get("before", "")
    if not isinstance(before, str) or len(before) > 120:
        raise ValueError("Invalid location cue")
    all_matches = list(matches(req.text, quote))
    locations = [i for i in all_matches if req.text[:i].endswith(before)]
    if len(locations) != 1:
        raise ValueError("Ambiguous or fabricated quote" if all_matches else "Fabricated quote")
    start = locations[0]
    rule = row.get("rule")
    if rule is not None and (not isinstance(rule, str) or rule not in req.guidance):
        raise ValueError("Unverified rule identifier")
    if re.search(r"(?:https?://|\bBlue Book rule\b)", why, re.I):
        raise ValueError("Unsupported source attribution")
    if edit is not None:
        if not isinstance(edit, str) or len(edit) > 800 or edit == quote:
            raise ValueError("Invalid replacement")
        edit.encode("utf-8", errors="strict")
        if edit == "null" and len(quote.split()) > 1:
            raise ValueError("Literal null in a multiword replacement")
        if kind != "probable_error":
            raise ValueError("Uncertain or preference edit")
        if protected_edit(req, start, quote, edit):
            raise ValueError("Protected dialogue or vocabulary violation")
    why.encode("utf-8", errors="strict")
    return make_finding(req, start, start + len(quote), category, kind, why, edit, rule)
