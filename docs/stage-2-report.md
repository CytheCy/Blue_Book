# Stage 2 implementation and verification report

Stage 2 implements local spelling only. Commas, punctuation, grammar, dialogue and style retain their independent persistent switches and placeholders. No Stage 3 rules, AI, cloud services, GPU/NPU dependencies, embedded browser or changes to another writing application were introduced.

## Delivered

- Offline American English Hunspell checking after a configurable 300 ms pause, with background initial checking, changed-paragraph analysis, prioritized cursor/visible paragraphs, bounded job batches, cancellation and stale result rejection.
- Native red wavy block decorations, Unicode-safe hit testing, lazy correction suggestions, explicit undoable replacement, Ignore Once, document-session Ignore All and persistent personal words.
- Native searchable dictionary manager with add/remove and UTF-8 import/export, atomic persistence, duplicate suppression and damaged-file recovery.
- Four functioning spelling filters plus delay control; disabling spelling removes decorations and stops scheduling work. Other category settings remain intact.
- Qt-independent tokenizer, spelling provider, native dictionary access, personal storage, rule dispatcher and extended finding/rule metadata. See [integration API](engine-api.md).

## Engine evaluation and dependencies

Selected **Hunspell 1.7 via its stable C API**, loaded with standard-library ctypes. No Python packages were added; PySide6 Essentials remains the GUI runtime dependency. Fedora system packages are `hunspell` and `hunspell-en-US`. Dictionaries default to `/usr/share/hunspell`, configurable through `BLUE_BOOK_DICTIONARY_DIR`. Missing library/dictionary errors appear in the status bar and leave editing available. System Python and system dictionary files are never modified.

| Candidate | Assessment for this application |
|---|---|
| Hunspell | Established dictionary/affix engine, en_US contractions and possessives, useful ranked suggestions, native C ABI, already installed on this Fedora host. Bounded caches and lazy suggestions limit overhead. Chosen. |
| Nuspell | Modern C++ implementation using Hunspell dictionaries and ICU Unicode support. Attractive alternative; its C++ integration adds a binding/build layer to this Python project. Upstream speed claims were not independently benchmarked here. |
| Enchant/PyEnchant | Useful provider abstraction and personal word-list APIs, but adds another library/Python package and provider-order configuration. Direct Hunspell makes the chosen backend and dictionary explicit. |
| Aspell | Established local checker with English suggestion support; requires its own dictionary/runtime path. No measured accuracy or memory advantage was established here to justify changing the installed dictionary stack. |
| Pure Python edit-distance packages | Easy installation but generally require another word-frequency corpus and do not supply Hunspell's affix/dictionary behavior. Avoided rather than recreating dictionary spelling behavior. |

This is an integration/requirements evaluation, **not** a comparative accuracy study or benchmark of all candidates. Accuracy and suggestions were exercised with the installed en_US dictionary. Thread safety does not rely on simultaneous native access: one worker owns the desktop backend, and the adapter additionally locks calls. The application-owned personal dictionary avoids provider/system-global writes.

Hunspell is offered under LGPL-2.1-or-later / GPL-2.0-or-later / MPL-1.1 alternatives; dictionary licensing is separate. The installed dictionary is Fedora's hunspell-en 0.20260225 package (SCOWL/wordlist-derived), carrying LGPL-2.1-or-later AND LGPL-2.1-only AND BSD-3-Clause-Modification notices; distribution should retain those packaged notices. Nuspell is LGPL-3.0-or-later. These dependencies are dynamically used, not vendored into this repository.

Primary references: [Hunspell upstream](https://github.com/hunspell/hunspell), [Fedora Hunspell package](https://packages.fedoraproject.org/pkgs/hunspell/hunspell/), [Nuspell upstream](https://nuspell.github.io/), [Fedora Nuspell package](https://packages.fedoraproject.org/pkgs/nuspell/nuspell/), [PyEnchant provider FAQ](https://github.com/pyenchant/pyenchant/blob/main/website/content/faq.rst), [Fedora Aspell package](https://packages.fedoraproject.org/pkgs/aspell/aspell/).

## Verification

Automated tests cover Stage 1 behavior plus spelling/suggestions, contractions/possessives, capitalization, hyphens, Markdown/URL/email exclusions, Unicode/astral positions, dictionary persistence/import/export/corruption, cancellation, debounce, incremental block counts, large paste, deletion, rapid changes, stale corrections/results, replacement, undo/redo, ignores, settings, underlines, popup actions, and shutdown. Rule contract tests cover independent enablement, overlaps and zero-length ranges, and subprocess tests verify no PySide6 imports in the engine.

**71 tests passed offscreen (6.02 seconds); native Wayland: 69 passed, 2 skipped (6.05 seconds).** Both native skips concern compositor refusal of synthetic/programmatic popup grabs; all popup paths run offscreen. All 37 Stage 1 tests are retained. `compileall` passed and `uv pip check --python .venv/bin/python` found no dependency conflicts. Native window/underline appearance was captured and inspected in `artifacts/Blue_Book-stage2-wayland.png`. Commands:

```bash
.venv/bin/python -m pytest -q
QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest -q
.venv/bin/python tools/benchmark.py
QT_QPA_PLATFORM=offscreen .venv/bin/python tools/benchmark_spelling.py
```

## Measurement environment and method

Available hardware: **Intel Core i5-8350U, 8 logical CPUs, 15.45 GiB RAM**, Fedora 44, KDE Plasma Wayland, Linux 7.3.6, Python 3.11.18, Qt/PySide6 6.12.1.

The comparable benchmark preserves Stage 1's three fresh-process native Wayland runs, five-second idle sampling, 100,000-word/10,000-paragraph manuscript, 90 typing samples, 30 undo/redo pairs, 60 scroll positions and pathological single-paragraph stress case. External startup includes process/import/window event processing. `artifacts/performance-stage1.json` preserves the historical baseline; final comparable output is `artifacts/performance-stage2-comparable.json`.

The spelling matrix uses separate processes for 1K/10K/50K/100K words, each with spelling enabled and disabled, under **offscreen Qt** to make unattended popup timing reproducible. Each fiction-like paragraph has 25 words, dialogue, punctuation and one intentional misspelling. It records initial checking including document installation, first finding notification (the first visible/cursor batch), RSS/CPU sampled during analysis, a single changed paragraph, 100 rapid key events spaced about 5 ms apart during a new checking pass, scrolling, popup shell and suggestion completion. Incremental time includes the debounce; after-dispatch measurements include event-loop sampling. This is one sample per size/mode, not a statistical performance guarantee. Matrix idle sampling pumps events at 10 ms intervals for two seconds and therefore has instrumentation CPU overhead; use the native five-second measurements for idle comparisons.

Timing includes GUI event processing and painting, not physical keyboard-to-photon or compositor frame timing. RSS includes shared libraries. CPU percentages use 100% for one logical CPU. First findings and full checking depend on error density, paragraph structure, dictionary edition, caches, system load and scheduler behavior. Disabled rows measure document installation rather than spelling analysis. Raw matrix results: `artifacts/performance-spelling.json`.

Performance investigation removed redundant per-block repainting of paragraphs without diagnostics and merged initial fence/index traversal. Early native loading was approximately 634 ms; it fell substantially after that change. Intermediate output is retained as `artifacts/performance-stage2-before-final-optimization.json`. One intermediate asynchronous file-load sample took 3.45 seconds; Stage 1 also reported sporadic worker-completion delays. Final results below include every final sample rather than discarding outliers.

## Final measurements

Native Wayland, three runs on the same i5 host as Stage 1:

| Measurement | Stage 1 | Stage 2 |
|---|---|---|
| External startup (ms) | 244.3–252.6 | 241.87–308.82 |
| Idle RSS (MiB) | 82.4–85.2 | 85.34–85.62 |
| Idle CPU (%) | 0.21–0.42 | 0.00 (below sample resolution) |
| 100K file installation (ms) | 109.9–137.1 | 182.93–201.99 |
| Typing median (ms) | 0.62–0.66 | 0.31–0.32 |
| Typing p95 (ms) | 1.12–1.46 | 0.50–0.61 |
| Scroll p95 (ms) | 3.22–3.80 | 1.04–1.14 |
| Single wrapped paragraph typing median (ms) | 170.5–173.2 | 149.22–154.25 |

The final isolated native runs show startup spanning the historical baseline, a modest RSS increase, and idle CPU below the process-clock sampling resolution. With 10,000 short paragraphs, document installation adds about 46–92 ms of block indexing/highlighter setup compared with the historical baseline; redundant repainting was removed, and no final multi-second completion outlier occurred. Typing/scrolling and single-paragraph timings were lower in this final run than in earlier native samples (earlier typing p95 was 1.50–1.94 ms and stress median 178–180 ms). This substantial run-to-run variation reflects desktop exposure/paint work, scheduler and host conditions: it is not evidence that spelling makes editing faster. The stress case remains slow and no hard latency guarantee is claimed. The controlled on/off fiction matrix below is the more useful measure of checking overhead.

Offscreen fiction matrix, spelling enabled:

| Words | Full check incl. load (ms) | First findings (ms) | Incremental incl. debounce / after dispatch (ms) | Typing p95 / p99 (ms) | Scroll p95 (ms) | Peak analysis RSS (MiB) | Analysis CPU (%) | Popup shell / suggestions (ms) |
|---|---|---|---|---|---|---|---|---|
| 1,000 | 63.3 | 51.4 | 322.6 / 1.91 | 3.40 / 6.74 | 1.22 | 83.3 | 110.6 | 2.88 / 38.9 |
| 10,000 | 240.4 | 74.2 | 293.3 / 1.85 | 5.09 / 10.15 | 2.31 | 84.1 | 87.4 | 2.38 / 39.4 |
| 50,000 | 1112.0 | 122.5 | 295.4 / 1.95 | 5.54 / 12.44 | 4.63 | 87.9 | 89.0 | 2.23 / 37.2 |
| 100,000 | 2573.0 | 200.6 | 317.5 / 1.84 | 5.69 / 11.62 | 4.14 | 92.5 | 88.6 | 3.19 / 40.4 |

The longer fiction paragraphs and active reanalysis make matrix typing timings different from the Stage 1 harness. During continuous edits, cancellation postpones completion until a pause; after settling, diagnostics match current text. First findings correspond to prioritized early paragraphs, not a compositor frame timestamp. Full checks returned exactly 40/400/2,000/4,000 intentional findings.

Spelling-disabled controls (same offscreen harness):

| Words | Load (ms) | Typing p95 / p99 (ms) | Analysis jobs while disabled |
|---|---|---|---|
| 1,000 | 11.7 | 4.19 / 10.69 | 0 |
| 10,000 | 39.5 | 4.68 / 6.68 | 0 |
| 50,000 | 75.7 | 5.06 / 11.54 | 0 |
| 100,000 | 118.5 | 3.41 / 8.81 | 0 |

A separate native-adapter microbenchmark recorded 16.13 ms to load en_US, 16.63 ms for 10,000 first-pass dictionary lookups, and 98.62 ms for six uncached suggestion queries. All six common errors (`teh`, `recieve`, `mispelled`, `freind`, `wierd`, `definately`) had the intended correction ranked first. RSS rose 7.38 MiB across loading, the 10K-word Python input list and bounded caches combined; this is not an isolated native-engine memory measurement. Raw results are in `artifacts/dictionary-microbenchmark.json`; no alternative-engine benchmark or corpus-wide accuracy score is claimed.

## Limitations and manual verification

- Native Wayland startup and automated GUI interactions were exercised. Unattended programmatic QMenu launches can be refused by KWin without a current input serial/focus; popup timings use offscreen Qt. Physical click dismissal, theme/scaling and screen-edge behavior should also be checked interactively on the target desktop. No physical input-to-frame measurement is claimed.
- Extremely large **single wrapped paragraphs** still incur Qt layout/word-count costs and are one indivisible analysis snapshot. Background token cancellation is granular, but snapshot extraction/layout and UTF-16 map creation remain on the GUI thread. Use realistic paragraph boundaries; no hard worst-case latency guarantee is made.
- Tokenization intentionally uses conservative prose heuristics, not full Markdown parsing. Fenced code is tracked across paragraphs; edits in documents containing fences currently trigger a full background recheck to keep context correct. Very unusual Markdown/HTML, multilingual prose and unspaced languages can produce false positives.
- Dictionary editions differ. The installed dictionary rejects accented loanwords such as café/naïve/résumé; personal entries handle those without changing author text. Names, invented terms and unfamiliar acronyms are checked by default and can be added or ignored.
- Suggestions are lazy, capped at eight, and serialized with analysis. A running native suggestion cannot be cancelled; closing waits for it. No cloud/LLM fallback exists.
- Zero-length findings and multi-paragraph grammar are supported at the model/dispatch boundary; insertion markers and contextual grammar providers remain future work. Persistent dictionary files do not merge simultaneous edits from multiple application processes.

Manual smoke test:

1. Run `./launch.sh`, enter `“My freind Zorblax can’t recieve it,” she said. 😀` and pause briefly.
2. Click `freind`, inspect suggestions, accept `friend`, then Ctrl+Z/Ctrl+Shift+Z. Confirm only the chosen occurrence changes and undo remains normal.
3. Enter two copies of an invented word. Try Ignore Once, type before it, then Ignore All. New/Open should reset ignores. Add the word to the personal dictionary and restart; it should remain accepted.
4. Expand Spelling, open the manager, search/add/remove words and export/import a UTF-8 word list. Try a duplicate with different case and a Unicode name.
5. Toggle each spelling option, disable/re-enable Spelling, and verify the other five category switches retain their values.
6. Open a large manuscript, type/undo/delete/paste while checking runs, scroll, and verify findings settle on the current text. Check Escape, clicking outside, keyboard menu navigation and popup placement near screen edges.

Stage 2 is the stopping point. Stage 3 requires the user's explicit approval.
