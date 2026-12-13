# Blue_Book — Stage 1 verification report

Stage 1 is implemented. Stage 2 has not been started. The engine returns an empty findings list for every string input, with no spelling, grammar, punctuation, style, AI or Markdown rendering features active.

## Delivered

- Native PySide6 QPlainTextEdit desktop application named Blue_Book, with File/Edit/View menus and standard shortcuts.
- New, Open, Save and Save As for UTF-8 TXT/Markdown; plain text only. Atomic saves, BOM retention, mixed LF/CRLF/CR retention, Unicode-safe raw snapshots and line-ending metadata that follows undo/redo.
- Undo/redo, clipboard operations, word wrap, adjustable font size, modified indication and Save/Discard/Cancel protection.
- Six compact, independently enabled categories, semantic icons, native checkbox switches and expandable future-rule placeholders.
- Efficient status updates for word count, Unicode line/column and enabled categories. Word counts scan affected paragraphs rather than the entire manuscript on each key.
- Native QSettings persistence for categories, geometry, sidebar visibility, font size and word wrapping, with a reserved group for individual rule settings.
- Separate standard-library-only `blue_book_engine` package, rule metadata/protocol, finding/configuration records and explicit Python ↔ Qt Unicode offset helpers.
- Worker-based file I/O with explicit GUI-thread completion slot. No checking loop, timer, idle analysis or model load.
- Local virtual environment, pinned dependency files, launch script, optional installed and validated KDE desktop launcher, API documentation, manuscript generator and reproducible benchmark.

## Verification

37 automated tests pass on the native Wayland platform and all 37 also pass using `QT_QPA_PLATFORM=offscreen`. Coverage includes startup, file round trips, Unicode/BOM/mixed endings, malformed UTF-8, atomic-write failure safety, unsaved-work decisions, cancelled Save As, failed opens/saves, category independence, expansion/collapse, settings restoration, word counting, randomized edits, mixed-ending undo/redo, shortcuts, GUI-thread callbacks, a 100,000-word document, engine contracts, offsets and absence of GUI imports from the engine.

The final native test run took 1.05 seconds; the offscreen run took 0.58 seconds. `compileall` completed successfully, `uv pip check` found no dependency conflicts, and `desktop-file-validate` accepted the installed launcher. `./launch.sh artifacts/100000-word-manuscript.txt` remained running without errors until the intentional three-second smoke-test timeout.

The real GUI was launched and visually inspected under Fedora 44 / KDE Plasma / KWin Wayland. The screenshot is `artifacts/Blue_Book-wayland.png`. No graphical-session substitution was needed. The compositor owns window placement on Wayland; geometry is saved/restored through Qt, subject to screen and compositor limits.

## Measurement environment and method

The available host is **Intel Core i5-8350U, 8 logical CPUs, 15.45 GiB RAM**, Fedora 44, Linux 7.3.6, KDE Plasma Wayland, Python 3.11.18 and Qt/PySide6 6.12.1.

`tools/benchmark.py` launches three fresh GUI processes with isolated settings. Startup runs from parent process launch until the child creates/shows the window and processes events; it includes Python, benchmark instrumentation imports and the initial GUI event processing, not physical compositor frame delivery. Idle samples last approximately five seconds after a settling interval. CPU percentage is process CPU time divided by wall time, with 100% representing one logical CPU. RSS includes shared Qt libraries; USS is also recorded in the raw data.

The generated manuscript is 610,000 UTF-8 bytes, 100,000 words and 10,000 text lines. Loading includes worker read/decode, queued completion, Qt document installation and initial word-count indexing. There are 90 synthetic typing samples across the beginning/middle/end, 30 undo/redo pairs, and 60 scrollbar positions per process. Timing includes event processing and widget paint work, not physical keyboard-to-display latency. These are local cache-warm runs, not a controlled cold-disk benchmark.

Final three runs (ranges across runs):

| Measurement | Observed |
|---|---|
| External startup | 244.3–252.6 ms |
| Idle RSS | 82.4–85.2 MiB |
| Idle USS | 55.0–57.9 MiB |
| Idle CPU (one-core scale) | 0.21–0.42% |
| 100,000-word file loading | 109.9–137.1 ms |
| Loaded document RSS | 91.7–94.5 MiB |
| Typing median / per-run p95 | 0.62–0.66 / 1.12–1.46 ms |
| Undo + redo median / per-run p95 | 2.10–2.33 / 2.22–3.22 ms |
| Scroll median / per-run p95 | 2.80–3.07 / 3.22–3.80 ms |
| Single-paragraph stress typing median | 170.5–173.2 ms |
| Peak RSS including stress case | 113.8–114.8 MiB |

Raw final measurements, including every run and CPU details, are retained in [performance.json](performance.json) and `artifacts/performance.json`. No delayed file completions occurred in these three final runs.

## Limits and remaining verification

- A pathological 100,000-word *single wrapped paragraph* incurs substantial native text layout and paragraph recount work per edit (see stress measurement above). Ordinary manuscripts with paragraph boundaries are responsive. Hard guarantees for every possible paragraph size are not established.
- Qt document installation, extracting a save snapshot, layout and paragraph-count updates necessarily run on the GUI thread. Disk access and encoding/decoding run off it. Extremely large documents or single paragraphs can therefore cause transient pauses. The editor is temporarily read-only while an open/save job is pending.
- The rule controls are category switches and expansion placeholders only. No findings, underlines, click explanations, corrections, live debouncing, incremental sentence checking, cancellation machinery or AI providers are implemented. Their future integration boundaries are documented in `engine-api.md`.
- The word count uses Unicode letter/digit token runs, not linguistic segmentation. Spacing conventions and combining-mark sequences can differ from word counts in other editors.
- UTF-8 is the supported file encoding. Atomic replacement preserves normal permissions but not extended attributes/ACLs or hard-link identity. External-change/conflict detection and crash recovery are outside Stage 1.
- Qt geometry is tested across window instances, but compositor-controlled absolute placement cannot be guaranteed under Wayland. This machine's active desktop theme was checked; exhaustive theme, display-scaling, accessibility and compositor testing remains future work.
- Early benchmark iterations showed sporadic file-completion delays, including one 15-second outlier. Completion was moved from an anonymous Python callback to an explicit QObject slot before the final measurements. Earlier results are retained in `artifacts/performance-before-slot.json` and `artifacts/performance-concurrent.json`; the final measurements are reported above. Three final runs cannot establish a long-duration reliability guarantee.

## Launch

```bash
cd /home/cport/Git/Blue_Book
./launch.sh
```

The local virtual environment is ready. Setup, settings, testing and launcher instructions are in `README.md`. Stop at Stage 1; further development requires explicit approval.
