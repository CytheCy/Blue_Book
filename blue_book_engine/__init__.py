"""Public GUI-independent engine API. Imports load metadata but never native libraries, models or Qt."""
from dataclasses import dataclass, field
from collections.abc import Mapping
from .rules import Category, RuleDefinition, Severity, RULES


@dataclass(frozen=True)
class CheckConfig:
    enabled_categories: frozenset[Category] = field(default_factory=lambda: frozenset(Category))
    rule_overrides: Mapping[str, bool] = field(default_factory=dict)

    check_narration: bool = True
    check_dialogue: bool = True
    show_optional: bool = False
    suppress_low_confidence: bool = True
    serial_comma: str = "either"

    punctuation_narration: bool = True
    punctuation_dialogue: bool = True
    punctuation_optional: bool = False
    em_dash_spacing: str = "either"
    ellipsis_representation: str = "either"

    grammar_narration: bool = True
    grammar_dialogue: bool = False
    grammar_optional: bool = False
    grammar_probable: bool = False
    grammar_suppress_uncertain: bool = True
    grammar_dialogue_reviews: bool = False
    narration_tense: str = "unspecified"

    dialogue_policy: str = "standard"
    dialogue_custom_rules: tuple[str, ...] = ()
    style_narration: bool = True
    style_dialogue: bool = False
    style_suggestions: bool = True
    style_observations: bool = False
    style_matching: str = "context"
    style_exclusions: tuple[str, ...] = ()
    filter_words: tuple[str, ...] = field(default_factory=lambda: __import__('blue_book_engine.fiction',fromlist=['FILTER']).FILTER)
    weasel_words: tuple[str, ...] = field(default_factory=lambda: __import__('blue_book_engine.fiction',fromlist=['WEASEL']).WEASEL)
    filler_words: tuple[str, ...] = field(default_factory=lambda: __import__('blue_book_engine.fiction',fromlist=['FILLER']).FILLER)
    redundant_phrases: tuple[str, ...] = field(default_factory=lambda: __import__('blue_book_engine.fiction',fromlist=['REDUNDANCY']).REDUNDANCY)
    contractions: Mapping[str, str] = field(default_factory=lambda: dict(__import__('blue_book_engine.fiction',fromlist=['CONTRACTIONS']).CONTRACTIONS))
    custom_rules: tuple = ()
    max_sentence_words: int = 40
    dialogue_max_words: int = 60
    max_total_clauses: int = 8
    max_nesting_depth: int = 4
    max_subordinate_clauses: int = 4
    repetition_window: str = "words"
    repetition_case_sensitive: bool = False
    repetition_inflections: bool = False
    repetition_narration: bool = True
    repetition_dialogue: bool = False
    repetition_terminology: tuple[str, ...] = ()
    repetition_expressions: tuple[str, ...] = ()
    repetition_min_length: int = 5
    repetition_count: int = 3
    repetition_distance: int = 100
    repetition_ignored: tuple[str, ...] = ()
    repetition_exclude_names: bool = True
    repetition_exclude_dialogue: bool = True

    def __post_init__(self):
        from .editorial import CustomRule
        if not isinstance(self.custom_rules,(list,tuple)) or not all(isinstance(r,CustomRule) for r in self.custom_rules): raise ValueError('Custom rules must be validated CustomRule objects')
        object.__setattr__(self,'enabled_categories',frozenset(Category(x) for x in self.enabled_categories))
        if not isinstance(self.rule_overrides,Mapping) or not all(isinstance(k,str) and not any(0xD800<=ord(c)<=0xDFFF for c in k) and type(v) is bool for k,v in self.rule_overrides.items()): raise ValueError('Invalid rule switches')
        for name in ('style_exclusions','filter_words','weasel_words','filler_words','redundant_phrases','repetition_ignored','dialogue_custom_rules','repetition_terminology','repetition_expressions'):
            value=getattr(self,name)
            if not isinstance(value,(list,tuple)) or len(value)>10000 or not all(isinstance(x,str) and 0<len(x)<=256 and not any(0xD800<=ord(c)<=0xDFFF for c in x) for x in value): raise ValueError('Invalid expression list '+name)
        if not isinstance(self.contractions,Mapping) or len(self.contractions)>10000 or not all(isinstance(k,str) and isinstance(v,str) and 0<len(k)<=256 and 0<len(v)<=256 and not any(0xD800<=ord(c)<=0xDFFF for c in k+v) for k,v in self.contractions.items()): raise ValueError('Invalid contractions')
        if self.repetition_window not in ('words','sentences'): raise ValueError('Invalid repetition window')
        for f in __import__('dataclasses').fields(self):
            if type(f.default) is bool and type(getattr(self,f.name)) is not bool: raise ValueError('Expected boolean '+f.name)
        for name, choices in [('serial_comma',('either','require','omit')),('em_dash_spacing',('either','closed','spaced')),('ellipsis_representation',('either','unicode','dots'))]:
            if getattr(self,name) not in choices: raise ValueError('Invalid '+name)
        if self.narration_tense not in ('present','past','unspecified'): raise ValueError('Invalid narration tense')
        if self.dialogue_policy not in ('standard','conservative','punctuation_only','custom'): raise ValueError('Invalid dialogue policy')
        if self.style_matching not in ('context','strict'): raise ValueError('Invalid matching mode')
        for name in ('max_sentence_words','dialogue_max_words','max_total_clauses','max_nesting_depth','max_subordinate_clauses','repetition_min_length','repetition_count','repetition_distance'):
            if type(getattr(self,name)) is not int or not 1 <= getattr(self,name) <= 10000: raise ValueError('Invalid threshold '+name)

    def is_enabled(self, rule: RuleDefinition) -> bool:
        return rule.category in self.enabled_categories and self.rule_overrides.get(
            rule.identifier, rule.enabled
        )


@dataclass(frozen=True)
class TextEdit:
    start: int
    end: int
    expected: str
    replacement: str

@dataclass(frozen=True)
class Correction:
    label: str
    edits: tuple[TextEdit, ...]

    def apply(self, text):
        ordered = sorted(self.edits, key=lambda e: e.start)
        boundary = 0
        for edit in ordered:
            if not boundary <= edit.start <= edit.end <= len(text) or text[edit.start:edit.end] != edit.expected:
                raise ValueError("Stale or overlapping correction")
            boundary = edit.end
        for edit in reversed(ordered):
            text = text[:edit.start] + edit.replacement + text[edit.end:]
        return text

@dataclass(frozen=True)
class Finding:
    """Half-open [start, end) Python code-point offsets in the exact input text."""
    rule_id: str
    start: int
    end: int
    explanation: str
    suggestions: tuple[str, ...] = ()
    severity: Severity = Severity.WARNING
    confidence: float = 1.0
    definite: bool = True
    category: Category = Category.SPELLING
    rule_name: str = ""
    original_text: str = ""
    source_reference: str | None = None
    revision: int = 0
    classification: str = "definite"
    corrections: tuple[Correction, ...] = ()
    related_locations: tuple[tuple[int, int], ...] = ()
    display_start: int | None = None
    display_end: int | None = None

    def __post_init__(self):
        if not 0 <= self.start <= self.end:
            raise ValueError("Invalid finding range")
        if not 0 <= self.confidence <= 1:
            raise ValueError("Confidence must be between 0 and 1")


def check(text: str, config: CheckConfig | None = None) -> list[Finding]:
    """Synchronous offline check; reuse analyzers in a caller-owned worker for repeated calls."""
    if not isinstance(text, str):
        raise TypeError("text must be str")
    config = config or CheckConfig()
    result = []
    if Category.SPELLING in config.enabled_categories and text:
        from .spelling import SpellingAnalyzer
        from .dictionary import Hunspell
        dictionary = Hunspell()
        try:
            from .editorial import vocabulary
            result.extend(SpellingAnalyzer(dictionary).check(text, config, personal=vocabulary(config.custom_rules)))
        finally:
            dictionary.close()
    from .parser import SpacyParser
    grammar_parser = SpacyParser()
    if Category.COMMAS in config.enabled_categories and text:
        from .commas import CommaAnalyzer
        comma_analyzer = CommaAnalyzer(grammar_parser)
        grammar_parser = comma_analyzer.parser
        result.extend(comma_analyzer.check(text, config))
    if Category.PUNCTUATION in config.enabled_categories and text:
        from .punctuation import PunctuationAnalyzer
        result.extend(PunctuationAnalyzer(grammar_parser).check(text, config))
    if Category.GRAMMAR in config.enabled_categories and text:
        from .grammar import GrammarAnalyzer
        result.extend(GrammarAnalyzer(grammar_parser).check(text, config))
    if {Category.DIALOGUE, Category.STYLE} & config.enabled_categories and text:
        from .fiction import FictionAnalyzer
        from .fiction_document import FictionDocument
        result.extend(FictionDocument(config,grammar_parser).update(text))
    return result


def to_qt_position(text: str, offset: int) -> int:
    """Convert a Python boundary to a UTF-16 boundary without importing Qt."""
    if not 0 <= offset <= len(text):
        raise ValueError("Offset outside text")
    return len(text[:offset].encode("utf-16-le")) // 2


def from_qt_position(text: str, position: int) -> int:
    """Reject out-of-range positions and boundaries inside surrogate pairs."""
    if position < 0:
        raise ValueError("Position outside text")
    units = 0
    for index, char in enumerate(text):
        if units == position:
            return index
        units += 2 if ord(char) > 0xFFFF else 1
        if units > position:
            raise ValueError("Position splits a surrogate pair")
    if units == position:
        return len(text)
    raise ValueError("Position outside text")
