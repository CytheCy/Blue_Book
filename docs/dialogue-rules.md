# Dialogue rules

All patterns below are restricted, partially implemented coverage. Default state refers to the individual rule; category and visibility controls also apply. Findings express conventions or observations, never a writing-quality score. Evaluation examples are agent-authored synthetic templates, not independently human reviewed. Development examples are separate from holdouts.

Six objective patterns start enabled; six preference/observation patterns start disabled. Quote identification is conservative and explicitly uncertain without attribution. Nested single quotes are recognized within double quotes; multi-paragraph quote state is preserved. Semantic speaker identity, unmarked internal monologue, unusual tag verbs, missing continuation openers and reliable missing closure judgments remain unsupported beyond existing Punctuation diagnostics. Ellipses and em dashes retain their separate meanings.

## dialogue.tag_punctuation — Comma before a following speech tag

A following speech attribution connects to the quotation with a comma rather than a period.

- Classification: definite; severity: warning; default: enabled.
- Detection: Dialogue tags; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: [Quotation and dialogue conventions](https://www.grammarbook.com/punctuation/quotes.asp) (verified 2026-12-06).
- Original development example: “I understand.” she says.
- Holdout: TP 24, FP 0, FN 0; pooled over 144 records in this category.

## dialogue.tag_capitalization — Lowercase pronoun in a speech tag

A pronoun in a continuing speech attribution stays lowercase after a question, exclamation or comma.

- Classification: definite; severity: warning; default: enabled.
- Detection: Dialogue capitalization; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: [Quotation and dialogue conventions](https://jenniadlima.naiwe.org/dialogue-and-action-tags/) (verified 2026-12-06).
- Original development example: “Ready?” She asks.
- Holdout: TP 24, FP 0, FN 0; pooled over 144 records in this category.

## dialogue.beat_punctuation — Separate an independent action beat

An independent physical action is a separate sentence, not a speech attribution.

- Classification: definite; severity: warning; default: enabled.
- Detection: Action beats; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: [Quotation and dialogue conventions](https://jenniadlima.naiwe.org/dialogue-and-action-tags/) (verified 2026-12-06).
- Original development example: “Ready,” she closes the door.
- Holdout: TP 24, FP 0, FN 0; pooled over 144 records in this category.

## dialogue.beat_capitalization — Capitalize an independent action beat

A new action sentence begins with a capital letter.

- Classification: definite; severity: warning; default: enabled.
- Detection: Action beats; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: [Quotation and dialogue conventions](https://jenniadlima.naiwe.org/dialogue-and-action-tags/) (verified 2026-12-06).
- Original development example: “Ready?” she opens the door.
- Holdout: TP 24, FP 0, FN 0; pooled over 144 records in this category.

## dialogue.opening — Capitalize an attributed full quotation

A complete attributed quotation starts with a capital letter; mid-sentence excerpts are accepted.

- Classification: definite; severity: warning; default: enabled.
- Detection: Dialogue capitalization; restricted pattern implementation in `fiction.py`. Explicit preceding speech tag introduces a quote with lowercase first character, excluding comma-delimited interruptions.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: [Quotation and dialogue conventions](https://www.grammarbook.com/punctuation/quotes.asp) (verified 2026-12-06).
- Original development example: Jill says, “hello.”
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## dialogue.resumption — Continued dialogue capitalization

A quotation continuing after a comma-delimited speech tag normally continues the same sentence.

- Classification: definite; severity: warning; default: enabled.
- Detection: Interrupted dialogue; restricted pattern implementation in `fiction.py`. Uppercase non-I pronoun after a comma-delimited interrupted speech tag; proper names remain capitalized.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: [Quotation and dialogue conventions](https://www.grammarbook.com/punctuation/quotes.asp) (verified 2026-12-06).
- Original development example: “I thought,” she says, “You were leaving.”
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## dialogue.tags_after — Review tags after dialogue

Author-selected convention; conventional tags and paragraph structures can be valid. Review without inventing actions.

- Classification: preference; severity: suggestion; default: disabled.
- Detection: Dialogue-specific preferences; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: “Ready,” Jill says.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## dialogue.tags_before — Review tags before dialogue

Author-selected convention; conventional tags and paragraph structures can be valid. Review without inventing actions.

- Classification: preference; severity: suggestion; default: disabled.
- Detection: Dialogue-specific preferences; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: Jill says, “Ready.”
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## dialogue.tags_interrupt — Preserve uninterrupted speech

Author-selected convention; conventional tags and paragraph structures can be valid. Review without inventing actions.

- Classification: preference; severity: suggestion; default: disabled.
- Detection: Interrupted dialogue; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: “I thought,” she says, “you were leaving.”
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## dialogue.repeated_tags — Repeated speech tags

Author-selected convention; conventional tags and paragraph structures can be valid. Review without inventing actions.

- Classification: preference; severity: suggestion; default: disabled.
- Detection: Dialogue tags; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: “One,” she says. “Two,” she says. “Three,” she says.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## dialogue.beats_before — Prefer action before dialogue

Author-selected convention; conventional tags and paragraph structures can be valid. Review without inventing actions.

- Classification: preference; severity: suggestion; default: disabled.
- Detection: Dialogue-specific preferences; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: “Ready,” Jill says.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## dialogue.speakers — Review explicit speaker changes

Author-selected convention; conventional tags and paragraph structures can be valid. Review without inventing actions.

- Classification: informational; severity: suggestion; default: disabled.
- Detection: Dialogue paragraph structure; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: “Yes,” Jill says. “No,” Jeffrey replies.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.



Stage 6B adds structured custom rule forms, declarative repetition thresholds, expanded complexity controls, recoverable settings and document observations. See [the Stage 6B completion report](stage-6b-report.md) for exact support, measurements and remaining validation. Existing stable rule identifiers remain unchanged.
