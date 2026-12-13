# Document statistics

Open **Editorial → Document statistics**. This optional live dock calculates locally on a background worker after debounced edits and completed local analysis. It reports words, estimated sentences/paragraphs, average and longest sentence length, estimated quoted/dialogue and narration percentages, enabled filter/passive/adverb/repetition/custom findings, and counts by category. It does not run a full new grammatical analysis or produce a literary-quality score.

The sentence splitter is approximate. All quotations, including uncertain ones, contribute to the dialogue estimate. The complementary narration percentage also includes some non-dialogue regions. Finding counts reflect currently completed, enabled checks. Several adverb rules may describe the same adverb. For these reasons this is an initial statistical view, not a precise grammatical inventory. Updates follow analysis automatically while the dock is visible.

The reusable DocumentIndex tracks paragraph word/phrase/opening occurrences incrementally. The GUI shares a cached document index with repetition observations. Closing/hiding the dock stops statistics snapshots; repetition can still run when independently enabled. See [engine integration](fiction-engine.md).

Stage 6B implementation and measurement limits: [completion report](stage-6b-report.md).
