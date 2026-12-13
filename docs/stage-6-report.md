# Stage 6 implementation and validation report

The December 7 implementation report records the initial Stage 6 handoff. See the [Stage 6 engineering report](stage-6c-report.md) for the final decision.

## Delivered functionality and defaults

There are **12 configurable Dialogue patterns** and **25 configurable Style patterns**. All have independent stable IDs, metadata, explanations, defaults, conditions, exceptions, classification, severity, source/rationale, confidence requirements, region applicability and limitations in the machine-readable catalog. All are marked partial coverage because general language behavior exceeds their restricted detection logic.

Six Dialogue patterns are enabled by default: dialogue.tag_punctuation, dialogue.tag_capitalization, dialogue.beat_punctuation, dialogue.beat_capitalization, dialogue.opening, dialogue.resumption. Six are disabled: dialogue.tags_after, dialogue.tags_before, dialogue.tags_interrupt, dialogue.repeated_tags, dialogue.beats_before, dialogue.speakers. All 25 Style rules are disabled in general defaults. [Dialogue reference](dialogue-rules.md) and [Style reference](style-rules.md) list every identifier, rationale/source, detection strategy, exception, default, original development example and available per-rule evaluation. Sidebar categories preserve individual switches when temporarily disabled.

Dialogue supports restricted speech-tag punctuation/case, independent physical action punctuation/case, attributed quotation capitalization and interrupted-sentence resumption, common speech-verb inflections, nested quotation metadata, inherited multi-paragraph quotation state, uncertain quotation classification, explicit thought markers, formatting and non-prose exclusions. Conventional ellipses, dashes, fragments and dialect remain accepted by defaults. Literal calls/answers such as calling a taxi or answering a phone are protected by additional negative tests. Optional following/preceding/interruption/repetition/action-before preferences produce explanations without inventing actions. Speaker observations are optional and do not assert semantic identity.

Style covers context/strict filter words; hedges; qualifiers; parsed passive relationships with state exclusions; six adverb observations; configured redundancies; duplicate words; local distinctive-word/phrase/opening repetition with related locations; indirect constructions; measured sentence words and subordinate clauses; restricted complete-narration preference; contractions and avoidance; local coordinated tense; direct emotional descriptions; configured clichés, wordy phrases and repeated exclamation marks. Findings never imply that these patterns inherently weaken prose. Meaning-sensitive transformations remain explanation-only.

Custom manager supports creation/edit/duplicate/delete, enable state, search, group labels, sample testing, JSON import/export with preview and explicit skip/merge/replace, pipe vocabulary, case/word boundaries, explicit inflection spellings, exceptions, replacement/capitalization policies, independent narration/dialogue and severity. It uses declarative JSON fields rather than specialized forms. No arbitrary Python, eval, exec, or user regex. Imports cap file size/count. Preferred replacements feed spelling's valid-word set without changing the personal dictionary file. Fictional inflections require explicit mappings; woman → Fem is opt-in in the author profile.

Profiles include General Fiction, Strict Copy Editing and Custom Author Profile. Apply, save as/duplicate, rename user copies, delete user copies, import/export and persistent snapshots are supported. Built-in defaults are protected and existing users are not automatically switched. Snapshots capture categories, switches, thresholds, regions, conventions, tense, dictionaries, visibility and custom rules. The author profile enables the requested bounded preferences and preserves dialogue voice. Document overrides are opt-in QSettings entries keyed by full resolved path, never manuscript metadata or automatic sidecars. Moves/renames inherit global settings unless explicitly configured again. The engine also offers an application-local DocumentSettings store.

## Architecture, GUI and correction safety

New Qt-independent modules: regions.py, fiction.py, editorial.py, statistics.py and fiction_document.py; new versioned fiction_catalog.json. Existing parser, tokenization, background workers, quote propagation and structured correction infrastructure are reused. CustomMatcher indexes by first token. FictionDocument preserves unchanged block identities, caches results and shifts correction/related offsets; DocumentIndex incrementally replaces word/phrase/opening counts. The GUI retains one custom matcher across batches and the separate spelling worker. No new dependencies, system Python changes, cloud services, generative models, GPU or NPU work.

Dialogue marks use dash-dot-dot underlines, style uses dots, and custom preferences use single underlines with theme-aware colors. Existing distinct errors retain their decorations; overlap menus expose distinct findings. Popups show classifications, explanations, safe proposals, related locations, verified sources or user preferences, Ignore Once, Disable This Rule and a custom-manager action. Corrections still require explicit approval and validate stale text/offsets/generation before one undo transaction. Exact duplicate comma corrections and fragment ownership are coordinated; broader semantic duplicate arbitration remains limited.

Statistics is an optional on-demand worker dialog with word/sentence/paragraph measures, sentence lengths, estimated quoted/narration percentages and enabled finding counts. It is not a literary-quality score. GUI statistics is not a fully incremental live panel. Engine count indexing is incremental; GUI repetition findings remain paragraph-local.

Public APIs, lifecycle, cancellation, offset conventions and limitations are documented in [engine integration](fiction-engine.md). [Custom rules/dictionaries](custom-editorial-rules.md), [profiles and document settings](editorial-profiles.md), [statistics](document-statistics.md) and [example files](../examples/editorial/) cover use and formats.

## References

Verified GrammarBook Quotation Marks 2a/2b, 3a/3b, 5b, 7 and 9; Effective Writing 2, 8 and 9a. Supplementary NAIWE editorial guidance supports action-beat punctuation/case. Accessible Chicago 18th-edition summaries support accepted ellipsis and interrupted-dialogue alternatives. A subscriber-only attempted Chicago page was not used. All actual URLs and applicable sections are in [source inventory](fiction-source-inventory.md). Subjective rules and custom vocabulary are not falsely attributed to the Blue Book.

## Automated verification

Unchanged baseline before implementation: **325 passed offscreen, 58.77 s**. Final: **412 passed offscreen, 69.35 s; 408 passed, 4 skipped native Wayland, 70.09 s**. Logs: artifacts/stage6-tests-offscreen-final.txt and artifacts/stage6-tests-wayland-final.txt. All newly registered rules have independent development checks, disabled/cancellation checks and negative examples; targeted tests cover contextual exceptions, dialogue, Unicode offsets, portable rules/profiles, import previews/conflicts, dictionary integration, incremental indexing and correction undo/redo. Existing shutdown/cancellation/stale-correction tests remain. Three historical category-only tests now explicitly disable newly functional categories when asserting that no analysis jobs run; their assertions were preserved.

KWin popup skips were investigated: existing tests explicitly skip when the compositor rejects a programmatic popup without a native input serial. A prior run completed all 399 then-collected tests without skips; the final run did not. Skipped physical popup interactions are not claimed verified. Initial sandbox Wayland startup could not access the compositor; native runs used authorized compositor access. No automated test establishes physical input latency, visual contrast under every theme or screen-reader usability.

## Accuracy evaluation

Four versioned SHA-256-frozen synthetic holdouts contain 456 records, independent from development fixtures but **not independently human reviewed**. Labels are agent-authored templates and mutations. Correct-fiction records repeat two passage structures; counts do not represent independent linguistic constructions. Evaluation enables the target patterns, not every possible style preference.

| Set | Records | Words | TP | FP | FN | Precision | Recall | FP/1K words |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Objective Dialogue |144|768|96|0|0|100%|100%|0|
| Selected Style patterns |56|432|40|0|0|100%|100%|0|
| Custom vocabulary matching |16|96|8|0|0|100%|100%|0|
| Correct synthetic fiction, Dialogue defaults |240|20,760|0|0|0|—|—|0|

These figures measure configured pattern matching, not contextual editorial appropriateness or prose quality. They meet the nominal 95% Dialogue precision target only on the narrow synthetic sample. Many rules have development tests but no separate positive holdout measurement. Contextual appropriateness and proposed-revision meaning preservation have not been independently adjudicated. Per-rule/region records and sample sizes are retained in artifacts/fiction-evaluation-v1.json. No real-world precision claim is justified.

A separate natural-fiction negative audit uses **25,061 whitespace-counted words, 616 paragraphs** from Jane Austen's Pride and Prejudice, [Project Gutenberg edition 1342](https://www.gutenberg.org/ebooks/1342), public domain in the USA. Full source/license, source hash, frozen excerpt, transformation method and negative-label assumptions are retained. It produced **zero Dialogue false-alarm candidates**. These are presumed-correct published-prose labels, not independently reviewed annotations; historical British conventions and one-author sampling limit applicability. It cannot measure recall or precision. The natural excerpt supplies substantial real fiction but does not complete the requested independently adjudicated positive/error evaluation or modern present-tense natural-fiction coverage. See artifacts/fiction-natural-evaluation-v1.json.

Existing category reruns: Commas TP26/FP1/FN2, precision96.30%, recall92.86%; Punctuation all TP28/FP4/FN3, definite TP18/FP0/FN2; Grammar definite TP398/FP0/FN31, precision100%, recall92.77%. These match Stage 5. Results retained as *-evaluation-stage6.json. Spelling regression tests pass; the project has no separate preexisting frozen spelling-accuracy evaluator to rerun. Do not interpret synthetic legacy results as natural-fiction accuracy.

## Performance

Actual hardware: Fedora Linux 44, KDE Wayland, Intel Core i5-8350U, 8 logical CPUs, approximately 15.45 GiB RAM. Matrix uses Qt offscreen event processing, a repeated 25-word paragraph, fresh processes/settings and cold parser where required. It measures automated event handling, not physical key-to-photon latency. Tests and some probes overlapped; host load/frequency were uncontrolled. Repeated text favors caches. Some final profile/validation code changes landed during the matrix; no significant detector change affects this repeated passage, but this is not a controlled final-build comparison.

Ten configurations at 1K, 10K, 50K and 100K words are retained in artifacts/performance-stage6.json. `combined` means Commas+Punctuation+Grammar. `all` deliberately enables every Style rule and observations, a larger workload than Stage 5 default categories. Profiles use their own defaults. Startup, idle RSS/CPU, peak tree RSS, first findings, full/incremental analysis, typing p95/p99, scrolling and popups are in raw records. No findings means first-visible/popup is absent, not zero. Off mode starts no jobs. The matrix does not include a new Grammar-only run; Stage 5's 4.33 s remains a historical baseline, not a fresh Stage 6 measurement.

| Words | Configuration | Full incl. load ms | First finding ms | Peak MiB | Typing p95/p99 ms | Scroll p95 ms |
|---:|---|---:|---:|---:|---:|---:|
|1000|off|15.76|—|84.73|2.29/6.82|1.48|
|1000|spelling|82.66|71.15754999995261|88.62|3.74/5.94|1.16|
|1000|dialogue|28.39|—|84.98|3.36/6.74|1.29|
|1000|style|1322.29|1298.945962000289|241.98|2.99/6.40|0.92|
|1000|fiction|1286.97|1268.3964019997802|241.37|3.99/8.47|1.43|
|1000|combined|1197.55|1179.5875510006226|242.53|4.90/9.44|1.63|
|1000|all|1487.46|54.52110199985327|245.28|3.51/9.71|3.98|
|1000|general|1404.62|67.81499400040047|245.58|3.94/5.18|2.17|
|1000|strict|1614.12|45.56087600030878|245.88|3.17/4.56|2.02|
|1000|author|1210.12|65.12840800041886|244.85|3.05/17.04|1.27|
|10000|off|18.14|—|85.62|2.99/7.74|2.63|
|10000|spelling|243.21|55.255841999496624|89.67|3.11/6.63|2.44|
|10000|dialogue|188.99|—|86.04|5.90/12.54|2.09|
|10000|style|1757.47|1204.0956589999041|242.48|5.44/12.29|2.76|
|10000|fiction|1954.38|1315.2682970003298|242.70|5.83/12.31|2.38|
|10000|combined|1614.82|1288.3953340005974|242.52|5.80/11.52|2.83|
|10000|all|1896.81|68.13263599997299|246.07|3.91/8.66|3.15|
|10000|general|1607.05|101.96753000036551|246.69|3.20/6.63|3.06|
|10000|strict|1641.34|79.82697500028735|245.49|3.32/20.88|3.04|
|10000|author|1791.49|83.66181299970776|246.98|3.86/7.21|3.49|
|50000|off|84.98|—|88.36|5.02/6.59|3.92|
|50000|spelling|994.90|96.28023599998414|93.44|3.25/7.79|5.27|
|50000|dialogue|768.82|—|89.57|2.69/10.12|4.03|
|50000|style|3662.90|1256.1277079994397|245.67|4.13/8.94|6.02|
|50000|fiction|3597.03|1237.9639240007236|246.97|3.05/7.06|4.44|
|50000|combined|2931.92|1219.8412050001934|247.60|5.27/12.52|5.33|
|50000|all|5498.68|139.64363699960813|253.59|2.48/12.05|7.33|
|50000|general|3894.88|125.78801000017847|251.57|2.12/4.12|6.63|
|50000|strict|3737.94|123.28169900047214|252.00|2.32/17.31|10.01|
|50000|author|4624.15|127.51683500027866|252.00|2.41/7.19|9.56|
|100000|off|158.53|—|91.84|2.43/3.73|7.10|
|100000|spelling|2616.38|193.38252899979125|98.66|4.46/10.05|4.79|
|100000|dialogue|1764.47|—|93.43|5.77/10.59|4.31|
|100000|style|7390.38|1633.210728999984|250.96|1.94/9.79|4.63|
|100000|fiction|9876.25|1628.3004460001393|250.89|4.10/8.70|9.33|
|100000|combined|6211.12|1646.777060000204|254.35|3.25/4.96|9.58|
|100000|all|11290.30|323.2503299996097|262.71|5.34/12.88|9.33|
|100000|general|7581.75|274.8546720004015|260.34|4.76/11.71|5.82|
|100000|strict|5938.41|190.46921500012104|260.62|3.50/6.10|5.83|
|100000|author|9923.60|180.46112000047287|260.31|2.32/12.31|18.44|

At 100K, Stage 5 all-default 8576.53 ms compares with Stage 6 General Fiction 7581.75 ms and all-style-enabled 11290.30 ms. The latter is approximately 31.6% longer and performs substantially more work; General Fiction is approximately 11.6% shorter on this noisy cache-friendly sample. Neither difference establishes a controlled speedup/regression. Typing p95/p99 under all-style analysis was 5.34/12.88 ms versus Stage 5 5.25/12.72 ms. Profile costs differ and need repeated controlled runs. No target-hardware claims are made.

Separate engine stress, artifacts/performance-stage6-stress.json: 5,000 custom entries cold matching 25.92 ms, warm 0.17 ms; 7,000 repeated paragraphs initial index 2369.46 ms; insert near beginning 13.17 ms with exactly one block retokenized; statistics snapshot 6.68 ms; thirty profile configuration changes 2.25 ms. These timings measure the named API operations, not GUI reanalysis after profile switching. The stress uses over 100K words and thousands of quotations. GUI rapid-edit/cancellation cases are exercised in regression tests; a complete new large-paste/rapid-typing/profile-switch GUI stress matrix has not been delivered. No fresh native startup or native latency benchmark beyond tests is claimed.

Reproduce with the project virtualenv: `tools/evaluate_fiction.py`, `tools/evaluate_fiction_natural.py`, `tools/evaluate_commas.py`, `tools/evaluate_punctuation.py`, `tools/evaluate_grammar.py`; `QT_QPA_PLATFORM=offscreen .venv/bin/python tools/benchmark_fiction.py`; `tools/benchmark_fiction_stress.py`. Do not pass --create for frozen holdouts. Run pytest with offscreen or native wayland as appropriate.

## Unfinished Stage 6 requirements

These are remaining implementation/validation work, not implicitly deferred to Stage 7:

- Connect cross-paragraph repetition windows and related occurrences to GUI findings, with sentence windows, case/inflection options, terminology exclusions and configurable descriptive-expression indexing. GUI statistics needs a live incremental panel if required rather than an on-demand estimate.
- Complete clause-count and nesting-depth thresholds, threshold/region UI coverage, custom repetition-threshold rule definitions, more approachable custom-rule field forms, and exception/conflict previews with full entry details rather than counts alone.
- Expand trusted quotation-region metadata, interrupted/trailing classification, explicit missing-continuation/open/closure checks that coordinate with Punctuation, action-beat/tag discrimination, and sentence-fragment coverage. Current local patterns and uncertain-state representation are incomplete.
- Harden malformed on-disk settings recovery and large substring-rule workloads; add comprehensive adversarial import/profile schema cases. Existing validation covers common invalid fields but is not a complete portable schema implementation.
- Finish controlled final-build performance repeats, fresh Grammar-only/native startup/unique-paragraph probes, larger overlapping-observation/paste/profile-switch stress, and GUI statistics update timing. Grammar and style share one batch result, so lower-priority style work can still delay grammatical findings in that batch.
- Broaden per-rule independent positive/negative holdouts and natural present-tense fiction, independently adjudicate contextual style appropriateness and revision safety, and perform physical KDE light/dark/accessibility/popup testing.
- Improve cross-category coordination beyond exact correction/fragment ownership. Permanent full-rule metadata harmonization across older catalogs also remains incomplete.

## Semantic candidates for Stage 7, pending explicit approval

Speaker/coreference inference; unmarked internal monologue; flashback and narrative-time understanding; character-voice intent; semantic filter meanings, adjective/passive ambiguity, redundancy and hedging appropriateness; safe broad active-voice transformations; meaningful repeated imagery; literary cliché interpretation; action/point-of-view-preserving rewrites. These require deeper understanding and must not be presented as deterministic grammar facts. No Stage 7 implementation is authorized or started.

## Manual checks

1. Launch `./launch.sh` under KDE Wayland. Expand Dialogue. Enter “I understand.” she says. Inspect the period finding, approve its comma correction, then Undo/Redo. Test “Ready?” She asks. and “Ready?” she opens the door. Confirm smallest meaningful ranges and explanations.
2. Enter “I thought,” she says, “you were leaving.” and unfinished speech with an em dash or ellipsis. General defaults should preserve them. Test quoted excerpts, nested quotes, dialect and multi-paragraph speech.
3. Temporarily disable/re-enable Dialogue, then an individual rule; verify preservation and immediate removal. Enable selected Style patterns, toggle narration/dialogue and observations, and inspect explanations without passage rewrites.
4. Open Rules and profiles. Explicitly apply Custom Author Profile. Enter The woman enters. Review proposed Fem, approve only intentionally, and Undo. Verify Fem is accepted by Spelling. Inspect filter/hedge/passive findings and action-before/interruption preferences.
5. Create a custom rule, edit/duplicate/search/group/test it, export JSON, preview conflicting import and select skip/merge/replace deliberately. Exercise Unicode, inflections, exceptions and narration/dialogue applicability. Edit/import/export a contraction dictionary and test “Yes, I am.”
6. Save a profile copy, rename/export/import it, restart, switch profiles, and verify settings/category/threshold persistence. Add document JSON preferences to a saved TXT/Markdown file; check manuscript bytes remain unchanged. Move a test copy and verify global inheritance at its new path.
7. Open Document statistics after findings settle, close it, edit and reopen. Treat sentence and quoted/dialogue counts as estimates. No quality score should appear.
8. Load a long manuscript, type and scroll during checking, edit near its beginning, test Ignore Once/Disable This Rule/custom-manager links, stale proposals and shutdown. Inspect both KDE themes and physical popup interaction. Do not count automation skips as manual verification.


Subsequent work is recorded in [Stage 6B](stage-6b-report.md); the counts and unfinished list above describe the historical Stage 6 build.
