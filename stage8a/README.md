# Stage 8A · Deterministic accuracy refinement

December 18, 2026. This is an engineering and editorial evaluation of a local editor. Stage 8B has not started. Keep packaging on hold pending the accuracy and usability issues below.

## Open the example

[Original UTF-8 passage](original.txt) · [Reference edit](corrected.txt) · [Line-by-line diagnostic](diagnostic.md) · [Pre-development annotations](expected.psv) · [Before](before-fixture.jsonl) · [After](after-fixture.jsonl)

This is a development fixture. The annotation unit is a location, including a combined tag repair as one location. A detection can have an unsafe proposal. Optional serial commas, short openers, voice choices, repeated emphasis and author preferences are outside the 33 definite and eight probable labels.

|Configuration|Definite before → after|Probable before → after|Unmatched objective alerts|First edits differing from reference|
|---|---:|---:|---:|---:|
|General Fiction|8 → 28|2 → 3|2 → 1|2 → 0|
|Strict Copy Editing|9 → 29|2 → 3|2 → 1|2 → 0|
|Custom Author Profile|8 → 28|2 → 3|2 → 1|2 → 0|
|All switches plus optional reviews|9 → 33|3 → 6|2 → 1|2 → 0|

- The built-ins protect spoken grammar. They leave four labelled dialogue errors alone. Strict also checks accidental word duplication. Only the all-switch diagnostic opts into uncertain grammar in speech. “Crem” is the remaining unmatched spelling alert with an empty dictionary. The personal vocabulary test covers Crem, Tray RB, Fem and fab-all.
- The engine still misses the long clause after “slides open” and the supplement after “come on”. The parser treats both “slides” and “steps” as nouns in that sentence. The edit assumes the woman enters independently. The walker in the dangling opening is unidentified. The reference preserves that unresolved line, the intentional fragment and the colloquial conditional. It assumes present “we're” and formal singular “neither”.
- The Custom profile adds eight filter observations, three passive readings, two filler alerts, one fragment and five Fem suggestions, plus tag and action-beat preferences. No replacement actor is supplied. The earlier event “gave” does not require a present-tense rewrite. Tense checking covers local coordination only. The all-switch setup includes opposed contraction conventions and is unsuitable as a working house style.

## Working rules and limits

[Execution inventory](rules.md) · [Reference coverage](coverage.md) · [Source destinations](links.json) · [API and configuration](../docs/engine-api.md) · [Regression probes](../tests/test_stage8a.py)

|Spelling|Commas|Punctuation|Grammar|Dialogue|Style|Total|
|---:|---:|---:|---:|---:|---:|---:|
|1|21|28|33|12|25|120|

Ten rules became executable, including two previously deferred comma entries. Another **32 existing rules** received direct changes to detection, correction, explanation or controls. Eight identifiers are new. The other 15 deferred catalog entries remain outside the executable count. The inventory distinguishes directly refined paths, other registered IDs and entries with no measured true positive. It lists raw execution frequencies separately for General, Strict and Custom. A short scope description accompanies every trigger and negative control. A successful probe demonstrates one supported construction. It cannot establish coverage of all variants.

Changes include distinguishing finite clauses from shared predicates, recovering bounded lists and appositives, agreement across modifiers, inversion and coordinated verbs, context-sensitive word choices, direct questions and attribution, punctuation within compounds, repeated spaces, and several style patterns. The checker uses the original offsets. Four concurrent errors in the robot sentence are visible without a speculative second grammar pass. Existing bounded comma verification remains in place. A separate [second-pass experiment](secondary.json) tested 12 development sentences with a single temporary apostrophe deletion. It mapped offsets back to the untouched text and compared splice and agreement findings. Adding a pass gained zero true and zero false alerts, with median extra cost 4.11 ms versus 4.15 ms for the primary analyzers using a warm parser and cleared parse cache. This narrow result gave no reason to adopt it. No AI runtime, Qt dependency in the engine, new model or remote service was added.

Broad coordinate-adjective inference, unmarked restrictive versus supplementary clauses, general parenthetical pairs, scope of negation with “because”, contrast and ambiguous possession remain open. Lexical coverage, title and geographic boundaries, clause attachment, nested quotation ownership and long-range agreement need more work. Speaker identity, intended actor, changes of tense, deliberate dialect, degree of certainty and ellipsis can require author judgment. Unknown terminology needs the active dictionary. See the [comma principles](https://www.grammarbook.com/punctuation/commas.asp) and [agreement principles](https://www.grammarbook.com/grammar/subjectVerbAgree.asp) mapped in the coverage review.

## Prior evaluations

[Stage 7A case review](research.md) · [Historical scoring](before-stage7.json) · [New scoring](after-stage7.json) · [505 deterministic records](frozen/baseline.jsonl) · [Legacy evaluator records](frozen/records/)

The engine recovered **11 of 13** additional T5 locations, including an explanation-only affect/effect review. The noun-led fused boundary and an elliptical predicate remain open. Replacing a location with “Aside from” in the archived inversion changed meaning. The report records all 15 extra false alarms, including repeated profile variants. Experimental artifacts and models remain separate. Evaluation reads saved outputs only.

On the 137 original Stage 7A rows, the historical scorer moved from 17/20/35 to 29/20/23 TP/FP/FN. This includes a twelfth recovery outside the 13. The scorer excludes spelling and includes editorial disagreements. Its zero accepted AI edits do not measure deterministic repair safety.

|Frozen evaluator|Prior TP/FP/FN|Current TP/FP/FN|Interpretation|
|---|---:|---:|---|
|Commas|26/1/2|26/1/2|h004–h006 changed from optional to probable, covering two splices and an opening phrase.|
|Punctuation|28/4/3|28/4/3|No changed predicted labels.|
|Grammar|448/10/36|448/5/36|One fewer case warning on each of five copies of the same dialect construction, g1053 through g1133 at intervals of 20. Definite grammar was 398/0/31.|
|Fiction|144/0/0|144/0/0|96 dialogue, 40 style and eight custom hits. No alerts on 240 negative rows.|
|Natural fiction|0/0/0|0/0/0|25,061 words presumed clean under that evaluator's settings. Recall undefined.|
|Stage 6B|7/0/0|7/0/0|Four dialogue and three style hits. No alerts on 60 historical negatives.|

These aggregates use the original evaluation scripts and archived Stage 6 results. Template repetition limits the evidence. No frozen labels were altered. See [Stage 6 closure](../docs/stage-6c-report.md) and [Stage 7A research](../docs/stage-7a-report.md) for historical scope.

## Evaluation design

[Accuracy tables](results.md) · [All changed locations](changes.jsonl) · [Fixture detail](diagnostic.json)

|Set|Passages|Without labels|Containing double quotes|Labels|Words|Source|
|---|---:|---:|---:|---:|---:|---|
|[A](holdout.jsonl)|520|321|13|201|9,253|40 originals and 480 excerpts|
|[B](reserve.jsonl)|500|219|116|281|9,863|Separate selections from the same books|
|[C](final.jsonl)|500|160|132|341|9,015|50 originals and 450 excerpts from three different books|
|[D](independent.jsonl)|500|261|85|241|4,318|Ten original fictional settings, 50 cases each|

A and B sample [The Time Machine](https://www.gutenberg.org/ebooks/35), [The Adventures of Sherlock Holmes](https://www.gutenberg.org/ebooks/1661) and [Frankenstein](https://www.gutenberg.org/ebooks/84). C samples [The War of the Worlds](https://www.gutenberg.org/ebooks/36), [Treasure Island](https://www.gutenberg.org/ebooks/120) and [The Secret Garden](https://www.gutenberg.org/ebooks/113). The source editions are public domain in the US. Text was extracted, whitespace normalized and selected errors seeded. Untouched prose is presumed acceptable, including historical and British forms. An American English dictionary without personal entries raises many false alarms.

The original cases and labels are agent-authored. No independent human editorial adjudication occurred. A–C were frozen sequentially before their respective first runs. Later replays include fixes prompted by those evaluations. D was written and frozen separately after A–C. Its first run exposed two regressions. The final replay includes their repairs. Its [annotated source](independent.txt) uses [original/replacement/rule] spans. It includes invented terms, multiple errors and intentional fragments. Cases share settings and some error types. They are short and were written with knowledge of the project. The results do not warrant generalization to whole manuscripts. Compare the sets separately.

## What improved

The **first** column in each evaluation compares unseen passages with the pre-change engine. Each first run is a different intermediate build. The **replay** uses the latest fixes on those same frozen labels. The replay is useful regression evidence and cannot provide an independent estimate for the final build.

|Set, Strict Copy Editing|Baseline TP/FP/FN|First TP/FP/FN|Replay TP/FP/FN|Replay precision / recall / F1|Replay FP per 1,000 words|
|---|---:|---:|---:|---:|---:|
|A|126/117/75|129/113/72|185/100/16|64.9% / 92.0% / 76.1%|10.81|
|B|164/108/117|189/100/92|189/91/92|67.5% / 67.3% / 67.4%|9.23|
|C|190/146/151|232/129/109|234/125/107|65.2% / 68.6% / 66.9%|13.87|
|D|107/8/134|147/6/94|150/4/91|97.4% / 62.2% / 75.9%|0.93|

The three profiles each produced the same objective FP counts in this table. General and Custom achieved 144/4/97 on D. Strict also caught six duplicate words. Other personal preferences remain outside these objective scores. Detailed profile, rule, category, spoken and narration results are in [A](accuracy.json), [B](reserve-scores.json), [C](final-scores.json) and [D](independent-scores.json).

On D, Strict precision rose from 93.0% to 96.1% on first inspection and recall rose from 44.4% to 61.0%. The replay gained 43 labelled locations over baseline, with no losses. Two losses on the first C run and two on the first D run were resolved. The final comparisons retain all baseline true positives on all four sets. Five new punctuation disagreements across B and C remain scored as false positives for each profile. Long clauses, rhetorical pauses and historical convention can admit different readings.

For definite grammar, first-run precision in A–D was 8/19, 80/81, 76/80 and 49/49 respectively. The last three sets met the 95% target. A was small and fell short. On D the replay found 50 of 115 grammar errors and 43 of 62 comma errors with no unmatched alerts in those categories. On C the replay found 39 of 57 comma locations with 19 unmatched alerts. The American dictionary contributed another 106 unmatched alerts there. Spelling, comma scope and agreement recall need further work before packaging. High observed precision in a narrow sample is insufficient to establish reliability on arbitrary fiction.

## Correction safety

[Exact-edit comparisons](repairs.md) · [Candidates requiring review](review.jsonl) · [Qt replay](verification.json)

- The Qt replay exercised 2,362 distinct paragraph, location, rule and correction combinations across the fixture and the four final samples, including alternative Hunspell suggestions. It checked the exact resulting text with an astral Unicode prefix, one undo, stale-generation rejection and redo. The regression suite also covers document replacement and multi-edit commands. This establishes mechanical reversibility in the tested cases. It cannot validate every future correction or every semantic choice.
- In D, the first Strict choice matched the exact reference for 97/107 baseline hits and 148/150 replay hits. The two remaining mismatches are dictionary choices. “peice” suggested “pace”, changing the intended noun, and “Wensday” suggested “Wens day”, with “Wednesday” lower in the list. In the four unmatched alerts, the top replacements would change three invented names and replace “your's” with “tour's”. The punctuation rule separately supplied “yours”. These six unsafe top choices were already present in the baseline. None is silently applied.
- The incorrect comma after “see” in D407 was the only D alert for the correct rule at a different position. The replay places it after the object. The first D run also proposed a semicolon before “I think” and a comma for “Is there …”. Both problems are resolved. The A–C review lists all first-choice disagreements and wrong-location candidates. Additional spelling alerts in those lists sometimes refer to other tokens. Semantic impact for all dictionary alternatives and unlabelled historical prose has not been independently adjudicated.

**Recommendation** — Continue deterministic use with author review. Keep Stage 8B on hold. Priorities are spelling suggestions for names and apostrophes, complex agreement, clause scope and a human-reviewed evaluation on modern fiction. None of these results authorizes automatic rewriting.

## Editor and controls

[Offscreen](gui-offscreen.json) · [Wayland](gui-wayland.json) · [Verification totals](verification.json) · [Baseline](baseline-tests.log) · [Final offscreen](final-offscreen.log) · [Final Wayland](final-wayland.log)

The pre-change workspace passed 462 tests, one above historical closure. Final results were **551 passed offscreen** and **547 passed, four skipped on Wayland**. The four skips require compositor popup behavior. Both dedicated GUI probes successfully clicked the first clause marker, checked its explanation, applied the repair, observed 31 remaining findings and undid it. Some unattended benchmark popups still failed to obtain a compositor grab. Physical input and every possible popup combination have not been verified.

|Profile|Raw engine findings|Visible on both platforms|
|---|---:|---:|
|General Fiction|33|32|
|Strict Copy Editing|36|35|
|Custom Author Profile|63|62|
|All|118|117|

Each visible set differed only by the duplicate tag repair at code points 486–487. The GUI gives Dialogue ownership. “Complete darkness.” now gets the selected style observation before an empty line. All marker anchors matched original substrings. The paste regression also exercises the live statistics panel, profile switching, ignore, disable, redo and unrelated findings after editing. The statistics panel counted 458 words in 30 nonempty paragraphs. The estimate of 50 sentences is heuristic.

All **120** registered IDs match sidebar controls. Each one was enabled, triggered with its required options, disabled and re-enabled. All [120 paired positive and negative provider controls](controls.json) passed. An unrelated rule continued to work. Switching off a category retained its child preferences. Three fresh offscreen application processes verified saved settings with all individual switches off and on. Spelling now has its own checkbox. User-defined editorial rules are separate from these counts. Visibility gates, dictionary entries and paragraph completion can prevent a checked rule from firing.

## Performance

[Measurements and raw samples](performance.md) · [Document replacement](stability.json)

The **final build** passed the full-rules targets on both 100,000-word manuscripts. These two serial processes each supplied 100 automated edits. The repeated sample included an isolated 53.95 ms event. Across all engineering runs the maximum sampled peak was 418.80 MiB and maximum pre-parser idle was 92.69 MiB.

|Final full rules|Worker / dock seconds|First visible ms|Incremental ms|Popup shell ms|p95 / p99 ms|Idle / peak MiB|
|---|---:|---:|---:|---:|---:|---:|
|[Repeated](postfix/all-repeated-1.json)|11.26 / 12.11|157.50|37.25|6.57|5.84 / 10.30|90.82 / 295.23|
|[Varied](postfix/all-unique-1.json)|50.87 / 53.87|1,272.17|14.28|5.30|6.07 / 6.65|90.70 / 417.75|

The earlier 100,000-word sweep covered the three profiles, all switches and six single categories on repeated and varied corpora. Some later runs overlapped regression suites and other benchmark jobs. With those included, pooled repeated full-rules p95 was **10.48 ms** and p99 was **17.15 ms**. This fails the p95 requirement. An isolated three-process retest measured 4.97/8.72 ms. The December 18 pre-repair serial full-rules verification measured **5.30/10.59 ms** on 300 repeated edits and **4.62/5.19 ms** on 100 varied edits. Individual events exceeded 20 ms. These are automated percentiles, with the statistics dock visible. This targeted verification did not repeat all 288 historical processes.

Across twelve document replacements with eight edits per profile rotation, retired block references cleared and the last three settled memory readings were within 0.13 MiB. The separate worker probe verified obsolete style work yielded.

## Reproduction

From the project root use the existing Fedora virtual environment, CPU spaCy parser and Hunspell en_US installation. The engine snapshot below is the pre-refinement production code. The workspace already had popup-preview changes in the GUI and an extra test at baseline. The historical first-run files are preserved intermediate outputs. These commands regenerate the two endpoints only. Run in a working copy to avoid replacing the saved verification outputs.

```bash
set -eu
sha256sum -c stage8a/*.sha256
py=.venv/bin/python
QT_QPA_PLATFORM=offscreen "$py" -m pytest -q
QT_QPA_PLATFORM=wayland "$py" -m pytest -q
old=$(mktemp -d)
git archive d1c9e53e77c187224eb4d4fbd46536190c7861f9 blue_book_engine | tar -x -C "$old"
for dataset in fixture holdout reserve final independent; do
    PYTHONPATH="$old" "$py" stage8a/run.py before "$dataset"
    PYTHONPATH=. "$py" stage8a/run.py after "$dataset"
done
export PYTHONPATH=.
"$py" stage8a/reference.py
"$py" stage8a/secondary.py
"$py" stage8a/score.py
"$py" stage8a/comparison.py
"$py" stage8a/repairs.py
bash stage8a/frozen.sh
"$py" stage8a/check_archive.py
cmp stage8a/archived-replay.jsonl stage8a/frozen/baseline.jsonl
"$py" stage8a/research.py
PYTHONPATH=.:tests "$py" stage8a/controls.py
PYTHONPATH=.:tests "$py" stage8a/inventory.py
QT_QPA_PLATFORM=offscreen "$py" stage8a/verify.py
QT_QPA_PLATFORM=offscreen "$py" stage8a/gui_probe.py
QT_QPA_PLATFORM=wayland "$py" stage8a/gui_probe.py
"$py" stage8a/check_report.py
```

The research comparison reads local archived files in artifacts/stage7a. It does not invoke inference. The six legacy evaluators write to an isolated folder. New set checksums cover the immutable JSONL, so neither Gutenberg downloads nor new annotations are needed to score them. The generator scripts refuse to overwrite frozen samples. The first three generators used local Gutenberg plain-text downloads named /tmp/wells and /tmp/book plus the book number. Set D uses only its annotated source.

Run timing commands separately on an idle Wayland session. The development and contention timings are historical observations. A rerun uses the current code and host load.

```bash
bash stage8a/bench.sh
bash stage8a/replay.sh
bash stage8a/acceptance.sh
bash stage8a/serial.sh
bash stage8a/confirm.sh
bash stage8a/postfix.sh
QT_QPA_PLATFORM=wayland .venv/bin/python tools/probe_stage6_stability.py > stage8a/stability.json
.venv/bin/python stage8a/performance.py
```
