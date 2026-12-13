# Stage 6B implementation and validation report

The December 7 Stage 6B handoff records the work and limitations at that milestone. See the [Stage 6 engineering report](stage-6c-report.md) for the final decision.

## Baseline and scope

The original outstanding requirements are mapped to tasks in [the checklist](stage-6b-checklist.md). The December 7 Stage 6 report remains the historical baseline: 12 Dialogue patterns, 25 Style patterns, three profiles, incremental engine infrastructure, 412 offscreen passes, 408 native passes and four popup skips. Fresh pre-change baseline: 412 passed in 63.97 seconds, `artifacts/stage6b-baseline-tests.txt`. No separate original Stage 6 prompt file was found in this directory; the supplied specification and the report's unfinished list governed this work.

## Implemented changes

- Document-level occurrence windows now feed GUI findings through a separate debounced background service. Word/sentence windows, case matching, limited suffix inflections, minimum length/count, phrases, openings, configured expressions, capitalized-word exclusions, terminology and ignored words, separate narration/dialogue switches, related snippets and navigation are available. Related offsets may extend beyond the anchor block; corrections remain local. Cluster suppression prevents a dense run from producing a finding per occurrence.
- The optional live statistics dock shares the document index, updates asynchronously after checking settles, identifies estimates, and skips snapshots while hidden. Counts describe enabled findings, not literary quality. It can be closed completely.
- Sentence complexity measures words, total clauses, subordinate/complement clauses and subordinate nesting, with controls for all thresholds. Existing Style narration/dialogue controls apply. Measurements produce explanations and no automatic rewrites.
- Custom rules support repetition thresholds, word/sentence windows, case/suffix options, regions, exceptions, explanation and severity. Version 1 files remain compatible through optional fields with defaults.
- Ordinary rule editing uses structured forms. Advanced JSON remains available. Sample results include ranges, explanations and proposals; match-rule exceptions are listed. Import conflict prompts contain existing and incoming entries.
- Whole-word, phrase, inflection and substring dictionaries share a dependency-free literal automaton. Unicode normalization retains original offsets. Exception matching now applies to substrings too.
- Configuration validates additional booleans, enums, thresholds, lengths, surrogate Unicode, duplicate imported identifiers and profile containers. Per-field recovery preserves unrelated valid options and original on-disk data. Malformed document stores refuse destructive overwrites. QSettings retains its native atomic synchronization; DocumentSettings uses temporary replacement.
- Objective comma/punctuation/grammar/dialogue results are delivered before optional Style work for each batch paragraph. The same parser object/cache serves both phases. Spelling remains on its separate worker; document observations wait until local checking settles. Existing cancellation and shutdown paths remain in use, with a document-worker shutdown path added.
- Fragment review added explicit parser-based imperative protection and keeps nested quotation fragments in dialogue applicability. Disabled complexity/fragment branches skip their measurements. Custom literal rules now run when Style is the only enabled category, and rule overrides filter the literal index before matching.
- Common metadata is exposed through `standardized_metadata()` without rewriting identifiers or falsely claiming comprehensive coverage. Region metadata distinguishes explicitly interrupted speech and uncertain quotations; literal call/answer objects are excluded from confident attribution.
- A separate review utility highlights findings and records detection, context, correction and meaning judgments, uncertainty and missed errors. Human review exports are separate from synthetic metrics.

## Architecture and measurement definitions

The engine remains Qt independent. `DocumentIndex` caches tokens and region/sentence metadata per block. `FictionDocument` reuses block identities and resumes safely after cancellation. Per-block occurrence candidates are cached by configuration and block metadata identity. Occurrence-window cluster decisions are cached by relative-distance signatures, so insertion before a group preserves its decisions and shifts its offsets. Document offset assembly and grouping still traverse the document; this is not an asymptotically bounded whole-update implementation. No tokenization or grammatical manuscript parse is repeated for unchanged entries.

A total clause is a dependency root, a `ccomp`, `xcomp`, `advcl`, `relcl`, `csubj` or `csubjpass`, or a coordinated VERB/AUX. Subordinate count uses those six subordinate/complement dependencies. Nesting is the largest number of subordinate dependencies on a token-to-root path. This is a parser estimate, including nonfinite complements. Clause thresholds are suppressed when heads leave the sentence, paths cycle, or the sentence lacks exactly one root. Word thresholds remain available. Structurally valid parser output may still be linguistically wrong.

Sentence windows use deterministic punctuation boundaries in cached blocks, not semantic sentence adjudication. Dialogue percentages include uncertain quoted regions and are explicitly estimates. Inflection matching strips limited English suffixes (`ies`, `ing`, `ed`, `s`); explicit custom inflections remain preferable for fictional and irregular vocabulary. Proper-name exclusion means capitalized words, not entity recognition.

No dependencies were added. No generative AI, cloud analysis, GPU/NPU inference or other writing application was introduced or modified.

## Evaluation and human review

Existing frozen v1 inputs and checksums are preserved. New `fiction-review-v2.json` is frozen before its first evaluation: 60 published paragraphs from Jane Austen and Lewis Carroll (5,068 words), 18 varied original Dialogue passages (160 words), and four Style examples (27 words). Published paragraphs are presumed-correct Dialogue negatives, not adjudicated labels. Original fixtures include present tense, nested quotes, multi-paragraph speech, fragments, fictional terminology, dialect and explicit mutations. They are agent-authored, not modern licensed published present-tense fiction.

The first v2 evaluation reports Dialogue mutations TP4/FP0/FN0, selected Style TP3/FP0/FN0, and zero candidates in published negative passages. The corresponding observed positive precision is 100% on these tiny samples; the natural negative set cannot establish precision or recall. This is insufficient evidence for a broad 95% real-world precision claim. Contextual appropriateness and meaning preservation await independent annotation. See `artifacts/stage6b-review-package.json` for original passages, finding ranges, IDs, explanations, proposals, classifications and expected annotations.

Published source: [Project Gutenberg edition 11](https://www.gutenberg.org/ebooks/11), identified as public domain in the USA. Source bytes, license text and hashes are retained; Austen's earlier source is unchanged. No new tuning against frozen v1 or v2 evaluation results was performed.

Run `.venv/bin/python tools/review_fiction.py artifacts/stage6b-review-package.json artifacts/human-review.json`. Mark every item, record missed errors, and save. Keyboard/mouse use of this utility remains a manual verification item. It does not create human judgments automatically.

## Verification records

Final exact test counts, legacy evaluation metrics and performance results are recorded below after the serial final-build run. The source manifest `artifacts/stage6b-final-source-sha256.json` is verified unchanged through that run. Earlier checkpoint: 423 passed offscreen (70.61 s), 423 passed native Wayland (72.87 s), zero popup skips. No compositor restrictions were bypassed. Earlier native success is not proof of physical input or accessible theme contrast.

## Remaining work and readiness

This is substantial implementation progress, **not Stage 6 closure**. Remaining deterministic requirements include fully bounded affected-window occurrence maintenance, comprehensive malformed persisted-setting cases, richer independently sampled per-rule evaluation, broader cross-category contradiction coordination, additional conservative continuation/fragment coverage, and the complete final GUI performance/stress matrix. Existing exact correction and fragment ownership remain; broad semantic overlap suppression was deliberately not added.

GUI rebasing currently converts document offsets per finding; many disjoint clusters may make that expensive, and a complete overlapping-findings stress audit is still outstanding. Filter/adverb/passive totals count enabled observations rather than an exhaustive independent grammatical inventory.

The document service still assembles all offsets/groups after debounce; custom repetition candidates use first-token lookups separated by normalization mode. These limits must be addressed before claiming full large-workload acceptance. Import conflicts are shown as full values in a native prompt, but very large conflict sets need a paged inspector. Sample exception details currently cover literal match rules, not every repetition exemption.

External verification: independent human editorial adjudication; appropriately licensed modern published present-tense passages; physical KDE light/dark theme review, keyboard/input popup behavior, accessibility and perceived latency. These are not completed or fabricated.

Semantic Stage 7 candidates remain speaker/coreference identity, unmarked thought, narrative-time/flashback intent, character voice, contextual redundancy/hedging/filter meanings and safe meaning-preserving rewrites. No Stage 7 implementation is authorized.

## Manual verification

1. Launch `./launch.sh` in KDE Wayland. Test both themes, keyboard focus, accessible control names and popup positioning at each screen edge. Existing popup tests require a valid compositor input context; do not bypass serial restrictions.
2. Enable Style observations and repetition. Enter `Lantern lantern.` followed by `A lantern.` on another paragraph; disable capitalized-word exclusions. Open the finding and follow each related occurrence. Insert an emoji and a paragraph at the beginning; shorten/delete the anchor paragraph; verify fresh offsets and no stale navigation while reanalysis is pending.
3. Open Document statistics, edit, wait for updates, hide it, and repeat while hidden. Counts are enabled observations and sentence/quotation estimates, not quality scores.
4. Create a repetition rule for suddenly, maximum 2 within 500 words. Test three paragraphs, case and sentence windows, exceptions and each region switch. Export/reimport, change the incoming replacement/explanation and inspect both conflict values before skip/merge/replace.
5. Exercise structured fields and advanced JSON; sample literal exceptions; save/reload all profiles. Keep a backup and deliberately corrupt one unrelated option; verify valid preferences survive and the original value remains on disk.
6. Set low clause/nesting thresholds on long narration and dialogue. Confirm measured explanations and independent Style applicability. Preserve imperatives, headings, scene breaks, dramatic fragments and actively composed text.
7. Check interrupted speech, ellipses, quoted excerpts, nested and multi-paragraph speech, literal calls/answers, dialect and explicit thought markers. Test overlapping category menus with each category disabled in turn.
8. Approve an existing safe correction, Undo/Redo, edit before approving another correction and verify stale rejection. Close while workers are active. Perform long paste, rapid typing, profile switching and scrolling with a 100K manuscript in a Fedora KDE Wayland session.

## Final serial verification and measurements

Final offscreen: **433 passed in 69.60 s**. Native Wayland: **433 passed, 0 skipped in 70.42 s**. Logs: `stage6b-tests-offscreen.txt` and `stage6b-tests-wayland.txt` in artifacts. Historical popup skips guard compositor input-serial rejection; no compositor restrictions were bypassed. Programmatic success is not physical-input or accessibility verification.

Legacy reruns remain unchanged: Commas TP26/FP1/FN2 (96.30% precision, 92.86% recall); definite Punctuation TP18/FP0/FN2 (100%, 90%); definite Grammar TP398/FP0/FN31 (100%, 92.77%). Broader optional/probable metrics are retained in `*-evaluation-stage6b.json`. Spelling regression tests pass; no independent spelling holdout was added.

Engine probes ran serially after tests/evaluations with five repetitions per cell. Minimum, median, maximum and p95 are in `performance-stage6b-engine.json`. These are engine calls, not physical latency. Generated unique paragraphs vary station numbers and wording; they are not natural-fiction accuracy evidence.

| Words | Unique | Cold document median ms | Edit median ms | Statistics median ms |
|---:|:---:|---:|---:|---:|
|1000|False|22.58|0.80|0.03|
|1000|True|18.19|0.74|0.03|
|10000|False|212.58|6.17|0.29|
|10000|True|206.86|4.91|0.22|
|50000|False|1146.22|43.14|2.35|
|50000|True|1161.25|37.10|1.57|
|100000|False|2417.75|91.25|5.54|
|100000|True|2302.14|81.25|4.17|

Five alternating edits inserted a paragraph three times and removed it twice: exactly three block tokenizations. Unchanged tokens/candidates were retained; offset/group assembly remains linear.

| 10K entries | Matching | Cold median ms | Warm median ms |
|---|:---:|---:|---:|
|whole_word|False|23.07|1.62|
|whole_word|True|23.86|1.05|
|phrases|False|32.09|1.31|
|phrases|True|33.77|2.26|
|substrings|False|25.36|1.42|
|substrings|True|24.14|1.46|
|adversarial_substrings|False|47.04|10.89|
|adversarial_substrings|True|52.82|10.37|

100/1K/5K records, phrases and adversarial substring workloads are in the same artifact. Cold includes constructing the literal index; warm reuses it. Old Stage 6 stress used a much shorter string and an analyzer cache, so it is not an equivalent cold/warm workload.

## Final GUI benchmark subset

36 offscreen fresh-process probes ran serially: three repetitions at four sizes for disabled, Grammar-only and all categories. The paragraph fixture matches the original Stage 6 repeated text. Completion settles paragraph workers; the separate document service has engine probes above. This is not the complete requested matrix. Raw data includes startup, parser initialization, idle CPU/RSS, peak process-tree RSS, first findings, incremental checking, automated typing p95/p99, scrolling and popup timings where a finding exists. Missing first findings/popups are absent, never zero. Three-run aggregate p95 is just the maximum, not a reliable tail estimate.

| Words | Mode | Median local analysis incl. load ms | Median typing p95 ms | Median peak MiB |
|---:|---|---:|---:|---:|
|1000|off|10.35|6.15|85.36|
|1000|grammar|1205.37|5.79|242.49|
|1000|all|1308.10|4.27|245.62|
|10000|off|19.56|2.95|86.14|
|10000|grammar|1621.89|5.11|243.02|
|10000|all|2251.94|5.31|247.25|
|50000|off|63.53|5.61|88.75|
|50000|grammar|3490.89|4.35|247.35|
|50000|all|6542.99|3.09|254.35|
|100000|off|109.84|5.02|92.37|
|100000|grammar|5669.86|6.01|250.53|
|100000|all|12322.56|6.60|263.93|

100K all-enabled median: 12322.56 ms, versus historical Stage 6 single-run 11,290.30 ms. Both use the same repeated passage, but the detector/delivery changed and the historical measurement was uncontrolled and overlapped other work. This difference does not isolate a causal regression or establish a speedup. Stage 5 all-default 8,576.53 ms performed fewer checks and is not an equivalent all-Style comparison.

Five fresh-process short-positive probes measured median first Spelling 29.04 ms, first definite Grammar 1092.38 ms and first Style 1092.66 ms from load. Grammar preceded Style in all five runs. The short fixture does not stress expensive optional analysis.

Three native Wayland processes, checking disabled: internal QApplication/window startup min 95.27 / median 95.67 / max 98.88 ms. This is construction time, not compositor presentation or physical response.

Reference CPU: Intel Core i5-8350U.

Reproduce suites/evaluators/engine probes serially: `.venv/bin/python tools/validate_stage6b.py`. GUI subset: `QT_QPA_PLATFORM=offscreen .venv/bin/python tools/benchmark_stage6b_gui.py --modes off grammar all --corpora repeated --repeats 3`. Omit subset arguments for the complete proposed matrix; it has not been fully executed. First-positive probe: `QT_QPA_PLATFORM=offscreen .venv/bin/python tools/benchmark_stage6b_first.py`. Native startup: `QT_QPA_PLATFORM=wayland .venv/bin/python tools/benchmark_stage6b_gui.py --sizes 1000 --modes off --corpora repeated --repeats 3 --output artifacts/performance-stage6b-native.json`. Do not run unrelated tests concurrently with measurements. Regenerate this report with `.venv/bin/python tools/summarize_stage6b.py`.
