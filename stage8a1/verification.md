# Verification and reproduction

The starting revision was `a9c1673cc627061c514a5c778f03cc4763e8d78a` plus uncommitted Stage 8A changes. [The baseline manifest](bb-source) records actual source bytes. The workspace was synchronized as `c4d0fd099637f17cf0c8a4ee5f72753750a4fc94` during the interruption. The final [production manifest](final-source) identifies the tested files. The reverse of [review.patch](review.patch) reconstructs the engine used on E first. Reversing [engine.patch](engine.patch) after that recovers the Stage 8A engine. The replay script checks every recovered engine hash before use. The [baseline script](baseline.sh) also reverses [desktop.patch](desktop.patch) and checks the complete production tree. This reconstructed tree matched the baseline manifest byte for byte. The archived results for A–D were read directly, including their original profile and scoring semantics. Recomputed hits and totals match Stage 8A. No Stage 7A model was run.

## Regression and controls

|Probe|Result|
|---|---|
|Unmodified offscreen suite|[551 passed](bb-base.log)|
|Final offscreen|[650 passed](offscreen.log)|
|Final Wayland|[646 passed, four skipped](wayland.log)|
|Rule-level controls|[120 positive and negative pairs](replay/controls.json)|
|Editor restart and mechanical corrections|[120 switches across three processes, 3,279 distinct edits](replay/verification.json)|

The first full runs of the changed engine failed an existing category-independence test. An enabled custom replacement had become visible to spelling when its parent Style category was disabled. The fix reinstates that gate in the shared preferred-word lookup. The test and all previous assertions were retained. Two newly authored probes were also corrected before the final runs. The command after an opening condition needs a comma while the verb stays unchanged. A valid compound can be accepted by Hunspell component by component even when the custom rule is off. Those tests now check the intended comma edit and conditional suggestion ranking explicitly.

[Rule switching](../tests/test_stage8a.py) exercises each switch on, off, on, category off and back on, with settings reread. [Migration](../tests/test_fiction_gui.py) covers old grammar keys, custom import/export, profile settings, overrides and renamed documents. [Stage 6C](../tests/test_stage6c.py) checks stale work, repeated document edits, custom configuration and shared ownership. [Stage 8A.1](../tests/test_stage8a1.py) checks exact replacements, rescan, presentation parity, active dictionary choices, offsets and independent nearby alerts. Settings schemas, document format, dependencies, model and parser caches remain unchanged. The production diff adds no Qt imports to the engine and no generative runtime, network service or inference dependency. A fresh process called the public checker on the singular Each example, detected agreement and verified that neither PySide nor PyQt had been imported. All working vocabularies use the existing local APIs.

## Frozen suites

The six legacy JSON outputs compare equal as parsed JSON with the saved Stage 8A records. The [replays](replay/frozen/records/) used an isolated output directory.

|Evaluator|Stage 8A → 8A.1 TP/FP/FN|Limit|
|---|---|---|
|Commas|26/1/2 → 26/1/2|75 sentences|
|Punctuation|28/4/3 → 28/4/3|83 cases|
|Grammar|448/5/36 → 448/5/36|1,134 correlated cases, definite subset 398/0/31|
|Fiction|144/0/0 → 144/0/0|Profile-specific dialogue, style and custom labels|
|Natural fiction|0/0/0 → 0/0/0|25,061 words, negative only, historical evaluator configuration|
|Stage 6B|7/0/0 → 7/0/0|Includes 60 historical negatives|
|Stage 7A authored|29/20/23 → [30/20/22](replay/archive.json)|137 rows, old scorer excludes spelling|

All [505 Stage 7A items](replay/frozen/baseline.jsonl) ran through the reusable provider pipeline with the original profiles. The previous 11 of 13 special recoveries remain. The extra agreement hit was original-004, a counted plural separated from was. One as-led boundary appeared on published-11-52. Three spurious insertions immediately after a reopened quotation disappeared from published-1342-1743, -2431 and -2226. No other rule and start-position differences were found on those 505 inputs. The old AI research remains archived.

## Protocol

A–D use the [prior public scoring contract](../stage8a/score.py) and frozen results. For E and F, identical UTF-8 source records were run through both engine versions. Three built-in profiles were applied to each passage. Review labels identify a rule and the original code-point interval. Empty intervals mark punctuation insertions. A hit requires a compatible overlap and matching rule. A label is consumed once. The original duplicate policy can affect ownership. Style preferences other than duplication and editorial dialogue advice stay outside objective counts. E first is saved before the post-review safeguards. Further E results are development replays.

- E has 150 original scenes and 350 short paragraphs from [A Tale of Two Cities](https://www.gutenberg.org/ebooks/98), [Pride and Prejudice](https://www.gutenberg.org/ebooks/1342) and [The Wonderful Wizard of Oz](https://www.gutenberg.org/ebooks/55). The linked editions are marked public domain in the USA. The [freeze script](freeze.py) sampled locally downloaded plain text, normalized whitespace, retained 205 presumed-clean paragraphs and seeded 145 changes. Original prose uses explicit inline annotations in [scenes.txt](scenes.txt). There are 237 labels and 264 unlabelled passages. The independent text check found older source overlap, detailed in [accuracy.md](accuracy.md). No labels or primary denominators were changed.
- F adds 120 [newly authored passages](confirmation.txt), including 63 without labels, 58 locations and a multiple-error example. Its [freeze](confirmation.sha256) followed the E safety review and preceded any scoring of F. F is a confirmation set for the final engine. There was no further tuning. The samples share error types, target words and fiction settings. The writer knew the project's objectives. Neither this set nor E received independent human annotation. A deliberate mismatch in dialogue may be protected by a profile. Automated source mutations can be ambiguous, especially with historical constructions, and clean passages can contain errors.
- The [ranking benchmark](spelling.md) has its own independent split by misspelling. Its controlled terms and mutation distribution differ from the prose sets. Results are descriptive. There is no claim of a universal rate across authors.

## Reproduction

Run from the repository root with the existing virtual environment, Linux Qt plugins, local model and Hunspell files. Use a disposable working copy to preserve reports, timing outputs and original logs. The primary E first outputs are protected. A fresh output directory reconstructs both engines. No manuscript, download or external inference is needed to replay the frozen text.

```bash
set -eu
py=.venv/bin/python
sha256sum -c stage8a/*.sha256 stage8a1/{v1,confirmation}.sha256 stage8a1/final-source
bash stage8a1/baseline.sh
bash stage8a1/tests.sh
bash stage8a1/replay.sh
bash stage8a1/confirm.sh
sha256sum -c stage8a1/{first,confirmation-results}.sha256
bash stage8a1/verify.sh
export PYTHONPATH=.:tests
"$py" stage8a1/inventory.py
"$py" stage8a1/quality.py
"$py" stage8a1/report.py
bash stage8a1/spelling.sh
"$py" stage8a1/spelling_report.py
bash stage8a1/bench.sh
bash stage8a1/recheck.sh
bash stage8a1/final_profiles.sh
bash stage8a1/probe.sh
"$py" stage8a1/performance.py
"$py" stage8a1/check.py
```

The baseline command includes a fresh repeated-text timing. Use `bash stage8a1/baseline.sh --check` to verify reconstruction alone. The benchmark uses Wayland. Run its children serially. For a fresh reconstruction of protected outputs use an empty stage8a1/replay directory in the disposable copy. The saved files are the authority for first exposure. Rerunning a build against the same input is replication. Production code does not import the evaluation package. The spelling script uses a temporary adapter without the existing spacing special case for the native comparison.
