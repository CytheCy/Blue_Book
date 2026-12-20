# Blue_Book

Stage 5 of a lightweight, standalone fiction spelling and grammar checker for Fedora KDE. Local spelling, 18 conservative comma patterns, 27 punctuation patterns, and 27 core grammar patterns run in background workers. Rules have independent persistent switches, educational explanations, verified references and explicit undoable corrections. The full Dialogue and Style categories remain reserved for later stages.

See the [manual-testing fix and current coverage](docs/comma-checker-fix.md), [Stage 3 implementation report](docs/stage-3-report.md) and [comma rule reference](docs/comma-rules.md) for measured accuracy, performance, defaults and deferred coverage. This checker does not claim complete Blue Book coverage.

## Launch

The project-local `.venv` is already installed in this workspace:

```bash
cd /home/cport/Git/Blue_Book
./launch.sh
# Optionally open a manuscript:
./launch.sh artifacts/100000-word-manuscript.txt
```

Install the native offline spelling runtime and dictionary on Fedora:

```bash
sudo dnf install hunspell hunspell-en-US
```

The default dictionary is `/usr/share/hunspell/en_US.{aff,dic}`. Set `BLUE_BOOK_DICTIONARY_DIR` to a directory containing those two files to select another installation. Missing dependencies produce an editor status message; editing remains available. No new Python dependency is required for spelling: a standard-library ctypes adapter calls the native library. Python dependencies stay in `.venv`.

On a fresh checkout, use Python 3.11 or newer:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install --no-deps -e .
./launch.sh
```

If using uv, `uv venv .venv` and `uv pip install --python .venv/bin/python -r requirements.txt` are equivalent. This workspace's uv selected Python 3.11.18; the system Python was not modified. The GUI uses PySide6 Essentials (QtCore, QtGui, QtWidgets and other base Qt modules), with no WebEngine dependency. Comma parsing adds CPU-only spaCy and its small English model.

The optional KDE application launcher can be installed or refreshed with:

```bash
.venv/bin/python tools/install_launcher.py
```

It writes `Blue_Book.desktop` into the user's applications directory, with paths to this checkout. It has been installed for this workspace and validated. Rerun after moving the project. It does not change default file associations.

## Editing

Use File → New/Open/Save/Save As and normal desktop shortcuts. TXT and Markdown are plain text. Undo, redo, cut, copy, paste and select all use native Qt behavior. View controls sidebar visibility, word wrapping and font size (8–48 points). Ctrl++ / Ctrl+- change font size. An asterisk indicates unsaved changes; New, Open and Quit offer Save/Discard/Cancel.

Expand Spelling for functional ordinary/capitalized/number-containing/hyphenated word switches, a debounce delay and the personal dictionary manager. Defaults check ordinary, capitalized and hyphenated words; number-containing words are skipped. The six independent category switches and editor preferences persist. Expand Commas for grouped independent rules, fiction policies and serial conventions. The other four categories retain their future-rule placeholders.

Misspellings receive red wavy underlines after a typing pause. Click one for suggestions, Ignore Once, Ignore All or Add to Personal Dictionary. Choose a suggestion to replace that occurrence; Ctrl+Z undoes it. Escape or an outside click closes the menu. Ignore Once follows an unchanged occurrence through nearby edits; Ignore All lasts until New/Open. Personal words persist across launches, match without case, and can be searched, added, removed, imported and exported in the manager. Author text is never normalized or automatically corrected.

Word counts treat Unicode letter/digit runs as words, including internal straight/curly apostrophes and hyphens. Emoji and standalone punctuation do not count. This is a token count, not language-specific segmentation; unspaced CJK text counts as one run. Line and column are one-based; columns count Unicode code points and a tab counts as one character.

## Files and settings

Files must be UTF-8, with or without a BOM. Invalid UTF-8 produces an error without replacing the current document. LF, CRLF, CR and mixed line endings are retained per boundary, including final newlines. Existing paragraph separators (U+2029), nonbreaking spaces, combining characters and emoji survive round trips. New paragraph boundaries use the most common loaded ending (first encountered on ties), or LF for new files. Removed boundaries disappear; undo/redo restores their original ending metadata. U+2028 remains a Unicode line separator.

File reads, UTF-8 decoding/encoding and atomic writes run in a worker. The editor is briefly read-only during a file operation to keep the snapshot and unsaved-work decisions consistent. Failures leave the buffer available and modified. Existing file permissions are preserved. Atomic saves replace the target inode; extended attributes, ACLs, hard-link identity and external file-change detection are not supported in this stage.

Native `QSettings("Blue_Book", "Blue_Book")` stores category switches, window geometry, sidebar visibility, font size and wrapping (normally `~/.config/Blue_Book/Blue_Book.conf`). Stable rule overrides and comma policies use separate settings groups. Geometry restoration follows Qt and compositor constraints; Wayland controls window placement. No system Python packages or existing writing application files are modified.

## Architecture

- `blue_book_engine/`: Qt-independent API, findings, tokenization, Hunspell adapter, personal dictionary, versioned rule catalog, configuration, parser abstraction, comma detection and structured corrections.
- `blue_book/gui/editor.py`: QPlainTextEdit, paragraph-local word counts, lossless text snapshots and line-ending metadata.
- `blue_book/gui/sidebar.py`: independent category controls, spelling options, grouped comma controls and future-rule placeholders.
- `blue_book/gui/window.py`: native menus, status, document lifecycle and async file-operation coordination.
- `blue_book/gui/workers.py`: short-lived file jobs on a single-worker QThreadPool; no polling.
- `blue_book/gui/checking.py`: debounced incremental snapshots, independent spelling/grammar scheduling, lazy parser process, cancellation, native decorations, hit testing and correction menus.
- `blue_book/gui/personal.py`: searchable personal dictionary manager.
- `blue_book/files.py`: widget-independent UTF-8 and atomic file operations.
- `blue_book/settings.py`: native settings and engine configuration projection.
- `tests/`: engine, files and pytest-qt integration tests.
- `tools/`: benchmark, manuscript generator and desktop launcher installer.

See the [engine integration API](docs/engine-api.md), [Stage 2 implementation and measurement report](docs/stage-2-report.md), and historical [Stage 1 report](docs/stage-1-report.md).

## Verification

```bash
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
# Headless alternative:
QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest -q
# Generate a retained manual test manuscript:
.venv/bin/python tools/generate_manuscript.py
# Three real GUI performance runs, about 30 seconds total:
.venv/bin/python tools/benchmark.py
```

Stage 2 measurements: `.venv/bin/python tools/benchmark.py` writes `artifacts/performance-stage2-comparable.json`. Run `QT_QPA_PLATFORM=offscreen .venv/bin/python tools/benchmark_spelling.py` for the four-size fiction manuscript matrix, saved in `artifacts/performance-spelling.json`. Historical Stage 1 data is retained separately. These benchmarks use isolated temporary settings and generated manuscripts. Stage 4 adds no generative AI, cloud services, GPU or NPU processing.

For a fresh environment, install requirements.txt into the project virtual environment (or use uv pip install --python .venv/bin/python -r requirements.txt). This installs spaCy 3.8.18 and the 3.8.0 English small model. After installation no network is needed for checking. The model download is approximately 12.2 MiB (about 15 MiB installed); spaCy's dependency stack is larger.

Expand Commas to select rules and narration/dialogue policies. Optional suggestions default off; serial commas default to accepting either convention. To see serial convention suggestions, enable optional suggestions as well as selecting a convention.

Run tools/evaluate_commas.py for the frozen corpus report. Run tools/benchmark_commas.py with offscreen Qt for the four-mode matrix, tools/benchmark_parser.py for uncached parser throughput and tools/benchmark_stage3.py for native comparable measurements. Run performance tools separately to reduce measurement contention.

## Stage 4 — conservative punctuation checking

The Punctuation sidebar now has independently persistent rules in twelve collapsed
subgroups, category controls, narration/dialogue filters, optional suggestions, and
em dash/ellipsis convention settings. Punctuation findings use dash-dot marks;
click one for its explanation, verified source and explicit correction action.
Corrections remain undoable and stale edits are rejected. Runtime analysis is local
and offline; no new dependencies or model were added.

There are 27 restricted pattern implementations (16 enabled by default), with
additional semantic and lexical rules explicitly deferred. This is conservative
coverage, not exhaustive punctuation correction. Missing sentence punctuation and
unclosed opening quotes require completion evidence and are optional; unfinished
fiction, ellipses and interrupted dialogue remain quiet by default.

See [punctuation rules](docs/punctuation-rules.md), [architecture and coordination](docs/stage-4-architecture.md),
[engine API](docs/engine-api.md) and [Stage 4 verification report](docs/stage-4-report.md)
for defaults, actual accuracy, measurements and known limitations. Stage 5 extends this infrastructure as described below.

Stage 5 adds conservative offline **Grammar** controls with 27 independently
configurable patterns: agreement, auxiliary forms, case, local reflexives,
who/whomever, comparisons, a/an, demonstratives, selected word confusions,
parallelism, optional negation/fragments, and restricted fused clauses. Grammar
uses green dashed underlines and the existing explicit-approval correction popup.
Expand Grammar and its subgroups to change persistent rule switches. Dialogue and
optional reviews are off by default. Present-tense fiction is fully accepted;
the narration preference does not enforce tense consistency.

See [core grammar rules](docs/core-grammar-rules.md),
[source coverage](docs/grammar-source-inventory.md),
[engine API](docs/engine-api.md), and [Stage 5 report](docs/stage-5-report.md)
for restricted coverage, measured accuracy and platform/performance limitations.

## Stage 6 fiction development

Dialogue and Style now have independent subgroup switches, classified explanations, optional editorial patterns, custom declarative vocabulary/rules, and explicit profiles. Open **Editorial → Rules and profiles**, **Document preferences**, or **Document statistics**. The Custom Author Profile is opt-in. All analysis remains local and offline with the existing dependencies.

References: [Dialogue](docs/dialogue-rules.md), [Style](docs/style-rules.md), [custom rules and dictionaries](docs/custom-editorial-rules.md), [profiles/document settings](docs/editorial-profiles.md), [statistics](docs/document-statistics.md), [engine API](docs/fiction-engine.md), [source inventory](docs/fiction-source-inventory.md), and [Stage 6 validation report](docs/stage-6-report.md). These additions have restricted coverage; the report distinguishes delivered functionality from unfinished requirements. Stage 7 has not begun.

Stage 6 deterministic engineering is closed. Stage 7 awaits explicit authorization. Physical KDE interaction and independent editorial review remain open. [Closure report](docs/stage-6c-report.md) · [Acceptance checklist](docs/stage-6b-checklist.md#final-engineering-acceptance)

## Stage 8A deterministic refinement

Open the [Stage 8A report](stage8a/README.md) for results, limitations, reproduction commands and links to the [original passage](stage8a/original.txt), [reference edit](stage8a/corrected.txt), [diagnostic comparison](stage8a/diagnostic.md) and [rule inventory](stage8a/rules.md). The production engine remains local and GUI-independent.

## Stage 8A.1 targeted accuracy improvements

The [completion report](stage8a1/README.md) links to the [91-case inventory](stage8a1/misses.jsonl), [accuracy evaluation](stage8a1/accuracy.md), [correction review](stage8a1/editorial-audit.md), [spelling benchmark](stage8a1/spelling.md) and [reproduction guide](stage8a1/verification.md).
