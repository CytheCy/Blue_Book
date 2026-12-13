# Fiction engine integration

Stage 6 additions operate locally, without Qt, model downloads, network requests, or new dependencies. The existing optional spaCy parser runs on CPU. Metadata lives in `blue_book_engine/fiction_catalog.json`; executable logic lives in `fiction.py`. Stable IDs are never derived from display names. Existing IDs and settings remain intact.

```python
from blue_book_engine.editorial import built_in_profiles, CustomRule, export_rules, preview_import, merge_rules
from blue_book_engine.fiction_document import FictionDocument

profile = built_in_profiles()[2]  # Explicit choice: Custom Author Profile
session = FictionDocument(profile.config())
text = 'The woman enters.\n“Ready?” She asks.'
findings = session.update(text)
stats = session.statistics()
# A finding's correction is only a proposal. Explicitly select it before applying:
for finding in findings:
    print(finding.rule_id, finding.classification, finding.explanation)
```

`FictionAnalyzer.check(text, config, revision=0, cancelled=..., incoming=DelimiterState(), completed=False)` analyzes one paragraph, capped at 24,000 characters. Pass a caller-owned `SentenceParser` to reuse syntactic analysis. `FictionDocument.update` supports larger documents, shifts corrections and related locations into document coordinates, preserves unchanged paragraph identities across insertions, and propagates quotation state. Splitting and output assembly remain linear in manuscript length; tokenization and syntactic work reuse unchanged blocks. Call it on a worker. Cancellation returns no findings; a subsequent update reconciles state. Configure clears findings but retains statistics indexing. Sessions are caller-owned and must not be mutated concurrently.

The GUI uses the established bounded paragraph worker and revision guards, separate from spelling. Quote-boundary propagation stops when outgoing state stabilizes. A persistent FictionAnalyzer retains the custom literal index across batches. Disabled rules do not detect patterns. Hidden observations do not request syntactic analysis. Stage 6B connects document repetition through a separate low-priority worker, caches per-block occurrence candidates and relative-distance window decisions, and rebases related positions to the anchor block for popup navigation. Document assembly remains linear; unchanged blocks are not retokenized or reparsed.

`document_statistics(text, findings)` and `DocumentIndex.snapshot` provide estimates, not quality scores. Index updates replace only modified paragraph counts. The GUI live statistics dock requests debounced snapshots on the document worker while visible; hidden docks request no snapshots. Its sentence splitter is approximate, and adverb counts count enabled findings rather than all grammatical adverbs. Quoted words include uncertain quotations. Findings excluded by configuration are absent from statistics.

Custom rules are immutable `CustomRule` objects. `CustomMatcher` uses a Unicode literal automaton for whole-word, phrase, substring and explicit inflection matching. `vocabulary(rules)` makes preferred replacements available to spelling without modifying the personal dictionary file. `export_rules`, `preview_import`, and `merge_rules` implement portable definitions without executing user code. `read_mappings` and `write_mappings` support UTF-8 pipe mappings.

Finding classification values preserve the existing API: `definite` means a restricted objective error; `probable` means probable error; `editorial` means suggestion; `preference` means configured preference violation; `informational` means observation. Old Grammar optional findings still use `optional`. Certainty of matching a custom term does not make it a grammatical error.

All corrections use the existing immutable Correction/TextEdit infrastructure. Apply verifies expected text and nonoverlapping offsets. The GUI additionally checks generation, document revision/anchor and text before applying one undoable transaction. No subjective passage rewrites or character actions are generated.


Stage 6B complexity definitions, suffix normalization, schema limits, scheduling, cancellation recovery and remaining constraints are detailed in [the Stage 6B report](stage-6b-report.md). `standardized_metadata()` provides a compatible common view over older catalogs without changing stable IDs. GUI objective partial results precede Style within each paragraph, using the same parser cache; this is not a preemptive process scheduler. `FictionDocument` suppresses local repetition rules and owns document-level repetition. Direct `FictionAnalyzer` remains a paragraph API; use `FictionDocument` for custom repetition thresholds.
