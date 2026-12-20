# Accuracy comparisons

For all four sets, **first** measures progressively later builds on unseen text. **After** is the regression replay after investigation. D was frozen after A–C and exposed two lost alerts on its first evaluation. Labels are identical across versions. Report sets separately. Location counts compare the original production engine (before) to each run.

Scores use the exact rule ID and overlap with an annotated span. A zero-width insertion must lie inside or on an edge of the anchor. Each label can be matched once. Identical whole-text proposals count once with dialogue taking precedence. A hit need not supply a correct edit. First-choice comparisons use the complete repaired text, including capitalization. They exclude hits with no proposed edit. Spelling candidates are suggestions. None were silently applied.

Each set counts whitespace-delimited words. The spoken and narration split uses the position of the finding in double quotes. Attribution outside the quotation belongs to narration. Style.duplicate is scored against seeded duplicates. Other style and custom preferences, and purely editorial dialogue observations, are excluded from objective counts. The category table includes misses even where the profile intentionally avoids the construction. An unlabelled objective alert counts as a false positive, including names without a personal dictionary and additional plausible comma edits in historical text.


## A · 520 passages

|Sample|Profile|TP|FP|FN|Precision|Recall|F1|FP/1k|Gained|Lost|
|---|---|---|---|---|---|---|---|---|---|---|
|before|General Fiction|73|117|128|38.4%|36.3%|37.3%|12.64|0|0|
|before|Strict Copy Editing|126|117|75|51.9%|62.7%|56.8%|12.64|0|0|
|before|Custom Author Profile|73|117|128|38.4%|36.3%|37.3%|12.64|0|0|
|first|General Fiction|76|113|125|40.2%|37.8%|39.0%|12.21|3|0|
|first|Strict Copy Editing|129|113|72|53.3%|64.2%|58.2%|12.21|3|0|
|first|Custom Author Profile|76|113|125|40.2%|37.8%|39.0%|12.21|3|0|
|after|General Fiction|132|100|69|56.9%|65.7%|61.0%|10.81|59|0|
|after|Strict Copy Editing|185|100|16|64.9%|92.0%|76.1%|10.81|59|0|
|after|Custom Author Profile|132|100|69|56.9%|65.7%|61.0%|10.81|59|0|

Strict Copy Editing by category and location. General Fiction and Custom Author have the same scored results except for duplicate-word detection. Other personal preferences are outside the objective labels.

|Scope|Before TP/FP/FN|First TP/FP/FN|After TP/FP/FN|Final precision|Final recall|Final F1|
|---|---|---|---|---|---|---|
|spelling|60/98/0|60/98/0|60/98/0|38.0%|100.0%|55.0%|
|commas|2/8/2|4/4/0|4/2/0|66.7%|100.0%|80.0%|
|punctuation|1/0/67|1/0/67|57/0/11|100.0%|83.8%|91.2%|
|grammar|7/11/4|8/11/3|8/0/3|100.0%|72.7%|84.2%|
|dialogue|3/0/0|3/0/0|3/0/0|100.0%|100.0%|100.0%|
|style|53/0/2|53/0/2|53/0/2|100.0%|96.4%|98.1%|
|spoken|3/0/1|3/0/1|3/0/1|100.0%|75.0%|85.7%|
|narration|123/117/74|126/113/71|182/100/15|64.5%|92.4%|76.0%|

Baseline · first-choice disagreements on matched Strict alerts — {'spelling.dictionary': 44, 'dialogue.beat_punctuation': 1}.

Unseen sample · first-choice disagreements on matched Strict alerts — {'spelling.dictionary': 44, 'dialogue.beat_punctuation': 1}.

Replay · first-choice disagreements on matched Strict alerts — {'spelling.dictionary': 44, 'dialogue.beat_punctuation': 1}.

## B · 500 passages

|Sample|Profile|TP|FP|FN|Precision|Recall|F1|FP/1k|Gained|Lost|
|---|---|---|---|---|---|---|---|---|---|---|
|before|General Fiction|134|108|147|55.4%|47.7%|51.2%|10.95|0|0|
|before|Strict Copy Editing|164|108|117|60.3%|58.4%|59.3%|10.95|0|0|
|before|Custom Author Profile|134|108|147|55.4%|47.7%|51.2%|10.95|0|0|
|first|General Fiction|159|100|122|61.4%|56.6%|58.9%|10.14|25|0|
|first|Strict Copy Editing|189|100|92|65.4%|67.3%|66.3%|10.14|25|0|
|first|Custom Author Profile|159|100|122|61.4%|56.6%|58.9%|10.14|25|0|
|after|General Fiction|159|91|122|63.6%|56.6%|59.9%|9.23|25|0|
|after|Strict Copy Editing|189|91|92|67.5%|67.3%|67.4%|9.23|25|0|
|after|Custom Author Profile|159|91|122|63.6%|56.6%|59.9%|9.23|25|0|

Strict Copy Editing by category and location. General Fiction and Custom Author have the same scored results except for duplicate-word detection. Other personal preferences are outside the objective labels.

|Scope|Before TP/FP/FN|First TP/FP/FN|After TP/FP/FN|Final precision|Final recall|Final F1|
|---|---|---|---|---|---|---|
|spelling|30/81/0|30/81/0|30/81/0|27.0%|100.0%|42.6%|
|commas|0/16/0|0/13/0|0/10/0|0.0%|—|0.0%|
|punctuation|0/0/25|25/0/0|25/0/0|100.0%|100.0%|100.0%|
|grammar|80/6/90|80/1/90|80/0/90|100.0%|47.1%|64.0%|
|dialogue|24/5/2|24/5/2|24/0/2|100.0%|92.3%|96.0%|
|style|30/0/0|30/0/0|30/0/0|100.0%|100.0%|100.0%|
|spoken|24/20/2|24/19/2|24/14/2|63.2%|92.3%|75.0%|
|narration|140/88/115|165/81/90|165/77/90|68.2%|64.7%|66.4%|

Baseline · first-choice disagreements on matched Strict alerts — none.

Unseen sample · first-choice disagreements on matched Strict alerts — none.

Replay · first-choice disagreements on matched Strict alerts — none.

## C · 500 passages from separate books and new writing

|Sample|Profile|TP|FP|FN|Precision|Recall|F1|FP/1k|Gained|Lost|
|---|---|---|---|---|---|---|---|---|---|---|
|before|General Fiction|159|146|182|52.1%|46.6%|49.2%|16.20|0|0|
|before|Strict Copy Editing|190|146|151|56.5%|55.7%|56.1%|16.20|0|0|
|before|Custom Author Profile|159|146|182|52.1%|46.6%|49.2%|16.20|0|0|
|first|General Fiction|201|129|140|60.9%|58.9%|59.9%|14.31|44|2|
|first|Strict Copy Editing|232|129|109|64.3%|68.0%|66.1%|14.31|44|2|
|first|Custom Author Profile|201|129|140|60.9%|58.9%|59.9%|14.31|44|2|
|after|General Fiction|203|125|138|61.9%|59.5%|60.7%|13.87|44|0|
|after|Strict Copy Editing|234|125|107|65.2%|68.6%|66.9%|13.87|44|0|
|after|Custom Author Profile|203|125|138|61.9%|59.5%|60.7%|13.87|44|0|

Strict Copy Editing by category and location. General Fiction and Custom Author have the same scored results except for duplicate-word detection. Other personal preferences are outside the objective labels.

|Scope|Before TP/FP/FN|First TP/FP/FN|After TP/FP/FN|Final precision|Final recall|Final F1|
|---|---|---|---|---|---|---|
|spelling|31/106/0|31/106/0|31/106/0|22.6%|100.0%|36.9%|
|commas|32/26/25|37/19/20|39/19/18|67.2%|68.4%|67.8%|
|punctuation|0/0/28|28/0/0|28/0/0|100.0%|100.0%|100.0%|
|grammar|67/13/94|76/4/85|76/0/85|100.0%|47.2%|64.1%|
|dialogue|29/1/4|29/0/4|29/0/4|100.0%|87.9%|93.5%|
|style|31/0/0|31/0/0|31/0/0|100.0%|100.0%|100.0%|
|spoken|30/35/4|31/33/3|31/33/3|48.4%|91.2%|63.3%|
|narration|160/111/147|201/96/106|203/92/104|68.8%|66.1%|67.4%|

Baseline · first-choice disagreements on matched Strict alerts — {'commas.tag_before': 1}.

Unseen sample · first-choice disagreements on matched Strict alerts — none.

Replay · first-choice disagreements on matched Strict alerts — none.

## D · 500 original passages

|Sample|Profile|TP|FP|FN|Precision|Recall|F1|FP/1k|Gained|Lost|
|---|---|---|---|---|---|---|---|---|---|---|
|before|General Fiction|101|8|140|92.7%|41.9%|57.7%|1.85|0|0|
|before|Strict Copy Editing|107|8|134|93.0%|44.4%|60.1%|1.85|0|0|
|before|Custom Author Profile|101|8|140|92.7%|41.9%|57.7%|1.85|0|0|
|first|General Fiction|141|6|100|95.9%|58.5%|72.7%|1.39|42|2|
|first|Strict Copy Editing|147|6|94|96.1%|61.0%|74.6%|1.39|42|2|
|first|Custom Author Profile|141|6|100|95.9%|58.5%|72.7%|1.39|42|2|
|after|General Fiction|144|4|97|97.3%|59.8%|74.0%|0.93|43|0|
|after|Strict Copy Editing|150|4|91|97.4%|62.2%|75.9%|0.93|43|0|
|after|Custom Author Profile|144|4|97|97.3%|59.8%|74.0%|0.93|43|0|

Strict Copy Editing by category and location. General Fiction and Custom Author have the same scored results except for duplicate-word detection. Other personal preferences are outside the objective labels.

|Scope|Before TP/FP/FN|First TP/FP/FN|After TP/FP/FN|Final precision|Final recall|Final F1|
|---|---|---|---|---|---|---|
|spelling|12/4/0|12/4/0|12/4/0|75.0%|100.0%|85.7%|
|commas|26/2/36|41/2/21|43/0/19|100.0%|69.4%|81.9%|
|punctuation|7/0/13|15/0/5|15/0/5|100.0%|75.0%|85.7%|
|grammar|32/2/83|49/0/66|50/0/65|100.0%|43.5%|60.6%|
|dialogue|24/0/2|24/0/2|24/0/2|100.0%|92.3%|96.0%|
|style|6/0/0|6/0/0|6/0/0|100.0%|100.0%|100.0%|
|spoken|27/0/9|27/0/9|27/0/9|100.0%|75.0%|85.7%|
|narration|80/8/125|120/6/85|123/4/82|96.9%|60.0%|74.1%|

Baseline · first-choice disagreements on matched Strict alerts — {'commas.tag_before': 7, 'dialogue.tag_punctuation': 1, 'spelling.dictionary': 2}.

Unseen sample · first-choice disagreements on matched Strict alerts — {'spelling.dictionary': 2, 'commas.tag_before': 1}.

Replay · first-choice disagreements on matched Strict alerts — {'spelling.dictionary': 2}.

## Reading the errors

- In A, 44 artificial suffix misspellings produced a different top dictionary suggestion. The action-beat label records only a period while the engine correctly also capitalizes the new sentence. The first-choice discrepancy is retained. Some extra alerts identified correct names in a sentence with a separate misspelling. An unmatched location in JSON means that another label with the same rule was still open.
- In B, an interrupted speaker received an extra capitalization proposal after a misplaced period. Suppressing that proposal and recognizing the conditional inversion removed six false alerts. A present-tense verb following an infinitive marker also needed an agreement guard. A rhetorical splice and a shared-predicate pause remain defensible editorial choices.
- In C, the first build lost two comma anchors where the parser attached a finite clause as a complement. Requiring direct coordination and a distinct pronoun subject for this fallback recovered both. New suggestions before independent statements in conventional printed prose remain disagreements with presumed-negative labels. A subsequent negative-command guard briefly suppressed the boundary before a first-person statement at 151. Restricting the guard to a possible noun object restored it. The replay also suppresses incorrect case after inverted attribution, inflection of bare infinitives, a dialect correction and a misplaced boundary inside a contracted relative.
- In D, the first run lost the clause following a direct object at index 37 and the finite do before a stranded infinitive at 369. Both were regressions. The first build also misread a short reporting aside at 438 as a splice, put a comma before the object of see at 407 and offered a comma for an existential question at 317. These prompted separate development controls. The final replay keeps the original labels. Its four unmatched alerts concern three coined names and a spelling alert for an apostrophe error labelled under punctuation. Dictionary first choices for peice and Wensday disagree with the references.
- Matched first-choice disagreements are an exact-text check. They cannot estimate all unsafe revisions. No human editor adjudicated all meanings. Unmatched alerts can offer wrong changes. Retain deliberate rhetoric, speaker voice, quantities and proper names. Dictionary alternatives should always be inspected. The separate 7A report documents observed meaning changes in the archived experimental outputs.

[All changed locations](changes.jsonl) use zero-based sample index, profile, status, rule, start, end and review disposition. [Set A](accuracy.json), [set B](reserve-scores.json), [set C](final-scores.json) and [set D](independent-scores.json) contain every per-profile rule denominator, raw alert counts, hit locations, gained and lost locations and review records. The raw before, first and after JSONL files retain every generated finding.

