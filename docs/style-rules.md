# Style rules

All patterns below are restricted, partially implemented coverage. Default state refers to the individual rule; category and visibility controls also apply. Findings express conventions or observations, never a writing-quality score. Evaluation examples are agent-authored synthetic templates, not independently human reviewed. Development examples are separate from holdouts.

All 25 Style patterns start disabled. Narration is checked by default when a rule is explicitly enabled; dialogue is excluded. Context matching and strict prohibited-word matching are distinct. No subjective sentence rewrites are generated. Repetition is paragraph-local; structural nesting thresholds, inflection-aware repetition and semantic phrase equivalence remain incomplete.

## style.filter — Filter words

Perception or thought attribution may distance a reader. Literal meanings and character voice may justify it.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Filter words; restricted pattern implementation in `fiction.py`. Parsed verb with a complement clause or a perceived object plus participial clause; strict mode instead matches configured spellings.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: Jeffrey sees a robot standing beside the door.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.weasel — Hedges and uncertainty

A qualifying expression marks uncertainty. Retain it when uncertainty is meaningful.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Weasel words; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: Perhaps the signal will return.
- Holdout: TP 8, FP 0, FN 0; pooled over 56 records in this category.

## style.filler — Qualifiers

This qualifier may be intentional. Review its contribution rather than automatically deleting it.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Filler words; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: The robot is very tall.
- Holdout: TP 8, FP 0, FN 0; pooled over 56 records in this category.

## style.passive — Passive voice

A parsed passive presents the recipient of an action. Passive voice is grammatical and may be appropriate.

- Classification: informational; severity: suggestion; default: disabled.
- Detection: Passive voice; restricted pattern implementation in `fiction.py`. Parsed auxiliary-passive relationship; ambiguous opened/closed/broken/tired/worried/excited without a by phrase is excluded.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: The container is opened by Jeffrey.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.speech_adverb — Speech-tag adverbs

This adverb modifies a speech tag. Review whether the emotional description is useful.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Adverbs; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: “Leave,” she says angrily.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.action_adverb — Action-verb adverbs

This parsed adverb modifies an action verb; it may convey essential information.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Adverbs; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: She walks slowly.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.ly_adverb — Adverbs ending in -ly

A parsed adverb ends in -ly. Adverbs are legitimate parts of speech.

- Classification: informational; severity: suggestion; default: disabled.
- Detection: Adverbs; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: She walks slowly.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.stacked_adverbs — Consecutive adverbs

Several parsed adverbs occur consecutively. Review their combined meaning.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Adverbs; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: She walks very slowly.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.intensifier — Intensifying adverbs

An intensifier increases degree; retain it if that degree matters.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Adverbs; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: She is really tired.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.redundant_adverb — Potentially redundant adverbs

This configured verb/adverb pair may repeat meaning; emphasis may be intentional.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Adverbs; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: They whisper quietly.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.redundancy — Redundant expressions

This configured phrase repeats part of its meaning. Context and emphasis may justify it.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Redundancy; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: She will return back.
- Holdout: TP 8, FP 0, FN 0; pooled over 56 records in this category.

## style.duplicate — Consecutive duplicate words

Adjacent duplicate words may be accidental; deliberate repetition and grammatical had had or that that are accepted.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Repetition; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: She opens the the door.
- Holdout: TP 8, FP 0, FN 0; pooled over 56 records in this category.

## style.repetition — Nearby distinctive words

A distinctive word repeats within the configured local window. Repetition can be deliberate.

- Classification: informational; severity: suggestion; default: disabled.
- Detection: Repetition; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: The container opens. A container falls. Another container breaks.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.phrase_repetition — Repeated phrases

The same three-word phrase occurs more than once in this paragraph.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Repetition; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: The metal container opens. The metal container falls.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.openings — Repeated sentence openings

Several sentences start with the same two words. Parallel structure may be intentional.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Repetition; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: She opens doors. She opens boxes. She opens hatches.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.weak — Indirect verb constructions

This construction marks onset, attempt or ability. Removing it could change the event.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Weak verbs; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: Jeffrey begins to walk.
- Holdout: TP 8, FP 0, FN 0; pooled over 56 records in this category.

## style.length — Sentence length and complexity

A measured sentence exceeds a configured recommendation; length is not a grammatical error.

- Classification: informational; severity: suggestion; default: disabled.
- Detection: Sentence length; restricted pattern implementation in `fiction.py`. Parsed sentence word count or subordinate/complement clause count exceeds configured thresholds; unfinished cursor text is excluded.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: She opens the door and walks into the silent empty room.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.fragment — Complete narration preference

This completed narration lacks a parsed finite independent clause. Fragments can be deliberate.

- Classification: preference; severity: suggestion; default: disabled.
- Detection: Sentence fragments; restricted pattern implementation in `fiction.py`. Completed narration with a preposition and no finite main clause; plural-noun roots are excluded to reduce invented-word ambiguity.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: A large metal container beside the door.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.contractions — Contraction opportunities

An author-selected contraction convention applies. Emphasis can justify an expanded form.

- Classification: preference; severity: suggestion; default: disabled.
- Detection: Contractions; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: They are not leaving.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.avoid_contractions — Expanded forms preferred

An author-selected convention prefers the expanded form.

- Classification: preference; severity: suggestion; default: disabled.
- Detection: Contractions; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: They aren't leaving.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.tense — Local coordinated tense

A locally coordinated verb differs from the explicitly selected narration tense; memories and conditionals are excluded.

- Classification: preference; severity: suggestion; default: disabled.
- Detection: Narrative tense; restricted pattern implementation in `fiction.py`. Present/past mismatch between locally coordinated parsed finite verbs, with explicit exclusions for memory, temporal markers and conditionals.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: Jeffrey opens the door and walked inside.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.emotion — Direct emotional descriptions

Directly naming emotion can be useful. An author may instead choose actions or dialogue; no replacement is invented.

- Classification: informational; severity: suggestion; default: disabled.
- Detection: Show-don’t-tell observations; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: She feels nervous.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.cliche — Configured clichés

A configured familiar expression occurs. Familiar language can be intentional.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Additional observations; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: The metal is cold as ice.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.wordiness — Potentially wordy phrases

A configured indirect phrase occurs. Review it in context.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Additional observations; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: She waits in order to see.
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.

## style.exclamations — Repeated exclamation marks

Repeated exclamation marks create emphasis; review under the selected convention.

- Classification: editorial; severity: suggestion; default: disabled.
- Detection: Additional observations; restricted pattern implementation in `fiction.py`. Explicit local speech/action structure, parsed adverb relationship, or configured word/phrase pattern. See original example and development test for supported scope.
- Exceptions: non-prose, explicit monologue, disabled regions, and uncertain semantic cases. Non-prose excluded; ambiguous semantics are not resolved.
- Limitations: Local patterns only; semantic interpretation deferred. No general semantic equivalence or author-intent inference.
- Rationale/source: Optional editorial convention selected by the author; not attributed to GrammarBook.
- Original development example: Run!!
- Holdout: No separate frozen per-rule evaluation; development tests only. Accuracy remains unestablished.



Stage 6B adds structured custom rule forms, declarative repetition thresholds, expanded complexity controls, recoverable settings and document observations. See [the Stage 6B completion report](stage-6b-report.md) for exact support, measurements and remaining validation. Existing stable rule identifiers remain unchanged.
