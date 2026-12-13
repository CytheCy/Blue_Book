# Stage 6 acceptance checklist

## Stage 6B handoff

Baseline: 2026-12-07, 412 offscreen tests pass (63.97 s). Original requirements are the user-supplied Stage 6B specification and the unfinished list in stage-6-report.md. Preserve frozen datasets and stable IDs. No Stage 7 work is authorized.

| Requirement | Implementation task | Verification task | Status |
|---|---|---|---|
| Cross-paragraph repetition | Incremental occurrence index, bounded windows, exclusions, GUI navigation | Unicode downstream offsets, edit reuse, clustering | Implemented; full offset/group assembly remains linear |
| Live statistics | Optional asynchronous incremental panel | Hidden-work suppression, stale results | Live dock implemented; enabled-observation counts, automated visibility/navigation checks |
| Complexity | Total clauses, subordinate clauses, nesting, controls | Parser reliability and measured explanations | Implemented; measured parser fixtures |
| Custom repetition | Declarative thresholds, persistence, import/export | Word/sentence windows, regions, exceptions | Implemented; indexed targets, round trips tested |
| Rule manager | Structured fields, sample details, actual conflicts | Form round trip and legacy JSON | Implemented forms; large conflict paging and repetition exception preview partial |
| Dialogue regions | Conservative attribution, continuation checks | Ambiguous speech verbs, nested/interrupted dialogue | Partial; limited attribution metadata expanded |
| Fragments | Full-sentence preference with composition exclusions | Imperatives, headings, fragments, duplicate ownership | Partial; imperative and nested-dialogue protections added; semantic cases remain |
| Validation | Bounded schema validation and recoverable settings | Invalid types/versions/Unicode, mixed valid entries | Partial; per-field recovery and bounds implemented, exhaustive matrix outstanding |
| Large dictionaries | Indexed substring/phrase matching | 100/1K/5K/10K cold/warm adversarial benchmarks | Implemented literal automaton; serial benchmarks recorded separately |
| Scheduling | Deliver objective results before style, shared parsing | Cancellation, disabled rules, shutdown | Implemented objective partial delivery; no preemptive scheduling |
| Coordination | Conservative duplicate ownership | Independent category toggles, contradictory proposals | Partial; existing exact correction/fragment ownership retained |
| Metadata | Compatible common metadata view | Stable IDs, honest partial coverage | Implemented compatible common view; older source catalogs unchanged |
| Evaluation | Separate diverse versioned examples, preserve holdouts | TP/FP/FN and annotation provenance | Expanded v2; human/context/meaning review external |
| Human review tool | Portable review utility and missed-error records | Export round trip; actual review external | Implemented local utility; physical interaction external |
| Performance | Serial final-build repeatable matrix | Sizes/configurations, median/min/max/percentiles, old workload comparability | Partial; serial engine probes and GUI subset, complete matrix outstanding |
| GUI | Offscreen/native suites, popup investigation, manual checklist | Physical KDE themes/input/accessibility external | Automated suites; physical themes/input/accessibility external |
| Documentation | Engine integration, final report, limitations | Claims traceable to artifacts | Updated; readiness explicitly remains open |

External validation covers independent editorial adjudication and physical KDE interaction and accessibility. Semantic interpretation remains deferred pending explicit Stage 7 approval.

## Stage 6C dispositions

The rows above record the 6B handoff. The [6C report](stage-6c-report.md) gives the final-build comparisons, test logs, hardware and remaining work.

| Item | Disposition and evidence | Limitation |
|---|---|---|
| Cross-paragraph repetition | Implemented stable block-relative cluster members and delayed absolute range conversion. Fresh comparisons include split, join, undo, redo, anchor deletion and 2,000 disjoint clusters in [development tests](../tests/test_stage6c.py). | Snapshot splitting, layout and publication still visit the document. A changed group can require a full scan of its members. |
| Live statistics | Verified that hiding the dock suppresses snapshot computation while repetition continues. The GUI benchmark waits for statistics delivery and records snapshot time. | Counts remain estimates. |
| Complexity | Retained existing clause measurements and parser tests, with cancellation checks during nesting traversal. | The parser supplies estimates for supported sentence structures. |
| Custom repetition | Implemented sample tracing of counted and exempt occurrences with a marker at the emitted threshold. The preview uses the live occurrence matcher. | Exceptions use a local text window. |
| Rule manager | Implemented paged conflict review, side-by-side values and per-entry decisions. An isolated 101-conflict import tests cancel and selective commit. Save errors focus a matching field and set its accessible description. | Advanced JSON syntax and schema-wide errors use the form message. |
| Dialogue regions | Added inherited straight and curly delimiter handling for narration after continued speech. Paired original cases test the error and the valid contraction. | Speaker identity and ambiguous excerpts remain outside deterministic coverage. |
| Fragments | Grammar ownership applies within the affected sentence. GUI tests keep a separate Style fragment in the same paragraph and exercise each category alone. | Headings, imperatives and unfinished prose have conservative exclusions. Authorial intent needs external judgment. |
| Validation | Tested recoverable and malformed QSettings, version/type/size/Unicode bounds, import decisions, interrupted document-settings replacement and restart. Damaged editorial values are retained under recovery keys on replacement. | The interrupted-write test simulates a failed rename. |
| Large dictionaries | Retained the indexed literal matcher and 6B scaling series. The [6C paste probe](../tools/probe_stage6c.py) exercises the editor with 5,000 rules and 3,000 quotations. | Synthetic workload. |
| Scheduling | Verified obsolete Style cancellation and separate visible Spelling, Grammar and Style delivery under load. Tested coalescing, toggles, profile changes and close while busy. | Cancellation is cooperative. A parser call already in flight can finish before the next checkpoint. |
| Coordination | Consolidated matching edit sequences, retained explanations, exposed overlapping alternatives and guarded queued navigation. Category combinations are covered in the 6C tests. | Semantic equivalence beyond identical edits remains outside scope. |
| Metadata | Reused existing rule IDs, classification and source metadata. | Older catalogs retain their documented coverage limits. |
| Evaluation | Reran all six frozen evaluators. The [comparison](stage-6c-report.md) distinguishes scoring-output differences from changed predictions. | No independent spelling holdout. |
| Human review | Preserved the [review utility](../tools/review_fiction.py) and [review package](../artifacts/stage6c/stage6b-review-package.json). | Independent judgments pending. |
| Performance | Completed all 96 cells and 288 repetitions. [Raw events and aggregates](../artifacts/stage6c/matrix/fedora/summary.md) and [100K acceptance](../artifacts/stage6c/matrix/fedora/acceptance.md) cover every configuration. | Reference peaks on the varied 100K corpus were 415.6 MiB for Style-only and 422.9 MiB for full rules. Both meet the preferred peak below 450 MiB and the acceptance ceiling of 512 MiB. |
| GUI | Final suites passed in offscreen and native Wayland sessions. | [Physical checklist](stage-6c-platform.md) awaiting a KDE operator. |
| Documentation | Added the target command, physical checklist, report and [provider integration points](engine-api.md#stage-6c-integration-points-for-a-future-optional-provider). | General-purpose Fedora KDE Wayland systems are the development target. |

## Final engineering acceptance

**Closed on December 12, 2026.** All engineering checks passed. Stage 7 awaits explicit authorization. The [final measurements and test results](stage-6c-report.md#final-engineering-acceptance) record the basis for closure.

| Check | Required outcome |
|---|---|
| Fedora platform | General-purpose Fedora Linux with KDE Plasma and Wayland. The HP EliteBook 830 G5, Core i5-8350U and 16 GB RAM provide the reference baseline. |
| Ordinary 100,000-word deterministic analysis | Peak process-tree RSS preferably below 450 MiB and at most 512 MiB. Future optional AI inference has a separate budget. |
| Pre-parser idle memory | Process-tree RSS below 100 MiB. |
| Automated typing during analysis | Per-cell pooled p95 below 10 ms and p99 below 20 ms. |
| Document lifetime | Repeated edits, replacements and profile switches reach a stable memory range. Retired document data is released. |
| External validation | Physical KDE keyboard, theme, accessibility and popup checks, plus independent editorial review. Both can proceed after engineering closure. |
