# Stage 8A.1 · Targeted accuracy improvements

December 19, 2026. Production remains local, deterministic and Qt-independent. No new service, model, frequency table or runtime dependency was added. Stages 7B and 7C are deferred. Stage 8B has not started.

## What changed

The engine now follows the finite auxiliary through more subject modifiers and relative clauses, handles selected inverted and quantified subjects, and recognizes more verb forms, articles, comparisons and possessed parts. Comma checking gained time-clause boundaries, reporting constructions, appositives and safeguards for interrupted speech, addresses and relative clauses. The desktop and reusable spelling analyzer share the same ranking code. Configured terms, contractions, curly apostrophes and dictionary-confirmed transpositions can change the order. No suggestion is applied automatically.

|Strict Copy Editing|TP|FP|FN|Precision|Recall|F1|FP/1k|
|---|---:|---:|---:|---:|---:|---:|---:|
|D · Stage 8A replay|150|4|91|97.4%|62.2%|75.9%|0.93|
|D · Stage 8A.1 replay|219|4|22|98.2%|90.9%|94.4%|0.93|
|E · Stage 8A on new material|72|130|165|35.6%|30.4%|32.8%|11.48|
|E · first Stage 8A.1 run|118|130|119|47.6%|49.8%|48.7%|11.48|
|E · after safety review|118|120|119|49.6%|49.8%|49.7%|10.59|

**69 of the original 91 misses recovered.** D is the previously examined 500-passage development set. All 150 earlier hits survived. Of the remaining 22, eight require an author decision or semantic interpretation, ten reflect parser limitations, three are gated by profile and one is a scoring collision. One recovery gives conditional advice without a replacement. Comma hits rose from 43 to 53 of 62 and agreement from 10 to 48 of 54, with no unmatched alerts in either group on D.

**Spelling improved.** Of 150 held-out transformations, top-1/3/5 rose from 86.0% / 94.0% / 95.3% to **89.3% / 96.7% / 98.0%**. MRR rose from 0.901 to 0.932. Three intended choices were missing. Three of the five first-place gains depended on configured vocabulary. No valid control was flagged. D first-choice disagreements fell from two to one.

**Generalization was uneven.** E contains 150 newly written scenes and 350 published excerpts. All 500 count in the table. A post-freeze cross-check found 41 previous input or reference matches. On the other 459 passages, first-run hits rose from 68 to 114 of 221 with 114 unmatched alerts in both engines. Among the 150 originals, first-run recall rose from 39.1% to 75.0% and precision from 90.0% to 94.5%. On the full E set, agreement rose from 16 to 43 hits and commas from 23 to 27. The later replay removed ten unmatched alerts. Of the remaining 120, 117 are spelling alerts, often historical forms and proper names. This is a serious limitation for historical fiction with the American dictionary and no personal entries. Neither agent-authored nor seeded labels have independent human review.

**No previously matched locations were lost on A–E.** A and B each gained one unmatched introductory comma in published prose. Three earlier false alarms were removed across those two sets. C and D added none. The Stage 7A archive also gained one historical comma alert and lost three incorrect quotation alerts. Full results separate these changes from switches and editorial preferences.

## First confirmation on the final engine

F contributes 120 separately frozen original passages with no normalized input or reference overlap in the check against earlier material. Strict Copy Editing detected **40 of 58** locations, up from 22. Recall rose from 37.9% to 69.0% and F1 from 55.0% to 81.6%. Neither build produced an unmatched alert on this small sample. Agreement rose from 4 to 15 of 23 and commas from 5 to 7 of 13. The final engine lost no hits. Two spelling proposals were wrong in both versions. These results support generalization but fall short of the recall objective. [Seven references across E and F](editorial-audit.md) omit closing quotation marks. They remain in the totals as misses. The 998 words are agent-authored, without independent editorial review.

The original fabrication-room scene still yields 28, 29, 28 and 33 of 33 definite errors in General, Strict, Custom and All respectively. The sole false alarm on Crem disappears with configured vocabulary. The remaining profile differences reflect intentional protection of speech and the repeated-article setting.

## Review material

- [All 91 cases by outcome](misses.md) · [Structured evidence and parser output](misses.jsonl) · [Short notes](misses.psv) · [False-positive ledger](false-positives.jsonl)
- [Accuracy by set, profile and subgroup](accuracy.md) · [All 120 rule controls and counts](rules.md) · [Blue Book coverage](coverage.md)
- [Correction safety, meaning and annotation review](editorial-audit.md) · [Reference pairs](pairs.jsonl) · [Raw review queue](replay/review.jsonl)
- [Original passage](../stage8a/original.txt) · [Reference correction](../stage8a/corrected.txt) · [Four configurations, empty and configured dictionaries](replay/diagnostic.json)
- [Ranking benchmark](spelling.md) · [Spelling inputs](spelling.jsonl) · [500-passage freeze](unseen.jsonl) · [Supplemental confirmation](confirmation.jsonl)
- [Tests, software, provenance and reproducible commands](verification.md) · [100,000-word measurements](performance.md)

## Verification

All 120 controls retain their IDs and defaults. The suite passed 650 tests offscreen and 646 on native Wayland, with four compositor-dependent skips. All six legacy results were unchanged. The desktop replay verified 3,279 distinct edits, including undo, redo and stale-state rejection. In a separate editorial audit, all 287 targeted first corrections matched their annotated text exactly. One rescan exposed another existing comma issue. Those checks establish that the editor applies the selected edit faithfully. Some spelling alternatives still change nouns, tense or even negation. Review remains essential.

The all-rules confirmation on a 100,000-word varied manuscript took 50.25 s for initial analysis, with the first visible finding at 1.32 s. Typing p95/p99 were 6.36/6.85 ms. One repeated-text run exceeded p95 at 10.74 ms. Three serial confirmations passed at 5.90/11.29 ms pooled. Including the initial result gives 6.66/17.37 ms over 400 events. Individual events sometimes exceeded 50 ms. Of the 20 final-build measurements, 19 passed individually. Peak process-tree memory was 418.17 MiB and pre-parser idle reached 91.15 MiB. The document replacement probe passed all 12 rotations.

## Recommendation

Proceed to Stage 8B packaging when authorized. I found no reproducible engineering blocker in the correction workflow, saved preferences, application stability, memory, typing responsiveness or engine portability. The synchronous public checker detected agreement without loading Qt. Track the isolated latency overrun and Wayland popup grab warnings on other desktops. Keep corrections opt-in and document the limits on historical spelling, unfamiliar names, clause attachment, possession and intended meaning. The development targets were met on D. Accuracy on the broader samples is lower.
