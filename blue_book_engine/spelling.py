"""Reusable rule execution over immutable snapshots; no GUI or system writes."""
from dataclasses import dataclass
import unicodedata
from collections.abc import Mapping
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

def preferred_words(config):
    """Active replacement tokens retain their explicitly configured spelling."""
    if Category.STYLE not in config.enabled_categories:
        return {}
    return {key(t.text): t.text for r in config.custom_rules
            if r.enabled and r.rule_type == 'match' and r.replacement
            and config.rule_overrides.get(r.identifier, True) for t in tokens(r.replacement)}


def one_edit(a, b):
    """A single insertion, deletion, substitution or adjacent transposition."""
    if abs(len(a) - len(b)) > 1 or a == b:
        return False
    if len(a) < len(b):
        a, b = b, a
    i = next((j for j, c in enumerate(b) if c != a[j]), len(b))
    if len(a) > len(b):
        return a[i+1:] == b[i:]
    return a[i+1:] == b[i+1:] or a[i:i+2] == b[i:i+2][::-1] and a[i+2:] == b[i+2:]


def ranked_suggestions(dictionary, word, personal=()):
    """Keep native order for ties. Never learn a term from the document."""
    normalized = unicodedata.normalize('NFC', word.replace('’', "'"))
    lower = normalized.casefold()
    native = dictionary.suggest(normalized)
    suffix = normalized[-2:] if lower.endswith("'s") else ""
    stem = lower[:-2] if suffix else lower
    preferred = []
    if len(stem) >= 4:
        for term in personal:
            if one_edit(stem, term):
                value = personal[term] if isinstance(personal, Mapping) else term
                if word.isupper():
                    value = value.upper()
                elif word[0].isupper() and value.islower():
                    value = value[:1].upper() + value[1:]
                preferred.append(value + suffix)
    # Hunspell sometimes omits a direct swap from the truncated candidate list.
    swaps = []
    if 4 <= len(lower) <= 32 and lower.isalpha() and normalized.islower():
        for i in range(len(lower)-1):
            candidate = lower[:i] + lower[i:i+2][::-1] + lower[i+2:]
            if candidate != lower and dictionary.spell(candidate):
                swaps.append(candidate)
    def priority(candidate):
        c = candidate.casefold()
        if c.replace("'", "") == lower.replace("'", "") and c.endswith("n't"):
            return 0
        if c in swaps or c.replace(' ', '') == lower and lower == 'alot':
            return 1
        return 2
    ranked = sorted(set(preferred)) + sorted((*native, *swaps), key=priority)
    if '’' in word:
        ranked = [x.replace("'", "’") for x in ranked]
    return tuple(dict.fromkeys(x for x in ranked if x != word))[:8]


class SpellingAnalyzer:
    definition = DEFINITION
    def __init__(self, dictionary):
        self.dictionary = dictionary

    def check(self, text, config=None, *, options=None, personal=frozenset(), revision=0, cancelled=lambda: False, suggestions=True):
        config, options = config or CheckConfig(), options or SpellingOptions()
        if not config.is_enabled(self.definition):
            return []
        preferred = preferred_words(config)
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
                if key(w) in personal or key(w) in preferred or self.dictionary.spell(w):
                    return True
                if w.lower().endswith("'s") and (key(w[:-2]) in personal or key(w[:-2]) in preferred
                                                 or key(w[:-2]) in ("today","yesterday","tomorrow")):
                    return True
                return False
            if correct(normalized) or ('-' in normalized and all(correct(w) for w in normalized.split('-'))):
                continue
            choices = ()
            if suggestions:
                terms = personal
                if preferred:
                    terms = {**(personal if isinstance(personal, Mapping) else {x: x for x in personal}), **preferred}
                choices = ranked_suggestions(self.dictionary, word, terms)
            result.append(Finding(self.definition.identifier, token.start, token.end,
                self.definition.description, choices,
                severity=Severity.ERROR, category=Category.SPELLING, rule_name=self.definition.name,
                original_text=word, revision=revision))
        return result
