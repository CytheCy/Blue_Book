# Stage 6 deterministic engineering closure

**Stage 6 engineering closed on December 12, 2026.** The development target is general-purpose Fedora Linux running KDE Plasma and Wayland. The HP EliteBook 830 G5, Core i5-8350U and 16 GB RAM provide the reference baseline. Stage 7 is ready for explicit authorization.

## Final engineering acceptance

The complete HP reference matrix covers 96 cells in 288 fresh processes. The closure build reran the four 100,000-word cells exercising the repetition rules. Each typing percentile pools 300 foreground edit events from three processes. Memory columns give the largest sampled process-tree RSS across the closure runs, including the parser child. The deterministic peak must be at most 512 MiB, preferably below 450 MiB. Optional future AI inference has a separate budget.

| 100K corpus | Rules | Idle MiB | Peak MiB | Typing p95 ms | Typing p99 ms |
|---|---|---:|---:|---:|---:|
| Repeated | Style only | 86.0 | 269.8 | 4.13 | 5.63 |
| Repeated | Full rules | 86.1 | 284.2 | 4.24 | 5.92 |
| Varied | Style only | 85.9 | 402.4 | 4.29 | 14.50 |
| Varied | Full rules | 85.8 | 408.1 | 4.90 | 18.48 |

The first repeated-passage runs recorded p99 of 24.30 ms for Style and 26.21 ms for full rules. Their foreground timers included benchmark-only process discovery. A diagnostic measured 9.76 ms spent in the sampler during an 11.37 ms event. The repeated rows above use fresh runs that sampled RSS between timed edits. The varied rows retain the original, sampler-inclusive timings. All other editor event processing stays inside the timing interval. The limits remain below 10 ms at p95, 20 ms at p99 and 100 MiB pre-parser idle. [Original runs and diagnostic](../artifacts/stage6-closure/) · [Repeated-passage verification](../artifacts/stage6-closure/typing/)

The varied full-rules peak fell from 422.9 to 408.1 MiB after sharing repetition-window settings across groups. Style-only fell from 415.6 to 402.4 MiB. The engine retains its incremental grouping algorithm. Disabling Style clears retired repetition state, and turning off both document observations and statistics releases the indexing session. [Build hashes](../artifacts/stage6-closure/build.json) · [100K incremental edit replay](../artifacts/stage6-closure/engine-edits.json)

One editor loaded twelve different 256-paragraph documents, rotating three profiles with eight insertions per document. Settled process-tree RSS ranged from 313.19 to 313.46 MiB over the last six cycles. Weak references confirmed collection of all 256 retired paragraph-statistics objects at each replacement, including the final replacement with document analysis disabled. [Stability results](../artifacts/stage6-closure/stability.json)

The final build passed 461 tests offscreen. Native Wayland passed 457 with four compositor-dependent popup skips, all covered offscreen. Physical KDE interaction and independent editorial review remain external validation items. [Offscreen results](../artifacts/stage6-closure/tests-offscreen.txt) · [Wayland results](../artifacts/stage6-closure/tests-wayland.txt) · [Physical checklist](stage-6c-platform.md#physical-kde-checklist)

## HP reference evidence

The HP reference matrix covers all 24 corpus/configuration cells at 100,000 words. Every cell met the revised preferred peak, idle-memory and typing targets.

Both reference-build suites passed 460 tests with zero skips on the HP EliteBook 830 G5, Core i5-8350U, Fedora 44. The source snapshot has no Git commit identifier. The test manifest records application, test and corpus hashes. The benchmark identity records the application and the exact measurement scripts, including changes to statistics timing, stress probes and PySide6 version detection after the test manifest was captured. [Offscreen log](../artifacts/stage6c/final-tests-offscreen.txt) · [Wayland log](../artifacts/stage6c/final-tests-wayland.txt) · [Test manifest](../artifacts/stage6c/final-source.json) · [Benchmark identity](../artifacts/stage6c/matrix/fedora/identity.json)

## Baseline and edit path

Stage 6B began with 412 passes and ended with 433 on each Qt platform. All 39 files in its final source manifest matched before 6C development. A fresh baseline offscreen run passed 433 in 76.72 seconds. The historical 100K repeated-passage all-category medians were 12.32 s through paragraph workers, 6.60 ms automated typing p95, and 263.93 MiB peak tree RSS. Document analysis could still be running at paragraph completion. [6B report](stage-6b-report.md) · [6C baseline](../artifacts/stage6c/baseline-tests.txt)

An edit updates the editor's local word counts and invalidates the two checking controllers. Each controller cancels the previous generation, merges dirty block identities and dispatches cursor/visible blocks first. Delimiter changes propagate until the successor's incoming state stabilizes. Spelling uses its own worker. Objective and Style rules share a parser. The GUI accepts current-generation partial and final results, converts local code-point spans to UTF-16 ranges and repaints affected blocks.

The debounced document service takes a snapshot after paragraph checking. Before 6C, expanding cached occurrences into absolute coordinates and grouping them consumed 152 ms of a 203 ms instrumented 100K prefix edit. The new index retains local occurrences and cluster members by stable block ID. A splice invalidates changed memberships and groups spanning a relevant distance change. Publication walks ordered findings and Qt blocks together. With the statistics dock visible, the service also counts current findings and signals the panel when ready. [Before profile](../artifacts/stage6c/baseline-edit-profile.txt) · [Engine implementation](../blue_book_engine/repetition.py) · [Qt publication](../blue_book/gui/document_analysis.py)

| 100K background index edit | 6B median | 6C median | 6C min–max |
|---|---:|---:|---:|
| Repeated paragraphs | 91.25 ms | 20.89 ms | 20.29–30.62 ms |
| Varied paragraphs | 81.25 ms | 27.23 ms | 25.94–30.31 ms |

Each series used five alternating inserts/removals of a prefix paragraph. The repeated layout visited 7,143–7,144 blocks, the varied layout 5,556–5,557. The first insertion retokenized one block. Subsequent edits reused its cached analysis. Insertions regrouped one key, removals zero, and all ten edits made zero parser calls. These results measure a favorable shift before the unchanged groups. Retokenization can propagate through later blocks after a quotation edit. The GUI raw records separately report foreground edit events, checked blocks, parser misses and document repaints. [Raw engine samples](../artifacts/stage6c/matrix/fedora/probe-engine-0.json)

On a separate 100,005-word fixture, one ordinary word edit at the head, middle or end took 38.48, 39.57 or 39.18 ms in the engine. Each edit required one new tokenization, five regrouped keys and zero parser misses. Changing a repeated term took 40.08 ms and regrouped six keys. Opening a quotation in the middle took 108.11 ms as the inherited state changed downstream. These were single observations. Each result matched fresh findings and statistics. [Edit-location probe](../artifacts/stage6c/edit-locations.json)

## Delivery and correctness

Three fresh processes edited the first visible paragraph while optional analysis was inside another paragraph. A synchronization point in the real Style checker made the timing reproducible. Median edit-to-visible feedback was **297.80 ms for Spelling, 407.85 ms for definite Grammar and 443.29 ms for Style**, including debounce. Obsolete Style work yielded in all three runs. Each run finished six profile-switch cycles with the manuscript intact and closed with work active. GUI-process RSS at the last cycle was within 0.7 MiB of its starting value in each run. These six-cycle samples have limited power to detect long-term retention. [First run](../artifacts/stage6c/matrix/fedora/probe-busy-0.json) · [Second](../artifacts/stage6c/matrix/fedora/probe-busy-1.json) · [Third](../artifacts/stage6c/matrix/fedora/probe-busy-2.json)

A separate paste of 1,000 paragraphs containing 3,000 quotations with 5,000 custom rules took 20.55 ms to insert and 1.325 s through paragraph checking. The dirty set peaked at 1,000 blocks. The resulting text matched exactly and all 1,000 expected custom findings appeared. [Paste probe](../artifacts/stage6c/matrix/fedora/probe-paste-0.json)

Development tests compare incremental findings, corrections, related locations and statistics with a fresh session through inserts, deletes, split, join, undo and redo. Other cases exercise dense and disjoint repetition, stale navigation, paired dialogue continuations, correction ownership, paged import cancellation and settings recovery across restart. The [checklist](stage-6b-checklist.md#stage-6c-dispositions) records a disposition and limitation for each workstream. [Stage 6C tests](../tests/test_stage6c.py)

## Frozen evaluations

All six evaluators ran in an isolated output directory. Stored SHA-256 sidecars were checked. For the older comma and punctuation inputs, every case field was also compared with the corresponding saved 6B evaluation record. The hash inventory distinguishes byte hashes from canonical case-content hashes. [Dataset verification](../artifacts/stage6c/dataset-hashes.json) 

Every sentence-level prediction matched the 6B record. The comma JSON's per-rule summary gained empty rule rows, which accounts for its file comparison differing. [File comparisons](../artifacts/stage6c/evaluation-changes.json) · [Comma records](../artifacts/stage6c/comma-evaluation-v1-latest.json)

| Frozen set | Positive examples or labels | Detected / false positives / missed |
|---|---|---|
| Commas | 27 positive sentences, 28 labels | 26 / 1 / 2 |
| Punctuation, all classes | 30 positive sentences, 31 labels | 28 / 4 / 3 |
| Grammar, all classes | 469 positive sentences, 484 labels | 448 / 10 / 36 |
| Fiction v1 Dialogue / Style / Custom | 96 / 40 / 8 positive template cases | All detected. Each set had zero false positives. |
| Fiction v2 Dialogue | 4 positive mutations among 18 original convention cases | 4 / 0 / 0 |
| Fiction v2 Style | 3 positive examples among 4 pattern cases | 3 / 0 / 0 |

The v2 published Dialogue subset had 60 presumed-negative passages and zero positive labels. The natural-fiction audit likewise supplies negative examples only. Spelling has engine and GUI regression tests. Independent editorial usefulness and preservation of meaning remain unscored. [Punctuation](../artifacts/stage6c/punctuation-evaluation-v1.json) · [Grammar](../artifacts/stage6c/grammar-evaluation-v1.json) · [Fiction v1](../artifacts/stage6c/fiction-evaluation-v1.json) · [Natural-fiction audit](../artifacts/stage6c/fiction-natural-evaluation-v1.json) · [Fiction v2 review data](../artifacts/stage6c/stage6b-review-package.json)

## GUI measurements and external verification

The serial matrix uses four sizes, twelve configurations, two corpora and three fresh processes per cell. Repeated paragraphs use the 6B passage. Varied paragraphs cycle four 25-word templates with unique numbers. All-checks mode enables catalog overrides and optional objective rules, a heavier configuration than the historical all-category row. The statistics dock is visible, including in the checks-off workload. The paragraph-worker and end-to-end completion columns can therefore be interpreted separately. The raw measure of end-to-end completion includes delivery to the dock. Foreground typing measures Qt key dispatch and event processing on the automated platform. The pooled p95/p99 use individual keystrokes, 300 per completed cell. [Per-cell table](../artifacts/stage6c/matrix/fedora/summary.md) · [100K target checks and missing repetitions](../artifacts/stage6c/matrix/fedora/acceptance.md) · [Metric ranges](../artifacts/stage6c/matrix/fedora/metric-ranges.json) · [Raw samples](../artifacts/stage6c/matrix/fedora/)

The separate replay of the original 6B configuration used the repeated 100K passage with the statistics dock hidden. Across three fresh processes, the 6C medians were **11.25 s** to paragraph-worker completion, **5.42 ms** for the per-run typing p95, and **263.57 MiB** sampled peak tree RSS during paragraph analysis. The corresponding 6B medians were 12.32 s, 6.60 ms and 263.93 MiB. One 6C repetition ran December 8 and two ran December 11 on the same HP and verified build. Host load was uncontrolled. [Legacy-comparison samples](../artifacts/stage6c/legacy-comparison.json)

**Coverage was 96 of 96 cells, with no missing repetitions.** The 288 fresh processes supplied 28,800 individual typing events. At 100K words, the highest pooled p95 was 6.53 ms (General Fiction, repeated) and the highest p99 was 13.81 ms (Strict Copy Editing, repeated). All 100K runs stayed below 86 MiB sampled idle tree RSS before parser initialization.

| 100K full rule configuration | Paragraph workers, median | End to end, median | Typing p95 / p99 | Peak tree RSS, maximum |
|---|---:|---:|---:|---:|
| Repeated | 10.87 s | 11.68 s | 5.65 / 8.46 ms | 283.7 MiB |
| Varied | 51.46 s | 54.66 s | 5.26 / 6.62 ms | 422.9 MiB |

On the reference build with varied paragraphs, Style-only peaked at 415.3–415.6 MiB and full rules at 422.8–422.9 MiB. With objective categories alone the maximum was 333.3 MiB. In an instrumented full-rules replay, the first grouping pass for 4,001 blocks built 9,124 groups with 134,000 block-to-group memberships. GUI-process RSS rose from 174.0 to 261.6 MiB during that pass. The measurement locates the growth within repetition grouping. All acceptance measurements include the parser child when loaded. [Instrumented replay](../artifacts/stage6c/repetition-memory.jsonl)

## External verification

- **Physical interaction.** All six [keyboard, theme, popup and editing checks](stage-6c-platform.md#physical-kde-checklist) await a KDE operator. The native automated suite ran on the HP.
- **Editorial review.** Independent judgments of usefulness and meaning preservation remain open. The [human-review utility](../tools/review_fiction.py) and [review package](../artifacts/stage6c/stage6b-review-package.json) are available.

The two external reviews can proceed independently of engineering closure.
