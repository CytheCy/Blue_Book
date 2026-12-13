# Stage 6C target-platform verification

The development target is general-purpose Fedora Linux running KDE Plasma and Wayland. The HP EliteBook 830 G5 with a Core i5-8350U and 16 GB RAM provides the reference measurements. The HP reference matrix used Qt offscreen. To run the same workloads through native Wayland, use the following command from the repository root on a Fedora KDE Wayland desktop.

```sh
QT_QPA_PLATFORM=wayland .venv/bin/python tools/benchmark_stage6c.py --output artifacts/stage6c/matrix/local-wayland
```

The runner records the hostname, machine model, CPU, RAM, OS, Python, Qt package, parser versions, source hashes and actual Qt platform. It launches fresh processes serially using the same interpreter. It writes each successful repetition atomically under `artifacts/stage6c/matrix/local-wayland/`, alongside `identity.json`, individual edit events, targeted probes, `summary.json` and `summary.md`. Repeating the command resumes that host and build. Allow the benchmark to run without a simultaneous test suite. There is no package installation step.

## Engineering acceptance

For ordinary 100,000-word deterministic analysis, peak process-tree RSS is preferably below 450 MiB and must be at most 512 MiB. Idle process-tree RSS before parser initialization must stay below 100 MiB. Automated typing during analysis must stay below 10 ms at p95 and 20 ms at p99, pooling the individual events within each corpus/configuration cell. Future optional AI inference has a separate memory budget.

Repeated editing, document replacement and profile changes must reach stable memory usage and release retired document data. To exercise these operations in one editor process, run `QT_QPA_PLATFORM=offscreen .venv/bin/python tools/probe_stage6_stability.py`. The probe reports settled process-tree RSS and checks weak references to the retired paragraph statistics after each replacement.

## Reading the measurements

Each GUI process creates an isolated settings file and personal dictionary. A 1K, 10K, 50K or 100K manuscript uses a whole number of 25-word paragraphs. The repeated corpus uses the 6B passage, including its deliberate spelling error. The varied corpus cycles four different sentence structures and changes a number in every paragraph. The file prefix `unique` denotes this varied corpus.

The single-category modes use their category defaults. Style-only enables its catalog rules and observations. Objective mode uses Spelling, Commas, Punctuation, Grammar and Dialogue with their defaults. Full mode enables all six categories, catalog switches, optional punctuation, optional/probable grammar and dialogue review. The three named profiles use their built-in configuration. The raw `config` object records applicability gates and `enabled_rules` records catalog switches. Some conventions depend on mutually exclusive options.

Startup is measured from application construction through an event-loop turn. Each process samples idle CPU and pre-model process-tree RSS over two seconds. Local analysis ends when both paragraph controllers settle. End-to-end analysis also waits for the document service to accept the current text and for statistics delivery to the visible dock. Parser initialization is available only when the model loads. Each process dispatches 100 individual keystrokes during a fresh analysis pass and 60 scroll changes. The current runner takes scheduled process-tree RSS samples between timed keystrokes. The reference runner could also take a sample inside event processing. Popup timings require a finding. Profile-switch measurements use the 1K profile cells. Peak memory sums sampled RSS for the process and its children, including shared pages counted by multiple processes. Automation measures input dispatch and event processing. Physical input-to-display latency requires the manual session below.

## Physical KDE checklist

All items await a person at the keyboard. Record host, theme, display scale and input device with the observations.

- Use Tab, Shift+Tab, arrows, Enter and Escape to reach the sidebar, rule controls, occurrence actions and editor. Check where focus returns.
- In light and dark themes, inspect each category underline and two overlapping findings at normal text size and at increased display scale.
- Open a finding near each screen edge. Check menu placement, readability and dismissal after moving the caret.
- Navigate to the last related occurrence after inserting an emoji and a new paragraph before the cluster. Check the selected word, then edit again with the menu open.
- Approve one zero-length insertion and one multi-edit proposal. Check the preview, corrected text, and that one Undo restores each original.
- Type in a visible paragraph while a large paste is being analyzed. Check caret movement, keyboard responsiveness, spelling feedback and the final text.
