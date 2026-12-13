# Stage 5 implementation and verification report

Date: 2026-12-06. Scope stops at Stage 5. Dialogue and Style categories remain reserved. No writing application outside Blue_Book was modified.

## Functionality and rule coverage

Implemented **27 independently configurable, restricted grammar patterns**, **22 enabled by default** and **5 disabled by default**. Every source principle is marked partially implemented because its broader linguistic coverage is deferred. No unimplemented control is presented as working. This is a bounded core grammar implementation, not complete English grammar or complete Blue Book coverage.

The Grammar sidebar supports expandable subgroups, persistent individual switches, enable/disable all, restore defaults, optional/probable findings, uncertain suppression, narration/dialogue and narration preference. Temporarily disabling the category preserves overrides. Source-linked explanations, Ignore Once, Disable This Rule, alternative and multi-edit corrections reuse the existing explicit-approval popup. Corrections validate expected text and offsets, reject stale generations, and form one undo transaction. Green dashed grammar marks have a distinct shape and theme-sensitive colors. Distinct overlaps remain reachable through popup Also actions; the last decoration at an identical range can visually cover another category underline.

- Subject-verb agreement: grammar.agreement, grammar.existential.
- Verb forms: grammar.participle, grammar.modal_base, grammar.do_base, grammar.progressive.
- Pronoun case: grammar.subject_case, grammar.object_case, grammar.who_subject, grammar.whom_formal, grammar.reflexive_case.
- Pronoun agreement: grammar.reflexive.
- Adjectives and adverbs: grammar.comparison.
- Articles and determiners: grammar.article, grammar.demonstrative.
- Commonly confused words: grammar.could_have, grammar.should_have, grammar.would_have, grammar.their, grammar.your, grammar.then_than, grammar.to_too.
- Parallel structure: grammar.parallel.
- Negation: grammar.double_negative.
- Sentence fragments: grammar.fragment.
- Other grammar rules: grammar.redundant_at.
- Run-on sentences: grammar.fused.

Recommended enabled IDs: grammar.agreement, grammar.existential, grammar.participle, grammar.modal_base, grammar.do_base, grammar.progressive, grammar.subject_case, grammar.object_case, grammar.reflexive, grammar.who_subject, grammar.comparison, grammar.article, grammar.demonstrative, grammar.could_have, grammar.should_have, grammar.would_have, grammar.their, grammar.your, grammar.then_than, grammar.to_too, grammar.reflexive_case, grammar.fused.

Disabled IDs: grammar.whom_formal, grammar.parallel, grammar.double_negative, grammar.fragment, grammar.redundant_at.

Every rule’s original explanation, examples, source title/URL/section/date, detection conditions, exceptions, defaults, limitations and observed per-rule counts are in [core grammar rules](core-grammar-rules.md) and the machine-readable catalog.

## Verified references and deferred scope

Primary reference: The Blue Book of Grammar and Punctuation, via GrammarBook.com. [Source coverage inventory](grammar-source-inventory.md) records the verified pages and sections and failed guessed URLs. Sources include Subject-Verb Agreement, Pronouns, Who vs. Whom, Whoever vs. Whomever, Irregular Verbs, Past Participles, Adjectives and Adverbs, Prepositions, Effective Writing, Clauses and Phrases, noun/subject identification, demonstratives, articles, and individual confusion entries. No supplementary sources and no copied substantial source passages.

Deferred: document-level semantic tense consistency; broad -ly substitutions; semantic modifier attachment; unfamiliar noun number/countability/pronunciation; missing articles; general collective/unit/portion agreement; comparative case ellipsis; gender inference; cross-sentence antecedents and possessives; unrestricted fused clauses; and most semantic confusion groups. Present/past narration, memories, predictions, conditionals, singular they, fragments, linking verbs, flat adverbs and invented terms remain accepted. Its/it’s remains in Punctuation; it is not duplicated in Grammar. Whose/who’s is deferred. Detailed source omissions are inventoried rather than silently advertised as functioning.

Narration preference defaults to no specified preference. The desktop stores it in application settings, not separate per-file metadata. It changes no diagnostic behavior. Dialogue checking defaults off. Probable dialogue findings require dialogue enabled, probable enabled and uncertain suppression disabled; negation/fragment reviews need another explicit option. The aggressive evaluation demonstrates why these safeguards matter.

## Architecture and dependencies

The Qt-independent GrammarAnalyzer accepts existing CheckConfig and produces immutable Finding/Correction/TextEdit objects. GrammarView centralizes dependency subjects, coordinated case roles and conservative number; a bounded lexicon provides verb forms. No lemmatizer inference or unknown-word/gender guessing. All analyses operate locally offline. No dependencies added, no system Python changes, no generative models, cloud, GPU or NPU.

The worker shares one ProcessParser with comma and punctuation analysis. A new bounded 256-entry parent cache avoids repeated process calls; the existing child cache remains. Each excludes paragraphs above 8,192 characters; analysis skips paragraphs above 24,000 characters. Candidate gates skip syntactic analysis when no enabled rule has evidence to investigate. Grammar extends existing quotation-state propagation, incremental visible/cursor scheduling, cancellation and stale snapshot rejection. Spelling remains on a separate worker. Batch size remains 32 blocks / 16 KiB. Exact duplicate structured corrections have one category owner; semantic cross-category conflict arbitration is deferred. The parent cache adds bounded token-record memory. [Public API](engine-api.md) documents integration.

## Automated verification

Baseline before implementation: **271 passed offscreen, 60.60 s**, recorded in `artifacts/stage5-baseline-tests.txt`. Existing rule behavior was retained; historical category-only tests explicitly turn off the newly functional Grammar category. The legacy API test now requests Spelling explicitly for its old ungrammatical example. Assertions were not removed.

**Final results: 325 passed offscreen in 77.07 seconds; 321 passed, 4 skipped under native Wayland in 73.77 seconds.** The four skips concern popups rejected by KWin without physical input.

Final test logs: `artifacts/stage5-tests-offscreen.txt` and `artifacts/stage5-tests-wayland.txt`. Grammar development tests cover every rule independently, positive/negative examples, corrections resolving their target, metadata, disabling, dialogue, fictional safeguards, Unicode and inherited dialogue. GUI tests cover persistence, decorations, correction application, undo/redo, stale rejection, Ignore Once, explanation-only findings, source actions, tense settings, overlap and no disabled jobs. Existing shared-worker tests cover insertion, cancellation and shutdown. These are automated GUI tests, not physical interactive review. Native KWin may reject popup tests without a physical input serial; skipped tests are not counted as verified.

## Frozen accuracy evaluation

The versioned corpus contains **1,134 sentence-level records** and **11,425 words annotated correct**. Some records contain multiple sentences or multiple errors. It is separate from development fixtures and frozen with SHA-256 fcb8fbd8ee0523a8cc72faf97f9c30eacba3a156d93ee477dba329c7542ba9c5. A generator refuses to overwrite it. No cases were removed after evaluation. A few deliberately unsupported constructions remain false negatives.

Original agent-authored synthetic templates and explicit error mutations; programmatically assembled and template-checked. No independent human review. Strong template correlation; not a general real-world accuracy estimate.

These are original synthetic prose variations with correlated templates. They do not constitute 1,134 independent grammatical constructions or independently reviewed natural fiction. A human-reviewed natural-fiction holdout remains an external validation limitation; no general real-world 95% precision claim is made. Rules were not tuned against final holdout outcomes. An inherited-quote regression was subsequently fixed from code inspection and a new development test; it does not change any holdout text/context.

| Classification | TP | FP | FN | Precision | Recall | FP / 1K correct words |
|---|---:|---:|---:|---:|---:|---:|
| All options | 448 | 10 | 36 | 97.82% | 92.56% | 0.875 |
| definite | 398 | 0 | 31 | 100.00% | 92.77% | 0.000 |
| probable | 0 | 10 | 5 | 0.00% | 0.00% | 0.875 |
| optional | 50 | 0 | 0 | 100.00% | 100.00% | 0.000 |

Definite findings meet the 95% acceptance target on this synthetic sample only. The nominal definite precision Wilson interval is 99.04–100%; template correlation makes that interval too optimistic for generalization. Probable dialogue findings perform poorly on deliberate dialect and are suppressed by recommended settings. No corpus filtering was used to improve the result.

| Slice | Records | TP | FP | FN | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| narration | 1004 | 448 | 0 | 31 | 100.00% | 93.53% |
| dialogue | 130 | 0 | 10 | 5 | 0.00% | 0.00% |
| present | 642 | 264 | 10 | 28 | 96.35% | 90.41% |
| past | 492 | 184 | 0 | 8 | 100.00% | 95.83% |

Per-subgroup and individual-rule results, predictions, classifications, sample sizes and uncertainty are retained in `artifacts/grammar-evaluation-v1.json`; per-rule counts also appear in the rule reference. Evaluation enables every implemented rule and aggressive dialogue options, so it must not be described as the recommended-default configuration.

Comma regression: TP 26, FP 1, FN 2; precision 96.30%, recall 92.86%, unchanged. Punctuation regression: all findings TP 28, FP 4, FN 3; precision 87.50%, recall 90.32%; definite TP 18, FP 0, FN 2, unchanged. Original Stage 4 sample-size limitations still apply. Raw results: `comma-evaluation-stage5.json` and `punctuation-evaluation-stage5.json` in artifacts.

## Performance methodology and measurements

Actual platform: Fedora 44, KDE Wayland, Python 3.11.18, Qt 6.12.1, Intel Core i5-8350U, 15.45 GiB RAM. The four-size GUI matrix uses the same repeated 25-word paragraph and fresh processes/settings as Stage 4. It measures actual event handling and repaint work, not physical key-to-photon latency. Repeated text favors caching and is not a natural manuscript. Host load and CPU scaling were uncontrolled; some tests/probes ran concurrently, so small differences are not statistically meaningful.

Combined now means Commas + Punctuation + Grammar; all adds Spelling. Initial times include load and cold parser initialization where applicable. Incremental times in the raw matrix include debounce; event-handler times exclude OS/compositor latency.

| Words | Mode | Initial ms | First visible ms | Peak tree MiB | Typing p95 / p99 ms | Scroll p95 ms | Popup ms |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1000 | off | 8.91 | — | 83.84 | 3.83 / 5.32 | 3.86 | — |
| 1000 | spelling | 74.21 | 61.72 | 87.16 | 2.14 / 14.88 | 2.35 | 49.86 |
| 1000 | commas | 1807.78 | 1789.49 | 240.02 | 3.68 / 7.85 | 3.27 | 8.85 |
| 1000 | punctuation | 31.61 | — | 83.76 | 5.81 / 8.99 | 2.81 | — |
| 1000 | grammar | 1689.80 | — | 239.99 | 4.55 / 7.25 | 2.35 | — |
| 1000 | combined | 1596.39 | 1577.61 | 240.85 | 3.79 / 8.03 | 3.66 | 8.98 |
| 1000 | all | 1826.70 | 85.64 | 243.98 | 4.66 / 19.72 | 3.39 | 49.94 |
| 10000 | off | 50.75 | — | 83.79 | 7.32 / 16.14 | 6.59 | — |
| 10000 | spelling | 383.98 | 129.08 | 88.27 | 3.29 / 4.91 | 3.66 | 43.99 |
| 10000 | commas | 2396.09 | 1980.54 | 240.68 | 5.15 / 11.34 | 6.24 | 11.51 |
| 10000 | punctuation | 169.02 | — | 84.62 | 3.91 / 6.94 | 4.85 | — |
| 10000 | grammar | 2717.19 | — | 239.90 | 6.61 / 16.11 | 5.74 | — |
| 10000 | combined | 2196.53 | 1671.12 | 241.67 | 2.47 / 4.17 | 6.26 | 9.87 |
| 10000 | all | 2245.37 | 76.73 | 244.54 | 5.48 / 7.14 | 6.74 | 42.61 |
| 50000 | off | 75.01 | — | 87.12 | 6.12 / 9.64 | 6.50 | — |
| 50000 | spelling | 1251.88 | 116.80 | 92.06 | 4.88 / 7.53 | 6.29 | 42.53 |
| 50000 | commas | 2891.69 | 1614.66 | 245.34 | 3.79 / 4.38 | 21.02 | 11.24 |
| 50000 | punctuation | 603.24 | — | 87.97 | 7.08 / 10.80 | 8.62 | — |
| 50000 | grammar | 3198.63 | — | 244.39 | 4.25 / 5.61 | 14.12 | — |
| 50000 | combined | 5146.82 | 2237.97 | 246.07 | 4.20 / 7.21 | 8.85 | 8.04 |
| 50000 | all | 4815.94 | 155.19 | 250.58 | 3.38 / 9.82 | 9.39 | 50.51 |
| 100000 | off | 136.77 | — | 90.64 | 5.20 / 10.87 | 8.62 | — |
| 100000 | spelling | 2806.58 | 182.18 | 97.16 | 6.23 / 12.57 | 8.48 | 43.56 |
| 100000 | commas | 4803.59 | 1782.64 | 252.78 | 3.76 / 7.53 | 12.77 | 9.51 |
| 100000 | punctuation | 1070.07 | — | 92.35 | 3.97 / 8.13 | 8.26 | — |
| 100000 | grammar | 4331.22 | — | 248.79 | 5.40 / 8.02 | 8.08 | — |
| 100000 | combined | 6715.86 | 1878.04 | 253.25 | 4.11 / 5.14 | 9.85 | 8.70 |
| 100000 | all | 8576.53 | 217.23 | 258.76 | 5.25 / 12.72 | 12.17 | 66.12 |

Full startup/idle memory/CPU, first visible result, incremental timing, parser/cache counts and popup timing for every configuration are retained in `artifacts/performance-stage5.json`. No finding means first-visible and popup measures are absent, not zero.

100K Stage 4 → Stage 5: punctuation 1,045.53 → 1070.07 ms; all categories 8,524.16 → 8576.53 ms. Grammar alone takes 4331.22 ms. Shared process caching offsets some additional grammar work; this is an observation on this workload, not a guaranteed speedup.

Three native Wayland startup/idle/typing/scrolling runs are in `artifacts/performance-stage5-native.json`. The native benchmark also retains a pathological single 100K-word paragraph probe: hundreds of milliseconds of layout latency remain possible. Paragraph skipping bounds parser work, not Qt layout cost. This is an existing large-paragraph limitation.

Stress: paste return 117.38 ms, settled 2570.44 ms; rapid typing p95/p99 2.58/3.64 ms; downstream quotation-state change over 2002 blocks settles in 871.87 ms. Grammar now starts a parser for the opening agreement error, so cold first results are slower than the Stage 4 lexical-only stress. Spelling has its own worker. See `artifacts/performance-stage5-stress.json`.

Per-subgroup warm execution costs and parser initialization are recorded in `artifacts/performance-stage5-groups.json`. The unique-paragraph engine probe in `artifacts/performance-stage5-diverse.json` avoids parser cache hits and is reported separately from GUI latency. These synthetic tests do not exhaust arbitrary overlapping-error or long-manuscript scenarios.

Reproduce: run `.venv/bin/python tools/evaluate_grammar.py`, `tools/evaluate_commas.py`, `tools/evaluate_punctuation.py`; then `QT_QPA_PLATFORM=offscreen .venv/bin/python tools/benchmark_grammar.py`, `tools/benchmark_grammar_stress.py`, `tools/benchmark_grammar_groups.py`, `tools/benchmark_grammar_diverse.py`; run native startup with `QT_QPA_PLATFORM=wayland .venv/bin/python tools/benchmark_stage5_native.py`. Use the virtualenv interpreter for each tool.

## Manual verification and remaining limits

1. Launch `./launch.sh` in KDE Wayland. Expand Grammar and Subject-verb agreement. Type “The container of batteries are empty.” and inspect the dashed underline on “are”. Open its explanation/source, explicitly accept “is”, then Undo and Redo.
2. Check “She has went outside.”, “There is three robots outside.” and “The door opens she enters.” Inspect alternate run-on corrections and verify a period plus capitalization undoes together.
3. Disable one rule; confirm its finding disappears. Disable and re-enable Grammar; confirm the individual preference survives. Restart to verify persistence. Restore recommended defaults.
4. Enter “Jeffrey opens the door. He remembers the warning Jill gave him yesterday.” Confirm present narration plus past memory is accepted under every narration preference. Test singular they, invented terminology and linking verbs.
5. Enter dialect inside curly and straight quotation marks. Default grammar should preserve it. Explicitly enable aggressive dialogue options to inspect probable reviews, and turn them back off afterward.
6. Enable optional fragments/parallelism and suggestions. Inspect explanation-only findings. Verify source links, Ignore Once and Disable This Rule; cancel popups without changing prose.
7. Load a long manuscript, edit near the start, type rapidly, scroll and toggle categories. Verify old findings disappear, spelling continues, cursor/selection and modified state are preserved by decorations. Review KDE light/dark theme contrast and physical popup behavior.

Not physically verified: mouse/keyboard/compositor latency, screen-reader behavior and contrast under every KDE theme. Native automated startup and tests do not replace this manual review. Long single paragraphs, cross-paragraph corrections, nested single-quote interpretation, semantic dialogue/monologue recognition and broad cross-category arbitration remain limited. Independent human annotation remains external. No Stage 6 work has begun.

## Additional measured detail

Unique-paragraph engine-only probe (no cache hits):

| Requested words | Actual words | Paragraphs | Initial analysis ms | Findings |
|---:|---:|---:|---:|---:|
| 1000 | 1000 | 40 | 1675.35 | 0 |
| 10000 | 10000 | 400 | 3845.40 | 0 |
| 50000 | 50000 | 2000 | 17451.90 | 0 |
| 100000 | 100000 | 4000 | 31279.90 | 0 |

Native three-run ranges (automated event processing):

- external_startup_ms: 409.77–530.31.
- inside_startup_ms: 346.84–467.07.
- idle_rss_mib: 89.16–92.30.
- idle_cpu_percent_one_core: 0.19–0.38.

Group microbenchmark cold parser initialization: 1341.62 ms. Warm median execution per multi-error passage:

- Adjectives and adverbs: 0.050 ms (100 repetitions).
- Articles and determiners: 0.075 ms (100 repetitions).
- Commonly confused words: 0.102 ms (100 repetitions).
- Negation: 0.049 ms (100 repetitions).
- Other grammar rules: 0.047 ms (100 repetitions).
- Parallel structure: 0.063 ms (100 repetitions).
- Pronoun agreement: 0.053 ms (100 repetitions).
- Pronoun case: 0.095 ms (100 repetitions).
- Run-on sentences: 0.114 ms (100 repetitions).
- Sentence fragments: 0.026 ms (100 repetitions).
- Subject-verb agreement: 0.139 ms (100 repetitions).
- Verb forms: 0.107 ms (100 repetitions).

The 100K matrix after-dispatch incremental times are 15.55 ms for Grammar and 10.02 ms for all categories; end-to-end including debounce is 312.22 and 303.31 ms. Differences between modes are noisy single-run observations.
