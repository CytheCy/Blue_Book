"""Reusable rule execution over immutable snapshots; no GUI or system writes."""
from dataclasses import dataclass
import unicodedata
from . import Finding, CheckConfig
from .rules import Category, Severity, SPELLING_RULE
from .tokenization import tokens, key

DEFINITION = SPELLING_RULE

@dataclass(frozen=True)
class SpellingOptions:
    ordinary: bool = True
    capitalized: bool = True
    numbers: bool = False
    hyphenated: bool = True

class SpellingAnalyzer:
    definition = DEFINITION
    def __init__(self, dictionary):
        self.dictionary = dictionary

    def check(self, text, config=None, *, options=None, personal=frozenset(), revision=0, cancelled=lambda: False, suggestions=True):
        config, options = config or CheckConfig(), options or SpellingOptions()
        if not config.is_enabled(self.definition):
            return []
        result = []
        for token in tokens(text):
            if cancelled():
                return []
            word = token.text
            if len(word) > 128 or '_' in word or not any(c.isalpha() for c in word):
                continue
            if any(c.isdigit() for c in word) and not options.numbers:
                continue
            if '-' in word and not options.hyphenated:
                continue
            if not (options.capitalized if word[0].isupper() else options.ordinary):
                continue
            normalized = unicodedata.normalize('NFC', word.replace('’', "'"))
            def correct(w):
                if key(w) in personal or self.dictionary.spell(w):
                    return True
                if w.lower().endswith("'s") and key(w[:-2]) in personal:
                    return True
                return False
            if correct(normalized) or ('-' in normalized and all(correct(w) for w in normalized.split('-'))):
                continue
            result.append(Finding(self.definition.identifier, token.start, token.end,
                self.definition.description, self.dictionary.suggest(normalized) if suggestions else (),
                severity=Severity.ERROR, category=Category.SPELLING, rule_name=self.definition.name,
                original_text=word, revision=revision))
        return result
