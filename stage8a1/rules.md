# Stage 8A.1 executable rules

All 120 existing controls retain their IDs. A star indicates a changed detection, ranking or shared helper path. Each rule passed its [paired control](replay/controls.json). See [coverage](coverage.md) for scope and [prior inventory](../stage8a/rules.md) for source and exception details. Counts show TP/FP/FN under Strict. Zeros can reflect an inactive profile preference or absent labels.

|ID|Default|Name|A|B|C|D|E|F|
|---|---|---|---|---|---|---|---|---|
|spelling.dictionary ★|on|Dictionary spelling|60/98/0|30/81/0|31/106/0|12/4/0|19/117/0|3/0/0|
|commas.compound ★|on|Independent clauses joined by a coordinator|0/0/0|0/3/0|22/14/9|10/0/1|10/1/8|3/0/0|
|commas.splice ★|on|Comma between independent statements|2/0/0|0/1/0|2/0/0|12/0/0|3/0/1|1/0/1|
|commas.intro_clause ★|on|Introductory dependent clause|1/2/0|0/4/0|11/4/9|11/0/3|12/2/12|3/0/2|
|commas.intro_phrase|on|Introductory participial phrase|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|commas.serial|on|Serial comma convention|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|commas.series|on|Missing list separators|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|commas.supplement|on|Closing supplementary comma|0/0/0|0/0/0|0/0/0|1/0/2|1/0/0|0/0/0|
|commas.appositive ★|on|Supplementary appositives|0/0/0|0/0/0|0/0/0|1/0/0|1/0/0|0/0/0|
|commas.address|on|Direct address boundary|0/0/0|0/0/0|1/0/0|0/0/1|0/0/0|0/0/0|
|commas.response|on|Introductory response word|1/0/0|0/0/0|1/0/0|2/0/0|0/0/0|0/0/0|
|commas.transition|on|Introductory transition|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|commas.tag_before ★|on|Quotation before speech attribution|0/0/0|0/0/0|1/0/0|10/0/0|0/0/4|0/0/3|
|commas.tag_after ★|on|Speech attribution before quotation|0/0/0|0/0/0|0/0/0|3/0/0|0/0/0|0/0/0|
|commas.subject ★|on|Comma between simple subject and predicate|0/0/0|0/0/0|0/1/0|0/0/0|0/0/0|0/0/0|
|commas.date|on|Month-day-year boundaries|0/0/0|0/0/0|0/0/0|1/0/0|0/0/0|0/0/0|
|commas.suffix|on|Closing name-suffix comma|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|commas.tag_question|off|Statement followed by tag question|0/0/0|0/0/0|0/0/0|0/0/1|0/0/0|0/0/0|
|commas.verb_object ★|on|Comma between verb and object|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|commas.preposition_object|on|Comma between preposition and object|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|commas.modifier ★|on|Comma between adjective and noun|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|commas.predicate|on|Shared subject|0/0/0|0/1/0|1/0/0|2/0/1|0/0/0|0/0/0|
|punctuation.period_abbreviation|on|Duplicate abbreviation period|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.question_period|on|Period after a question mark|0/0/0|0/0/0|0/0/0|1/0/0|0/0/0|0/0/0|
|punctuation.direct_question|off|Direct question ending in a period|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.indirect_question|off|Indirect question ending|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.exclamation_period|on|Period after an exclamation|0/0/0|0/0/0|0/0/0|1/0/0|0/0/0|0/0/0|
|punctuation.exclamation_comma|on|Comma after an exclamation|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.semicolon_dependent|on|Semicolon before a because clause|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.semicolon_transition|off|Comma after a semicolon transition|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.colon_object|off|Colon between verb and list|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.its_contraction|on|Missing apostrophe in it’s|1/0/0|0/0/0|0/0/0|2/0/1|1/0/0|1/0/0|
|punctuation.its_possessive ★|on|Possessive its|0/0/1|0/0/0|1/0/0|4/0/0|2/0/16|2/0/0|
|punctuation.pronoun_possessive|on|Apostrophe in a possessive pronoun|0/0/0|0/0/0|0/0/0|0/0/1|0/0/0|0/0/0|
|punctuation.quote_period|on|Period outside a quotation|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.quote_comma|on|Comma outside a quotation|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.question_comma|on|Comma after a quoted question|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.quote_unmatched|off|Unclosed double quotation|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.delimiter|on|Unmatched or misnested delimiter|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.parenthesis_period|on|Period inside a sentence-ending aside|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.hyphen_adverb|on|Hyphen after a clear adverb|0/0/0|0/0/0|0/0/0|1/0/0|0/0/0|0/0/0|
|punctuation.hyphen_age|on|Hyphens in an age modifier|0/0/0|0/0/0|0/0/0|1/0/0|0/0/0|0/0/0|
|punctuation.hyphen_number|on|Hyphen in a compound number|0/0/0|0/0/0|0/0/0|1/0/0|0/0/0|0/0/0|
|punctuation.dash_spacing|off|Em dash spacing preference|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.range_dash|off|En dash in a year range|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.ellipsis_count|off|Unusual ellipsis point count|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.ellipsis_form|off|Ellipsis representation preference|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.spacing|on|Extra spaces in prose|56/0/10|25/0/0|26/0/0|4/0/0|0/0/0|0/0/0|
|punctuation.missing_period|off|Missing period in finalized prose|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|punctuation.hyphen_compound|on|Compound modifier|0/0/0|0/0/0|1/0/0|3/0/0|0/0/0|0/0/0|
|grammar.agreement ★|on|Subject and finite verb number|2/0/1|112/0/8|90/0/12|48/0/6|43/0/36|15/0/8|
|grammar.existential|on|There is / there are|0/0/0|0/0/0|0/0/0|2/0/0|0/0/0|0/0/0|
|grammar.participle ★|on|Perfect auxiliary and participle|1/0/0|0/0/0|1/0/0|11/0/0|3/0/0|1/0/2|
|grammar.modal_base ★|on|Base form after a modal|1/0/0|0/0/0|0/0/0|1/0/0|0/0/2|0/0/0|
|grammar.do_base ★|on|Base form after do|0/0/0|0/0/0|0/0/0|1/0/0|0/0/0|0/0/0|
|grammar.progressive|on|Progressive participle|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|grammar.subject_case|on|Subject pronoun case|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|grammar.object_case ★|on|Object pronoun case|0/0/0|0/0/0|0/0/0|1/0/0|0/0/0|0/0/0|
|grammar.reflexive|on|Local reflexive agreement|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|grammar.who_subject|on|Who and whoever as subjects|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|grammar.whom_formal|off|Formal whom after a preposition|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|grammar.comparison|on|Double comparison|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|grammar.article ★|on|A or an by sound|2/0/0|2/0/23|5/0/21|11/0/0|6/0/15|2/0/1|
|grammar.demonstrative|on|Demonstrative number|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|grammar.could_have ★|on|Could have, not could of|1/0/0|4/0/0|4/0/0|3/0/0|3/0/0|1/0/0|
|grammar.should_have ★|on|Should have, not should of|0/0/0|4/0/1|8/0/0|3/0/0|2/0/1|1/0/0|
|grammar.would_have ★|on|Would have, not would of|0/0/0|16/0/0|13/0/1|3/0/0|4/0/6|1/0/0|
|grammar.parallel|off|Gerund list parallelism|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|grammar.double_negative|off|Review negative concord|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|grammar.fragment|off|Review dependent-clause fragment|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|grammar.redundant_at|off|Redundant final at|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|grammar.their|on|Their / there / they're|0/0/0|0/0/0|0/0/0|1/0/0|0/0/0|0/0/0|
|grammar.your|on|Your / you're|0/0/1|0/0/0|0/0/0|1/0/0|0/0/0|0/0/0|
|grammar.then_than ★|on|Then / than|0/0/1|0/0/0|1/0/0|7/0/2|4/0/17|3/0/1|
|grammar.to_too ★|on|To / too / two|0/0/0|0/0/0|0/0/0|4/0/0|1/0/0|0/0/0|
|grammar.reflexive_case|on|Reflexive without a local antecedent|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|grammar.fused ★|on|Fused independent clauses|0/0/0|0/0/0|1/0/0|0/0/0|0/0/0|0/0/0|
|grammar.passed ★|on|Passed or past|0/0/0|0/0/0|1/0/0|3/0/0|0/0/0|0/0/0|
|grammar.supposed|on|Supposed to|1/0/0|0/0/0|1/0/0|2/0/0|1/0/1|1/0/0|
|grammar.lose|on|Loose or lose|0/0/0|0/0/0|1/0/0|2/0/0|0/0/0|0/0/0|
|grammar.affect ★|on|Affect or effect|0/0/0|0/0/0|0/0/0|1/0/0|0/0/0|0/0/0|
|grammar.whose|on|Whose or who’s|0/0/0|0/0/0|1/0/0|1/0/1|0/0/0|0/0/0|
|grammar.were|on|Were or we’re|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|dialogue.tag_punctuation|on|Punctuation before a speech tag|1/0/0|24/0/2|28/0/3|12/0/2|2/0/0|2/0/0|
|dialogue.tag_capitalization|on|Lowercase pronoun in a speech tag|1/0/0|0/0/0|1/0/0|5/0/0|0/0/0|0/0/0|
|dialogue.beat_punctuation|on|Separate an independent action beat|1/0/0|0/0/0|0/0/0|5/0/0|0/0/0|0/0/0|
|dialogue.beat_capitalization|on|Capitalize an independent action beat|0/0/0|0/0/0|0/0/1|2/0/0|0/0/0|0/0/0|
|dialogue.opening|on|Capitalize an attributed full quotation|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|dialogue.resumption|on|Continued dialogue capitalization|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|dialogue.tags_after|off|Review tags after dialogue|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|dialogue.tags_before|off|Review tags before dialogue|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|dialogue.tags_interrupt|off|Preserve uninterrupted speech|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|dialogue.repeated_tags|off|Repeated speech tags|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|dialogue.beats_before|off|Prefer action before dialogue|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|dialogue.speakers|off|Review explicit speaker changes|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.filter|off|Filter words|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.weasel|off|Hedges and uncertainty|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.filler|off|Qualifiers|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.passive|off|Passive voice|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.speech_adverb|off|Speech-tag adverbs|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.action_adverb|off|Action-verb adverbs|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.ly_adverb|off|Adverbs ending in -ly|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.stacked_adverbs|off|Consecutive adverbs|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.intensifier|off|Intensifying adverbs|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.redundant_adverb|off|Potentially redundant adverbs|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.redundancy|off|Redundant expressions|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.duplicate|off|Consecutive duplicate words|53/0/2|30/0/0|31/0/0|6/0/0|0/0/0|0/0/0|
|style.repetition|off|Nearby distinctive words|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.phrase_repetition|off|Repeated phrases|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.openings|off|Repeated sentence openings|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.weak|off|Indirect verb constructions|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.length|off|Sentence length and complexity|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.fragment|off|Complete narration preference|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.contractions|off|Contraction opportunities|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.avoid_contractions|off|Expanded forms preferred|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.tense|off|Local coordinated tense|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.emotion|off|Direct emotional descriptions|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.cliche|off|Configured clichés|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.wordiness|off|Potentially wordy phrases|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
|style.exclamations|off|Repeated exclamation marks|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
