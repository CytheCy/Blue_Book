# Stage 3 implementation and verification report

**Follow-up:** The lighthouse manual test exposed missed unnecessary commas. The current catalog has 18 patterns, 14 enabled by default; [see the correction report](comma-checker-fix.md). Counts, defaults and measurements below describe the initial Stage 3 delivery.

Stage 3 delivers 15 independently configurable comma pattern providers alongside the existing spelling checker. All 15 have restricted coverage of their source principles; this is not complete Blue Book coverage. Ten further inventory entries are deferred. Stage 4 has not begun.

## Functionality and defaults

Comma findings have category, rule name, qualitative classification, original explanation, sentence-specific evidence, source action, Ignore Once and Disable This Rule. Corrections require explicit approval. They support insertion, deletion, punctuation replacement and multiple related edits as one undoable operation. The generic edit model can express punctuation moves. Before mutation the GUI validates generation, anchored original text, edit bounds and each expected original substring. Stale or overlapping edits are rejected.

Missing punctuation uses an adjacent-character dashed underline, retaining a separate exact insertion boundary. Layout-only decorations preserve text, files, modified state, selection and undo history. Commas use theme-sensitive blue dashes, spelling red waves; overlap adds an overline cue and an alternative-finding action. Popup explanations wrap. Rule settings persist independently; disabling the category preserves its individual choices.

Enabled by default: commas.compound, commas.intro_clause, commas.serial, commas.supplement, commas.response, commas.transition, commas.tag_before, commas.tag_after, commas.date, commas.suffix.

Disabled by default: commas.splice, commas.intro_phrase, commas.address, commas.subject, commas.tag_question.

Optional suggestions are hidden by default. Narration and dialogue checking default on. Serial convention accepts either; require/omit choices produce optional suggestions only when suggestions are shown. Low-confidence suppression defaults on; this release emits no low-confidence findings. There are no calibrated comma confidence probabilities.

## Verified reference and scope

Primary reference: [The Blue Book of Grammar and Punctuation — Commas](https://www.grammarbook.com/punctuation/commas.asp), retrieved and reviewed 2026-12-06. The catalog records exact verified sections and original descriptions. Source numbers were read from the live page. See the [complete inventory and rule reference](comma-rules.md) for each provider, detection strategy, exception, original examples and per-rule measurements.

Deferred entries: commas.series, commas.adjectives, commas.appositive, commas.geography, commas.degree, commas.contrast, commas.because, commas.too, commas.examples, commas.etc.

Semantic essentiality, adjective interchangeability, ambiguity in list grouping, geographic recognition and author intent cannot be recovered reliably from this small syntax model. Internal list separators, general appositives, internal transitions, prepositional/infinitive openings, contrasts, degrees, etc. and meaning-sensitive because clauses are deferred rather than advertised as working controls. Existing opening relative-clause commas can justify a closing-comma suggestion; which alone never does. General object/preposition/auxiliary comma removal is not implemented. Subject/predicate removal is explicitly documented as a structural inference, disabled by default, rather than misattributed to an exact source prohibition.

## Parser and dependencies

Selected: spaCy 3.8.18 with en_core_web_sm 3.8.0, pinned in requirements.txt and installed only in .venv with uv. The model wheel is approximately 12.2 MiB and installed model data approximately 15 MiB. spaCy and the released model are MIT licensed; preserve notices on redistribution. Model metadata lists OntoNotes 5 (licensed by Explosion), conversion guidelines and WordNet sources separately; the model license is not a grant to redistribute all training corpora.

The model is trained for web/news-style English, not fiction. Original trials included dialogue, fragments, contractions, invented words, unusual names and complex clauses. They exposed incorrect subject, noun/verb and relative-clause attachments; rules suppress unclear structures. Trial parses are retained in artifacts/parser-fiction-trials.json. No competing parser was benchmarked and no superiority claim is made. The small spaCy pipeline was chosen for its local sentence/token/POS/dependency interface without transformer or vector-model overhead.

Install with uv pip install --python .venv/bin/python -r requirements.txt. An ordinary venv pip installation of the same requirements is also supported where pip is installed. Installing pyproject alone requires a separate model installation from the pinned URL in requirements.txt. Runtime checking is offline. The optional source action opens a browser only when selected. No LLM, generative AI, cloud checker, GPU or NPU was added.

## Architecture

The Qt-independent engine now includes JSON metadata, immutable parse records, a parser protocol, comma detection, qualitative policy and structured corrections. Another Python program can use CommaAnalyzer without Qt or a desktop launch; see [engine integration](engine-api.md). Executable registry/control entries exclude deferred metadata.

Desktop spelling and grammar have separate worker pools. A lazy spawned CPU subprocess performs grammar parsing, preventing model loading/inference from blocking Qt through the GIL. A grammar thread waits for parse results. The in-process parser remains available to library users. No model process starts with an empty document, disabled Commas, or only lexical rules active. Disabling grammar stops requests but retains an already loaded idle parser until shutdown. Both pools and the parser process shut down cleanly.

Paragraph snapshots preserve complete sentence-boundary context within each paragraph. Edited/split/merged paragraphs are rechecked; no whole-document copy is made per keystroke. Visible/cursor blocks receive priority and initial work is batched. Parsed results are shared by all rules; optional splice analysis additionally parses candidate halves through the same cache. The exact-text LRU contains at most 256 paragraphs of at most 8,192 characters each, with a bounded transient spaCy vocabulary zone. Paragraphs over 24,000 characters bypass parsing. Cancellation is cooperative between calls; a model load or single parse must finish before shutdown. Generations and exact text reject stale results.

## Automated verification

All 71 original Stage 1/2 tests are retained. New tests cover all 15 providers with positive, negative, ambiguity/exception, fiction, dialogue, Unicode, correction and source checks; settings, missing marks, actual overlaps, popup/source/disable behavior, multiple edits, undo/redo, ignores, stale work, incremental updates, cancellation, parser failure, lazy parsing and process shutdown are also covered.

Final offscreen result: 125 passed in 39.37s.
Final native Wayland result: 125 passed in 36.50s.

compileall and uv pip check passed. Native popup skips remain conditional on KWin accepting a synthetic/programmatic grab without a current physical input serial. Earlier native runs accepted all popup tests; a later threaded run skipped three. Action/format behavior is fully covered offscreen, and successful native synthetic runs do not establish physical input or compositor frame behavior.

## Accuracy evaluation

The versioned holdout contains 75 original sentences, 450 whitespace words and 28 annotated target rule labels; 269 words belong to samples annotated correct. It is separate from development fixtures and was frozen before its first execution. Annotation is author-created rule-level labeling, not independent human adjudication or a large natural-fiction study. No externally licensed fiction was incorporated. Corrections and exact offsets are validated separately by tests. Difficult examples were retained.

Initial evaluation (all rules and optional suggestions on, serial convention require): TP 26, FP 2, FN 2; precision/recall 92.86%. It exposed a duplicate-comma defect already failing the development correction tests. Those tests drove the fix; the original report is retained as comma-evaluation-v1-initial.json. The final rerun is therefore a regression result on a previously viewed holdout, not a fresh blind evaluation.

Final all-rule results: TP 26, FP 1, FN 2; precision 96.30%, recall 92.86%, false positives per 1,000 correct words 3.72. Definite findings: TP 10, FP 0 (100% observed precision); probable: TP 10, FP 0; optional: TP 6, FP 1 (85.71% precision). The tiny definite sample meets the numeric 95% target on these examples but does not establish general 95% precision. Classification-specific recall in the raw report uses all 28 target labels as its denominator.

The remaining false alarm is an optional splice suggestion on a degree-however construction. Splice suggestions remain disabled by default and optional-only; no difficult sample was removed. Two misses remain: an introductory clause and a subject/predicate comma. Narration/dialogue and per-rule results follow; raw per-sentence outcomes are in artifacts/comma-evaluation-v1.json.

| Slice | TP | FP | FN | Precision | Recall |
|---|---:|---:|---:|---:|---:|
| narration | 14 | 1 | 2 | 93.33% | 87.50% |
| dialogue | 12 | 0 | 0 | 100.00% | 100.00% |
| commas.compound | 1 | 0 | 0 | 100.00% | 100.00% |
| commas.splice | 2 | 1 | 0 | 66.67% | 100.00% |
| commas.intro_clause | 1 | 0 | 1 | 100.00% | 50.00% |
| commas.intro_phrase | 1 | 0 | 0 | 100.00% | 100.00% |
| commas.serial | 2 | 0 | 0 | 100.00% | 100.00% |
| commas.supplement | 1 | 0 | 0 | 100.00% | 100.00% |
| commas.address | 1 | 0 | 0 | 100.00% | 100.00% |
| commas.response | 4 | 0 | 0 | 100.00% | 100.00% |
| commas.transition | 2 | 0 | 0 | 100.00% | 100.00% |
| commas.tag_before | 3 | 0 | 0 | 100.00% | 100.00% |
| commas.tag_after | 2 | 0 | 0 | 100.00% | 100.00% |
| commas.subject | 0 | 0 | 1 | — | 0.00% |
| commas.date | 4 | 0 | 0 | 100.00% | 100.00% |
| commas.suffix | 1 | 0 | 0 | 100.00% | 100.00% |
| commas.tag_question | 1 | 0 | 0 | 100.00% | 100.00% |

## Performance and Stage 2 comparison

Host: Intel Core i5-8350U, 8 logical CPUs, approximately 15.45 GiB RAM, Fedora 44/KDE Wayland, Python 3.11.18, Qt 6.12.1.

The first threaded implementation showed substantial cold-loading scroll stalls (native p95 42–208 ms, maxima 445–570 ms). Investigation identified GUI GIL contention during model initialization. The final desktop uses process isolation. Threaded and exploratory measurements remain in artifacts for comparison; final runs execute benchmark tools sequentially. Native measurements use three fresh processes; the matrix uses one fresh process per size/mode and real Qt event processing under offscreen Qt. Reported event/paint latencies are not physical key-to-photon or compositor frame measurements.

| Native measurement | Stage 2 | Stage 3 final |
|---|---|---|
| Startup ms | 242–309 | 264.10–302.59 |
| Idle parent RSS MiB | 85.3–85.6 | 87.77–90.55 |
| Idle CPU % of one core | 0.00 | 0.20–0.40 |
| Typing p95 ms | 0.50–0.61 | 2.06–2.53 |
| Scroll p95 ms | 1.04–1.14 | 4.67–4.82 |

The matrix RSS sums parent and all parser/tracker child RSS, so shared pages can be counted more than once. This avoids hiding parser memory in a child. Native idle RSS is measured before model loading. The matrix uses repeated 25-word paragraphs to retain Stage 2 comparability and therefore exercises a very favorable parse cache; uncached results are reported separately. Idle CPU includes harness event pumping. Process-tree membership is refreshed every 250 ms; RSS/CPU sampling uses the cached membership between refreshes. An earlier implementation enumerated the tree every millisecond; a microbenchmark measured approximately 8.19 ms per enumeration versus 0.023 ms for parent RSS, significantly inflating analysis timings. That instrumentation was corrected and all matrix rows rerun; oversampled results are retained separately. Benchmark imports were also moved into the GUI entry function so spawned parser workers do not import Qt just because the harness does. Parser initialization time excludes spawning/interpreter IPC; first findings include it.

| Words | Mode | Full incl. load ms | First finding ms | Peak tree RSS MiB | Incremental after dispatch ms | Typing p95 / p99 ms | Scroll p95 ms | Popup with corrections ms |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1000 | off | 6.08 | — | 82.12 | — | 3.31 / 7.48 | 1.27 | — |
| 1000 | spelling | 62.43 | 48.68 | 85.31 | 3.32 | 5.14 / 10.56 | 1.39 | 41.22 |
| 1000 | commas | 1206.08 | 1191.22 | 238.67 | 28.15 | 3.53 / 6.94 | 1.99 | 8.35 |
| 1000 | both | 1179.31 | 51.02 | 241.89 | 26.04 | 3.80 / 9.47 | 0.94 | 34.92 |
| 10000 | off | 21.07 | — | 82.75 | — | 3.94 / 8.97 | 2.63 | — |
| 10000 | spelling | 242.15 | 60.06 | 86.28 | 1.41 | 5.32 / 11.99 | 2.80 | 37.67 |
| 10000 | commas | 1584.65 | 1192.53 | 238.65 | 32.44 | 3.68 / 8.88 | 1.99 | 7.15 |
| 10000 | both | 1578.30 | 55.60 | 241.89 | 30.68 | 4.86 / 12.00 | 2.05 | 33.77 |
| 50000 | off | 67.33 | — | 85.30 | — | 4.73 / 11.73 | 4.82 | — |
| 50000 | spelling | 1133.70 | 108.52 | 90.31 | 2.03 | 3.71 / 8.50 | 3.71 | 32.48 |
| 50000 | commas | 3620.10 | 1197.75 | 242.63 | 29.44 | 4.37 / 10.45 | 4.40 | 7.04 |
| 50000 | both | 3673.50 | 112.06 | 247.27 | 36.15 | 5.16 / 12.17 | 5.13 | 33.61 |
| 100000 | off | 121.10 | — | 88.43 | — | 4.31 / 12.88 | 7.54 | — |
| 100000 | spelling | 2538.88 | 178.87 | 95.04 | 1.97 | 5.39 / 12.45 | 4.15 | 31.10 |
| 100000 | commas | 6270.17 | 1300.58 | 249.41 | 31.88 | 5.42 / 11.89 | 5.58 | 7.15 |
| 100000 | both | 7695.96 | 174.15 | 255.24 | 33.94 | 4.36 / 8.02 | 4.92 | 31.20 |

Both-mode first findings can be spelling; Commas-only first findings isolate grammar availability. Disabled rows measure installation, not analysis. Every disabled row reports zero jobs after disabling. Raw matrix JSON also records startup, idle CPU/RSS, loaded RSS, debounce-inclusive incremental timing, popup-shell timing, cache hits/misses and analysis CPU.

Standalone in-process cold parser: 1002.19 ms; RSS increase 111.55 MiB. Unique paragraphs (zero cache hits, numeric variants of an original 25-word template rather than a diverse manuscript corpus) produced these measurements:

| Actual words | Analysis ms | RSS MiB |
|---:|---:|---:|
| 1000 | 269.56 | 132.74 |
| 10000 | 2200.02 | 134.14 |
| 50000 | 10968.20 | 134.55 |
| 100000 | 22128.20 | 134.93 |

Stage 2 spelling reference: 100K full check 2.57 s, first findings 201 ms, incremental after debounce 1.84 ms, popup 37–40 ms. Use the final spelling-only row above for comparison. Grammar costs substantially more on unique prose than cache-friendly repeated paragraphs. Process isolation addresses GUI contention rather than making parsing itself faster. IPC adds work; no hard responsiveness guarantee is claimed, particularly for extremely long wrapped paragraphs. Reproduce with tools/benchmark_stage3.py, tools/benchmark_commas.py (QT_QPA_PLATFORM=offscreen) and tools/benchmark_parser.py. Run tools separately.

## Limitations and manual verification

No physical Wayland interaction, assistive-technology session, full light/dark theme contrast review, or screen-edge popup behavior was performed. The native tests exercise Qt/Wayland through synthetic events. No cross-paragraph quote state, general nested-quotation parser, interrupted-attribution reconstruction or broad Dialogue checking is implemented. Straight and curly double quotations work in supported single-paragraph patterns. Ambiguous names, invented words and missing punctuation often confuse the small parser; lower recall is intentional. The corpus is small and synthetic; precision needs a larger independently adjudicated manuscript corpus before production accuracy claims.

1. Run ./launch.sh. Enter “We found the gate” she said. Pause, click its blue dashed mark and inspect the explanation, classification and verified source. Select the comma insertion; use undo/redo.
2. Enter On April 9 2181 the bells rang. Accept the date correction and verify both commas are one undo step. Type before accepting an older popup and verify it closes or rejects the stale edit.
3. Enter The robot, stops beside the hatch. Enable the subject/predicate rule to review comma deletion. Enter Yes I agree. and try Ignore Once and Disable This Rule.
4. Expand Commas. Disable/re-enable the category and each rule; restart and verify preferences persist. Select a serial convention and enable optional suggestions to review She gathers copper, silver and gold.
5. Test narration/dialogue switches, curly/straight quotes, question/exclamation tags, fragments, invented names, em dashes and ellipses. Confirm action beats are preserved. Add invented spelling words to the personal dictionary and test existing spelling corrections.
6. Open large manuscripts, type/paste/delete/undo rapidly, scroll while cold parsing starts and close during analysis. Confirm findings eventually match current text and the application/parser exits. Physically test popup focus, keyboard actions, Escape and outside clicks on KDE Wayland.

Stage 3 is the stopping point. Stage 4 requires explicit approval.
