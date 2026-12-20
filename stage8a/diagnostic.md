# Fabrication room · development fixture v1

G = General Fiction, S = Strict Copy Editing, C = Custom Author, A = all switches. Hits count locations once. A wrong proposal can still locate an error. Preference rows are examples and stay outside objective scoring. Blank cells indicate no matching diagnostic.

|Paragraph|Class|Original|Reference|Reason|Before|After|Rule IDs observed|
|---|---|---|---|---|---|---|---|
|1|probable|room and|room, and|independent clauses||GSCA|commas.compound|
|1|error|flickers|flicker|plural lights||GSCA|grammar.agreement|
|1|error|stands|stand|inverted machines||GSCA|grammar.agreement|
|1|error|machines,|machines;|splice||GSCA|commas.splice|
|1|error|them are|them is|each|GSCA|GSCA|grammar.agreement|
|2|editorial|very very|very, very|emphasis or accidental repetition|SCA|SCA|style.duplicate, style.filler, style.intensifier, style.stacked_adverbs|
|2|probable|machine and|machine, and|independent clauses|GSCA|GSCA|commas.compound|
|3|error|before”|before?”|question|GSCA|GSCA|commas.tag_before|
|4|error|No.|No,|speech tag|GSCA|GSCA|dialogue.tag_punctuation|
|5|error|container,|container;|splice||GSCA|commas.splice|
|5|error|Its|It's|it is||GSCA|punctuation.its_contraction|
|5|error|it's|its|possessive||GSCA|punctuation.its_possessive|
|6|error|Jeffrey|Jeffrey,|address||GSCA|commas.address|
|7|optional|Inside|Inside,|short opener||||
|7|error|batteries|batteries,|list||GSCA|commas.series|
|7|error|wires|wires,|list||GSCA|commas.series|
|7|optional|motors|motors,|serial||||
|8|error|are|is|collection as unit||GSCA|grammar.agreement|
|9|preference|Jill says|retain / review|interrupting tag|CA|CA|dialogue.beats_before, dialogue.tags_after, dialogue.tags_before, dialogue.tags_interrupt|
|10|error|He|he|tag|GSCA|GSCA|dialogue.tag_capitalization|
|11|error|Yes|Yes,|answer|GSCA|GSCA|commas.response|
|11|error|sure,” she|sure.” She|action beat|GSCA|GSCA|dialogue.beat_punctuation|
|12|correct|gave|retain / review|earlier event||||
|13|preference|is placed|retain / review|passive|CA|CA|style.passive|
|13|editorial|small little|small|redundancy||SA|style.redundancy|
|13|error|it's|its|possessive||GSCA|punctuation.its_possessive|
|13|error|appear|appears|one||GSCA|grammar.agreement|
|14|error|would of|would have|modal spelling, consider had for formal conditional||A|grammar.would_have|
|14|error|scanner|scanner,|dependent opener||GSCA|commas.intro_clause|
|14|error|could of|could have|modal spelling||A|grammar.could_have|
|15|probable|open and|open, and|independent clauses||||
|16|error|alot|a lot|spacing|GSCA|GSCA|spelling.dictionary|
|16|error|then|than|comparison||GSCA|grammar.then_than|
|17|probable|are|is|formal neither, plural common in speech|A|A|grammar.agreement|
|17|error|suppose|supposed|participle||A|grammar.supposed|
|18|probable|Were|We're|assume present statement||A|grammar.were|
|19|editorial|The woman looks|retain / review|possible deliberate anaphora|CA|CA|custom.author.woman, style.openings, style.phrase_repetition, style.repetition|
|20|ambiguous|Walking toward the counter|retain / review|dangling modifier, walker unknown||||
|21|preference|Complete darkness.|retain / review|intentional fragment||CA|style.fragment|
|22|probable|arm but|arm, but|independent clauses|GSCA|GSCA|commas.compound|
|23|probable|....|…|hesitation||A|punctuation.ellipsis_count|
|24|correct|she whispers|retain / review|tag||||
|25|error|the the|the|duplicate|SA|SA|style.duplicate|
|26|probable|on revealing|on, revealing|supplement||||
|26|error|six legged|six-legged|compound||GSCA|punctuation.hyphen_compound|
|26|error|Its|It's|it is||GSCA|punctuation.its_contraction|
|26|optional|Crem|Crem,|serial||||
|27|error|Jeffrey,|Jeffrey;|splice||GSCA|commas.splice|
|27|error|it's|its|possessive||GSCA|punctuation.its_possessive|
|27|error|opens|open|fingers||GSCA|grammar.agreement|
|27|error|closes|close|fingers||GSCA|grammar.agreement|
|28|error|Your|You're|you are||A|grammar.your|
|28|error|this.” It|this,” it|tag|GSCA|GSCA|dialogue.tag_punctuation|
|30|correct|Both|retain / review|plural||||

## Objective locations and correction review

|Build|Profile|Definite errors|Probable|Unmatched|First correction differs|
|---|---|---|---|---|---|
|before|General Fiction|8/33|2/8|2|2|
|before|Strict Copy Editing|9/33|2/8|2|2|
|before|Custom Author Profile|8/33|2/8|2|2|
|before|All|9/33|3/8|2|2|
|after|General Fiction|28/33|3/8|1|0|
|after|Strict Copy Editing|29/33|3/8|1|0|
|after|Custom Author Profile|28/33|3/8|1|0|
|after|All|33/33|6/8|1|0|

The baseline inserted a comma where the question needed a question mark, and treated “and what appears” as a new statement. Its tag after “this” left the pronoun capitalized. The revised tag repair combines the two edits. Crem counts as an unmatched spelling alert with empty personal vocabulary. Add it to the dictionary to recognize it. See diagnostic.json for offsets and the fixture JSONL files for explanations, edits, classifications and ranges.

## Profile and explanation review

General marks the four supported attribution and action errors without additional style advice. Strict also reports the doubled article, the repeated intensifier and “small little”. Only the article duplication has an executable deletion. The two uses of “very” could be emphasis.

Custom adds eight perception or thought observations, two filler flags, three passive readings, one fragment and five preferred-vocabulary suggestions. It also calls out five following tags, five opportunities for a preceding beat and one interrupting tag. Some of these describe the same passage. The “appears” findings can express genuine uncertainty, and “be damaged” can describe a state. Removing those words mechanically would risk changing meaning. The profile does not rewrite them.

The four spoken grammar errors are visible with the diagnostic All configuration. “Would of” and “could of” need the auxiliary have before participles. “Suppose” follows a form of be, and “Your” introduces a construction that means “you are going to”. These checks are separate from attribution punctuation. The built-ins preserve spoken grammar.

## Reference choices

The reference applies error and probable rows only. It preserves deliberate emphasis, interrupted speech, the identity of the unspecified walker, the fragment and the voice of the conditional. “If we had brought” is another reading. The dangling opening needs author input. Formal singular neither and present we’re are editorial assumptions. No personal Fem substitution is made in the reference.
