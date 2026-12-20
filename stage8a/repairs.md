# Objective correction audit

This uses the same location and duplicate handling as the accuracy tables. Strict means Strict Copy Editing. The first two exact columns count matched alerts with a candidate equal to the complete reference edit, in first place or anywhere in the list. A mismatch can be an alternative correction or a bad suggestion. The other-candidates column counts all nonmatching choices on matched alerts, including dictionary alternatives. The final two columns describe alerts outside the labels. No proposed edit is applied without author selection.

|Set|Build|Profile|Matched with choices|Exact first|Exact anywhere|Other candidates|Explanation only|Unmatched alerts|Unmatched with choices|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
|A|before|General Fiction|73|28|28|46|0|117|116|
|A|before|Strict Copy Editing|126|81|81|46|0|117|116|
|A|before|Custom Author Profile|73|28|28|46|0|117|116|
|A|after|General Fiction|132|87|87|46|0|100|99|
|A|after|Strict Copy Editing|184|139|139|46|1|100|99|
|A|after|Custom Author Profile|132|87|87|46|0|100|99|
|B|before|General Fiction|134|134|134|160|0|108|107|
|B|before|Strict Copy Editing|164|164|164|160|0|108|107|
|B|before|Custom Author Profile|134|134|134|160|0|108|107|
|B|after|General Fiction|159|159|159|160|0|91|90|
|B|after|Strict Copy Editing|189|189|189|160|0|91|90|
|B|after|Custom Author Profile|159|159|159|160|0|91|90|
|C|before|General Fiction|159|158|158|199|0|146|146|
|C|before|Strict Copy Editing|190|189|189|199|0|146|146|
|C|before|Custom Author Profile|159|158|158|199|0|146|146|
|C|after|General Fiction|203|203|203|198|0|125|125|
|C|after|Strict Copy Editing|234|234|234|198|0|125|125|
|C|after|Custom Author Profile|203|203|203|198|0|125|125|
|D|before|General Fiction|101|91|92|43|0|8|8|
|D|before|Strict Copy Editing|107|97|98|43|0|8|8|
|D|before|Custom Author Profile|101|91|92|43|0|8|8|
|D|after|General Fiction|144|142|143|35|0|4|4|
|D|after|Strict Copy Editing|150|148|149|35|0|4|4|
|D|after|Custom Author Profile|144|142|143|35|0|4|4|

[Review candidates](review.jsonl) contain set, build, profile, zero-based passage index, rule, start, end, reason and complete proposed texts for each unmatched alert and first-choice disagreement. The score JSON files also mark alerts that occurred while a label for the same rule was still available at a different location. A separate error elsewhere in the same sentence can cause this, so it is a review signal. Semantic validity cannot be deduced from offsets or string identity alone.
