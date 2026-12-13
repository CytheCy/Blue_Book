"""GUI-independent rule metadata and dispatch. Spelling and implemented comma patterns are registered."""
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol, TYPE_CHECKING

if TYPE_CHECKING:
    from . import Finding


class Category(StrEnum):
    SPELLING = "spelling"
    COMMAS = "commas"
    PUNCTUATION = "punctuation"
    GRAMMAR = "grammar"
    DIALOGUE = "dialogue"
    STYLE = "style"


class Severity(StrEnum):
    ERROR = "error"
    WARNING = "warning"
    SUGGESTION = "suggestion"


@dataclass(frozen=True)
class RuleDefinition:
    identifier: str
    category: Category
    name: str
    description: str
    enabled: bool = True
    severity: Severity = Severity.WARNING
    reference: str | None = None
    subcategory: str | None = None
    conditions: tuple[str, ...] = ()
    exceptions: tuple[str, ...] = ()
    ignore_options: tuple[str, ...] = ("once", "all")
    positive_examples: tuple[str, ...] = ()
    negative_examples: tuple[str, ...] = ()


SPELLING_RULE = RuleDefinition("spelling.dictionary", Category.SPELLING, "Dictionary spelling",
    "Word not found in the American English or personal dictionary.", severity=Severity.ERROR)
RULES: tuple[RuleDefinition, ...] = (SPELLING_RULE,)


class Rule(Protocol):
    """Contract for independently enabled rule providers."""
    definition: RuleDefinition

    def check(self, text: str) -> list["Finding"]:
        ...


def execute_rules(text, config, rules):
    """Dispatch independently enabled rules; allow overlaps and insertion ranges."""
    findings = []
    for rule in rules:
        if config.is_enabled(rule.definition):
            for finding in rule.check(text):
                if finding.end > len(text):
                    raise ValueError(f"{finding.rule_id}: finding exceeds snapshot")
                findings.append(finding)
    return findings

# Deferred entries remain only in the versioned inventory, never in executable controls.
from .catalog import COMMA_RULES, PUNCTUATION_RULES, GRAMMAR_RULES, FICTION_RULES
RULES = (SPELLING_RULE, *COMMA_RULES, *PUNCTUATION_RULES, *GRAMMAR_RULES, *FICTION_RULES)
