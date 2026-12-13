# Stage 4 implementation and verification report

Stage 4 adds 27 independently configurable punctuation pattern providers to the
existing desktop and Qt-independent engine. Sixteen are enabled by default.
Coverage of each editorial principle is restricted, not exhaustive. Seven further
catalog entries are deferred. No Stage 5 work was performed. No dependencies were
added, system Python packages changed, or other writing application modified.

## Functionality, defaults and source verification

The twelve sidebar subgroups cover Periods, Question marks, Exclamation points,
Semicolons, Colons, Apostrophes, Quotation marks, Parentheses and brackets, Hyphens,
Dashes, Ellipses and Other punctuation. Each pattern has a persistent switch,
original explanation and verified source. Category disablement preserves choices;
all/default buttons, independent narration/dialogue switches and optional-suggestion
visibility are available. Dash spacing and ellipsis representation default to
accepting alternatives. Names ending in S retain both accepted conventions.

Punctuation uses theme-sensitive dash-dot underlines, separate from spelling waves
and thick comma strokes. Missing marks use the existing separate display/insertion
ranges. Popups supply classification, specific evidence, correction preview,
clickable source, Ignore Once and Disable This Rule. Explicit corrections reuse
snapshot validation, expected original text, structured edits and undo transactions.

All thirteen sections linked by the live [Blue Book punctuation index](https://www.grammarbook.com/punctuation_rules.asp)
were retrieved and reviewed on 2026-12-06 before rule implementation:

| Source | Verified applicable sections |
|---|---|
| [Periods](https://www.grammarbook.com/punctuation/periods.asp) | Rules 1–3 |
| [Question Marks](https://www.grammarbook.com/punctuation/qMarks.asp) | Rules 1, 2a, 3a–b, 5 |
| [Exclamation Points](https://www.grammarbook.com/punctuation/exclaim.asp) | Rules 1–4; formal-writing/overuse advice is not imposed on fiction |
| [Semicolons](https://www.grammarbook.com/punctuation/semicolons.asp) | Rules 1a–b, 2, 3 |
| [Colons](https://www.grammarbook.com/punctuation/colons.asp) | Rules 1a–b, 2–8; capitalization differences acknowledged |
| [Apostrophes](https://www.grammarbook.com/punctuation/apostro.asp) | Rules 1a–c, 2–6, 8–9 |
| [Quotation Marks](https://www.grammarbook.com/punctuation/quotes.asp) | Rules 1, 3, 4, 5a–b, 7, 9 |
| [Parentheses and Brackets](https://www.grammarbook.com/punctuation/parens.asp) | Parentheses Rules 1–4; Brackets Rules 1–3 |
| [Hyphens](https://www.grammarbook.com/punctuation/hyphens.asp) | Between Words Rules 1a, 3, 4, 6, 8, 11–12; prefix/suffix guidance reviewed |
| [Dashes](https://www.grammarbook.com/punctuation/dashes.asp) | Rules 1–3 and en dash discussion |
| [Ellipses](https://www.grammarbook.com/punctuation/ellipses.asp) | Definition, four-dot method and Rules 1–2 |
| [Slashes](https://www.grammarbook.com/punctuation/slashes.asp) | Unnumbered usage discussion; semantic replacement deferred |
| [Spacing With Punctuation](https://www.grammarbook.com/punctuation/spacing.asp) | Rules 1–2; treated as typography preferences |

The catalog records exact sections, verification date, classification, default,
severity, conditions, exceptions and limitations. The [dedicated reference](punctuation-rules.md)
provides each ID, original examples, detection strategy, source and measured result.
A semicolon before because and unmatched-delimiter pairing are explicitly structural
inferences from source principles, rather than falsely attributed verbatim prohibitions.

## Architecture and limits

See [architecture and coordination](stage-4-architecture.md) and [public API](engine-api.md).
The parser remains the existing lazy CPU spaCy model. Commas and punctuation share
one parser and its bounded cache. Lexical punctuation does not start the parser.
Double-quote and bracket transitions reuse existing paragraph snapshots and block
userdata, with downstream fixed-point propagation. Cancellation, generations,
Unicode offsets, explicit corrections and shutdown reuse Stage 3 infrastructure.

A finalized-prose caller flag enables optional missing periods and unmatched opening
quotes. The desktop supplies conservative completion evidence when the cursor moves
away and a following paragraph exists. Final paragraphs, intentional fragments and
unfinished quotations stay quiet. General single-quote nesting, unmatched curly
closing quotes, semantic question/exclamation scope, possession beyond narrow
contractions/pronouns, general list punctuation, dependent clauses beyond the
supported because construction, lexical compounds/prefixes, colon capitalization,
slash/ampersand replacement and dash pairing remain deferred. Broad question
classification and typography changes are optional. Markdown/nonprose exclusion is
coarse; it can suppress valid prose in a paragraph containing a link. Unknown math
or technical notation can still escape the filters. Boundary stacks are limited to
64 bracket levels. GUI findings and corrections remain anchored within a paragraph;
full multi-block decorations/corrections are not implemented. Very long paragraphs
can still incur Qt layout/transition cost.

## Accuracy methodology

The separate versioned corpus contains 83 original fiction snippets, 425 whitespace
words, 31 annotated target labels and 293 words annotated correct. Examples were
frozen before the first punctuation evaluation, stored separately from development
fixtures, and were not removed after results. No external fiction was copied.
Annotations are author-created rule-level labels, not independently adjudicated by
human editors. This is a small synthetic holdout, not production accuracy evidence.

Initial all-rule evaluation: TP 28, FP 5, FN 3, precision 84.85%, recall 90.32%.
It exposed a duplicate abbreviation/ellipsis finding. The initial artifact is retained;
final evaluation after fixing that overlap is a viewed-holdout regression result,
not a fresh blind test. Definite precision was 100% in both runs. All convention
rules are explicitly enabled with closed dashes and Unicode ellipses in evaluation;
accepted alternatives therefore appear as optional false alarms, transparently
counted rather than excluded. Those suggestions remain disabled by default.

Final: TP 28, FP 4, FN 3; precision 87.50%, recall 90.32%; 13.65 false positives
per 1,000 correct words. Definite findings: TP 18, FP 0, FN 2, precision 100%,
recall 90%, zero false positives per 1,000 correct words. Optional: TP 10, FP 4,
FN 1, precision 71.43%, recall 90.91%. The 95% definite target is met on this small
sample only; it does not establish general 95% precision. The possession misses
and unterminated direct question are retained. New finalized-period checking has
no positive holdout annotation; its precision is unmeasured. See raw
[punctuation results](../artifacts/punctuation-evaluation-v1.json) for each rule,
subgroup, narration/dialogue slice and individual sample. Classification recall
uses only the annotations of that classification.

The unchanged Stage 3 comma corpus rerun is TP 26, FP 1, FN 2, precision 96.30%,
recall 92.86%, 3.72 false positives per 1,000 correct words. This matches Stage 3’s
latest result, including its known optional splice false alarm. No corpus rows were
removed. Source precision, offsets and exact correction text are additionally
checked in development tests.

## Manual verification

1. Launch `./launch.sh`. Enter `Its raining.` and `“Stop!,” she shouts.`. Inspect
   each dash-dot mark, explanation, classification, source and preview. Accept a
   correction, undo and redo; confirm text remains unchanged until approval.
2. Enter `The motor stops; because the battery is empty.`. Inspect the semicolon
   correction. Confirm a list such as `Reno, Nevada; Salem, Oregon; and home`
   receives no semicolon warning. Retest existing spelling and comma marks.
3. Expand Punctuation and its subgroups. Disable individual rules and the category,
   restart, and verify preferences. Try Ignore Once and Disable This Rule. Enable
   optional suggestions and select a dash/ellipsis convention; verify both accepted
   conventions remain quiet under defaults.
4. Try multi-paragraph dialogue, nested quotes, apostrophes, `“I thought—”`,
   `“Perhaps…”`, Markdown headings, URLs and invented names. Leave a quotation
   unfinished at the cursor. Move to a following paragraph to exercise finalized
   optional checks; missing final-manuscript punctuation intentionally remains quiet.
5. Paste a large manuscript; edit near its beginning, rapidly type, scroll, undo,
   and close during analysis. Inspect physical popup focus, keyboard activation,
   Escape, outside clicks, screen edges and light/dark contrast on KDE Wayland.

Automated native events do not establish physical input behavior, assistive
technology compatibility or key-to-photon latency. Stage 5 remains unstarted.

## Rule counts and defaults

All IDs below have the permanent `punctuation.` prefix. Each source principle has partial pattern coverage.

| Subgroup | Count | Enabled by default | Disabled by default |
|---|---:|---|---|
| Periods | 2 | `period_abbreviation` | `missing_period` |
| Question marks | 3 | `question_period` | `direct_question`, `indirect_question` |
| Exclamation points | 2 | `exclamation_period`, `exclamation_comma` | — |
| Semicolons | 2 | `semicolon_dependent` | `semicolon_transition` |
| Colons | 1 | — | `colon_object` |
| Apostrophes | 3 | `its_contraction`, `its_possessive`, `pronoun_possessive` | — |
| Quotation marks | 4 | `quote_period`, `quote_comma`, `question_comma` | `quote_unmatched` |
| Parentheses and brackets | 2 | `delimiter`, `parenthesis_period` | — |
| Hyphens | 3 | `hyphen_adverb`, `hyphen_age`, `hyphen_number` | — |
| Dashes | 2 | — | `dash_spacing`, `range_dash` |
| Ellipses | 2 | — | `ellipsis_count`, `ellipsis_form` |
| Other punctuation | 1 | — | `spacing` |

Deferred inventory IDs: `punctuation.possession`, `punctuation.quote_nesting`, `punctuation.lexical_hyphens`, `punctuation.slashes`, `punctuation.colon_capitalization`, `punctuation.quote_scope`, `punctuation.dash_pairing`. Broader unsupported cases within partial principles are also listed above and in the rule reference.

## Accuracy slices

| Slice (all enabled rules) | TP | FP | FN | Precision | Recall |
|---|---:|---:|---:|---:|---:|
| narration | 18 | 3 | 3 | 85.71% | 85.71% |
| dialogue | 10 | 1 | 0 | 90.91% | 100.00% |
| Apostrophes | 4 | 0 | 2 | 100.00% | 66.67% |
| Colons | 1 | 0 | 0 | 100.00% | 100.00% |
| Dashes | 2 | 3 | 0 | 40.00% | 100.00% |
| Ellipses | 2 | 1 | 0 | 66.67% | 100.00% |
| Exclamation points | 3 | 0 | 0 | 100.00% | 100.00% |
| Hyphens | 3 | 0 | 0 | 100.00% | 100.00% |
| Other punctuation | 1 | 0 | 0 | 100.00% | 100.00% |
| Parentheses and brackets | 2 | 0 | 0 | 100.00% | 100.00% |
| Periods | 1 | 0 | 0 | 100.00% | 100.00% |
| Question marks | 3 | 0 | 1 | 100.00% | 75.00% |
| Quotation marks | 4 | 0 | 0 | 100.00% | 100.00% |
| Semicolons | 2 | 0 | 0 | 100.00% | 100.00% |

## Final automated verification

Baseline before implementation: **170 passed in 39.70s** offscreen. Final offscreen: **271 passed in 62.28s (0:01:02)**. Final native KDE Wayland: **271 passed in 66.05s (0:01:06)**. All original tests remain; the grammar-disable assertion now disables both grammatical categories because Punctuation is functional. New coverage includes each provider, explicit corrections, exact apostrophe text, Unicode, negatives and fiction exceptions, sources, parser laziness/cache bounds, state transitions, category/rule persistence, bulk controls, missing markers, conventions, source popups, Ignore Once, Disable This Rule, undo/redo, stale rejection and spelling coordination. Existing tests retain multiedit, cancellation, shutdown and file behavior coverage. compileall and uv dependency compatibility checks passed. Native popup skips, when present, reflect KWin rejection without a physical input serial; they are not counted as physical verification.

## Final performance measurements

Host: Linux-7.3.6-200.fc44.x86_64-x86_64-with-glibc2.43; Python 3.11.18; Qt 6.12.1; Intel Core i5-8350U, 8 logical CPUs, 15.45 GiB RAM, Fedora 44/KDE Wayland. Native runs use Wayland; the 24-row matrix and stress harness use offscreen Qt. All figures are observed synthetic event/paint timings, not physical key-to-photon or compositor frame measurements.

Each matrix row is one fresh process. Tests and benchmark tools run sequentially. Manuscripts repeat the exact original Stage 3 25-word paragraph to preserve comparability and deliberately favor parser caching; this is not a diverse manuscript corpus. Punctuation-only has no supported defects in that template, so first-finding and popup values are absent. A separate dialogue stress case supplies actual punctuation findings. Disabled rows measure installation; every row records zero jobs after all implemented categories are disabled. RSS sums process-tree RSS and may double count shared pages. Idle CPU includes harness event pumping. Incremental time below starts after dispatch; debounce-inclusive values are in JSON.

The first matrix is retained as `performance-stage4-before-cache.json`. Investigation found repeated whole-document first-finding probes on error-free punctuation text and whole-queue pruning on every dispatch. The final harness probes visible blocks only; the dispatcher validates bounded queue segments; punctuation caches exact text/context results. This is an instrumentation correction plus an implementation optimization, not a directly comparable before/after estimate of detection speed.

| Words | Mode | Full ms | First ms | Peak tree MiB | Incremental ms | Typing p95 / p99 ms | Scroll p95 ms | Popup ms |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1000 | off | 5.29 | — | 82.83 | — | 5.44 / 7.24 | 2.70 | — |
| 1000 | spelling | 64.67 | 51.45 | 86.23 | 1.77 | 6.05 / 9.26 | 2.75 | 43.10 |
| 1000 | commas | 1454.68 | 1431.39 | 238.81 | 20.59 | 4.88 / 7.28 | 3.02 | 10.70 |
| 1000 | punctuation | 26.37 | — | 82.78 | 4.09 | 6.75 / 11.76 | 1.97 | — |
| 1000 | combined | 1484.80 | 1458.36 | 240.21 | 19.50 | 3.81 / 5.44 | 2.53 | 6.96 |
| 1000 | all | 1435.23 | 56.01 | 243.77 | 28.15 | 5.70 / 6.74 | 3.17 | 45.30 |
| 10000 | off | 22.64 | — | 83.68 | — | 3.33 / 6.77 | 3.33 | — |
| 10000 | spelling | 257.71 | 62.90 | 87.63 | 2.21 | 4.86 / 7.88 | 4.00 | 43.79 |
| 10000 | commas | 2144.09 | 1631.68 | 240.26 | 18.52 | 4.71 / 6.53 | 5.27 | 7.70 |
| 10000 | punctuation | 126.86 | — | 83.73 | 1.60 | 6.07 / 8.40 | 4.16 | — |
| 10000 | combined | 2098.59 | 1600.59 | 240.59 | 27.49 | 5.10 / 11.44 | 4.61 | 7.99 |
| 10000 | all | 2057.78 | 73.26 | 243.98 | 16.66 | 5.39 / 11.05 | 4.53 | 36.02 |
| 50000 | off | 73.20 | — | 86.37 | — | 7.83 / 9.12 | 14.84 | — |
| 50000 | spelling | 1146.78 | 116.45 | 91.49 | 1.38 | 6.35 / 9.49 | 5.85 | 36.71 |
| 50000 | commas | 4960.04 | 1572.45 | 244.05 | 20.88 | 4.17 / 7.37 | 9.49 | 7.31 |
| 50000 | punctuation | 412.37 | — | 87.39 | 2.28 | 4.17 / 5.88 | 11.52 | — |
| 50000 | combined | 4705.22 | 1846.97 | 245.00 | 23.40 | 5.07 / 7.16 | 6.55 | 6.85 |
| 50000 | all | 6625.51 | 105.91 | 249.86 | 13.37 | 4.09 / 5.96 | 11.04 | 44.73 |
| 100000 | off | 142.41 | — | 90.08 | — | 3.62 / 7.73 | 7.16 | — |
| 100000 | spelling | 2520.95 | 192.64 | 96.22 | 1.36 | 3.87 / 6.88 | 6.76 | 39.91 |
| 100000 | commas | 7701.83 | 1692.77 | 250.92 | 11.86 | 8.17 / 13.52 | 9.73 | 8.26 |
| 100000 | punctuation | 1045.53 | — | 91.48 | 2.02 | 4.24 / 5.86 | 6.90 | — |
| 100000 | combined | 8128.74 | 1742.20 | 252.17 | 15.45 | 3.98 / 6.23 | 10.03 | 9.85 |
| 100000 | all | 8524.16 | 230.87 | 258.42 | 13.84 | 5.63 / 11.63 | 8.82 | 39.94 |

Combined means Commas plus Punctuation; all includes Spelling. Startup and idle values for every size/configuration are in the raw matrix. For the 100K rows:

| Mode | Inside startup ms | Idle tree MiB | Idle CPU % one core | Parser hits / misses | Punctuation hits / misses |
|---|---:|---:|---:|---|---|
| off | 94.37 | 82.84 | 1.49 | — / — | — / — |
| spelling | 86.65 | 82.51 | 0.99 | — / — | — / — |
| commas | 88.04 | 82.67 | 0.99 | 7998 / 3 | 0 / 0 |
| punctuation | 99.03 | 82.75 | 1.49 | 0 / 0 | 8030 / 3 |
| combined | 98.27 | 82.80 | 0.99 | 7999 / 3 | 7998 / 3 |
| all | 95.81 | 82.80 | 1.49 | 7999 / 3 | 7998 / 3 |

### Native comparison against the actual Stage 3 report/artifacts

| Measurement | Stage 3 | Stage 4 |
|---|---:|---:|
| External startup ms | 264.10–302.59 | 373.50–432.27 |
| Idle parent MiB | 87.77–90.55 | 88.51–91.57 |
| Idle CPU % one core | 0.20–0.40 | 0.20–0.40 |
| Typing p95 ms | 2.06–2.53 | 3.84–5.39 |
| Scroll p95 ms | 4.67–4.82 | 4.88–11.82 |

These are three fresh native processes per stage. The Stage 3 report predates its subsequent three-provider comma fix and thicker underline changes; no newer full historical matrix was available. Host load and native event timing vary, and neither run controls frequency scaling or unrelated desktop activity. Startup/UI creation and remaining timing increases are reported, not hidden or treated as target-hardware guarantees. The Stage 3 unique-paragraph 100K parser measurement was 22,128.20 ms; it is historical, and no new diverse uncached parsing-speed claim is made because the parser/model are unchanged.

### Delimiter and dialogue stress

| Actual words | Paragraphs | Double quotes | Median boundary scan ms | p95 ms |
|---:|---:|---:|---:|---:|
| 1000 | 40 | 80 | 0.72 | 0.83 |
| 10000 | 400 | 800 | 7.19 | 8.87 |
| 50000 | 2000 | 4000 | 33.50 | 34.97 |
| 100000 | 4000 | 8000 | 65.88 | 75.99 |

The full transition scan is a standalone microbenchmark, not per-keystroke GUI work. The GUI stress loads over 2,000 quotation marks with nested delimiters and continuing dialogue. Paste returns in 57.97 ms and settles in 375.53 ms; first punctuation finding appears in 62.32 ms. Rapid typing p95/p99 is 2.40/4.26 ms. A local early edit rechecks 2 block(s) and settles in 319.58 ms including debounce. A state change spanning 2,002 paragraphs rechecks 2002 blocks in 600.58 ms including debounce. Punctuation popup: 8.13 ms. Lexical parser started: False. RSS: 87.03 MiB. Remaining asynchronous propagation time is a latency limitation, not an editor freeze.

Reproduce with `QT_QPA_PLATFORM=offscreen .venv/bin/python tools/benchmark_punctuation.py`, then `tools/benchmark_punctuation_stress.py` under the same environment, then `QT_QPA_PLATFORM=wayland .venv/bin/python tools/benchmark_stage4_native.py`. Run tools separately. Raw matrix: `artifacts/performance-stage4.json`; native: `artifacts/performance-stage4-native.json`; stress: `artifacts/performance-stage4-stress.json`. Stage 5 remains unstarted.
