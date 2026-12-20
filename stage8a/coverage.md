# Blue Book coverage and audit findings

The checked source list [records HTTP status, final destination and page heading](links.json) for 35 distinct GrammarBook links in the catalogs. All returned 200 on December 13, 2026. A live link alone cannot verify a grammatical claim. This review uses the earlier [grammar](../docs/grammar-source-inventory.md), [fiction](../docs/fiction-source-inventory.md), [punctuation](../docs/punctuation-rules.md) and [comma](../docs/comma-rules.md) inventories plus the targeted checks below. Rule numbers are website numbers. A topic heading in a catalog can be a description of the relevant passage. It need not appear verbatim on the page.

The [execution table](rules.md) gives the narrower working scope, switches and test examples. “Verified” here means a trigger and control worked within that scope. No entire chapter has been validated. This inventory covers selected principles relevant to prose.

## [Commas](https://www.grammarbook.com/punctuation/commas.asp)

| Website rule | Principle | Status | Scope and exceptions |
|---|---|---|---|
| 1 | Series | Partial | commas.series separates adjacent plural inventory objects before a quantified group. Unknown group boundaries need judgment. |
| 1 | Last separator | Configurable editorial convention | commas.serial with require, omit or either. A complex final phrase can hide the series. Retain clarity over convention. |
| 2 | Reversible adjectives | Requires semantic understanding | Color, material, age and idiomatic units may build a cumulative description. commas.modifier concerns a different boundary, immediately before a noun. |
| 3a | Splice | Partial | commas.splice checks separate subjects and finite predicates. A poetic parallel or deliberate short pause may be intentional. A semicolon avoids inventing a causal link. |
| 3b | Coordinated clauses | Partial | commas.compound checks both subjects and the relevant conjunction. Very short clauses can stay open. Embedded coordination and poor tags can still hide a boundary. |
| 3c | Shared predicate | Partial | commas.predicate covers short transitive pairs. A pause may disambiguate attachment. Three-part series need other evidence. |
| 3d | Scope of because | Requires semantic understanding | Negation and intended cause decide the boundary. |
| 4a | Opening dependent clauses, substantial opening phrases | Partial | commas.intro_clause and commas.intro_phrase. Optional short time and place openers are generally left alone. |
| 4b | Following subordinate clause | Requires further deterministic development | No blanket removal. Contrast or meaning can license a pause. |
| 5a–b | Supplementary information | Partial | commas.supplement and commas.appositive close selected already-open descriptions. Choosing restrictive versus supplementary without a first comma needs meaning. |
| 6a | Responses and transitions | Implemented with verified detection | commas.response and commas.transition on selected markers before a statement. Excludes adjective uses like “Well made tools.” |
| 6b | Interruptions | Requires further deterministic development | General parenthetical pairs remain difficult. An apparent verb-object comma can start an aside. |
| 6c | Parenthetical too | Configurable editorial convention | Context and emphasis vary. No dedicated execution path. |
| 7 | Address | Partial | commas.address covers opening names before certain paired commands and optional parser evidence. Group vocatives remain uncertain. |
| 8 | Dates | Implemented with verified detection | commas.date can insert both delimiters for month-day-year. Month and year alone differ. |
| 9, 11 | Place names, postnominal degrees | Requires further deterministic development | Need evidence for titles and place boundaries. |
| 10 | Name suffixes | Configurable editorial convention | commas.suffix finishes an existing pair only. |
| 12a–d | Direct speech | Partial | commas.tag_after, commas.tag_before and dialogue.tag_punctuation. A direct question retains its question mark. Quoted titles and syntactic objects need context. |
| 13 | Appended question | Partial | commas.tag_question covers a limited set of contracted tags. |
| 14 | Contrast | Requires semantic understanding | Distinguishing contrast from coordination requires context. |
| 15a–b | Example markers and etc. | Requires further deterministic development | No general paired-boundary inference. |

## Other relevant principles

| Source | Status | Working coverage and limits |
|---|---|---|
| [Agreement](https://www.grammarbook.com/grammar/subjectVerbAgree.asp), basic rule, 1–6 | Partial | grammar.agreement and grammar.existential. Heads before of, known nouns, explicit relative antecedents, subjects connected by and or nor, auxiliary agreement and narrow location-first inversions. Some combined entities take singular verbs. |
| Agreement 7, 8a–b, 9 | Requires semantic understanding | Measures as units, fractional reference, collective readings and counterfactuals. A collection valued as one object is treated as singular. Group and family retain alternatives. |
| [Pronouns](https://www.grammarbook.com/grammar/pronoun.asp) and [who versus whom](https://www.grammarbook.com/grammar/whoVwhom.asp) | Partial | grammar.subject_case, object_case, reflexive, who_subject and whom_formal. Causatives, perception complements, comparison, register and ellipsis need special treatment. |
| [Participles](https://www.grammarbook.com/blog/definitions/past-participles/) and [prepositions](https://www.grammarbook.com/grammar/probPrep.asp) | Partial | grammar.participle, modal_base, do_base, supposed and three modal-have checks use known morphology. Nonstandard speech remains protected by the selected policy. |
| [Affect](https://www.grammarbook.com/blog/definitions/effect-or-affect/), [lose](https://www.grammarbook.com/blog/verbs/loose-vs-lose/), [past](https://www.grammarbook.com/blog/definitions/past-or-passed/), [supposed](https://www.grammarbook.com/blog/definitions/supposed-to-be-or-suppose-to-be/), [whose](https://www.grammarbook.com/homonyms/whos-whose.asp) | Partial | Narrow frames only. Effect can express creation, so grammar.affect gives advice without a replacement. |
| [Apostrophes](https://www.grammarbook.com/punctuation/apostro.asp), contractions and possessives | Partial | punctuation.its_contraction, its_possessive, pronoun_possessive and grammar.were. A question with were must stay intact. General ownership is unresolved. |
| [Hyphens](https://www.grammarbook.com/punctuation/hyphens.asp), Rule 1a | Partial | punctuation.hyphen_compound plus existing age, number and adverb cases. Ambiguous descriptions such as “six armed guards” stay open. |
| [Spacing](https://www.grammarbook.com/punctuation/spacing.asp) | Configurable editorial convention | punctuation.spacing keeps post-punctuation convention optional. Internal doubles between letters use a local prose heuristic. Tabs and table-like text have separate guards. |
| [Ellipses](https://www.grammarbook.com/punctuation/ellipses.asp) | Configurable editorial convention | punctuation.ellipsis_count and ellipsis_form. Preserve hesitation, unfinished dialogue and possible sentence-ending fourth points. |
| [Quotation marks](https://www.grammarbook.com/punctuation/quotes.asp) | Partial | Closing punctuation, selected question and exclamation contexts. Attribution versus action requires fiction-specific evidence. A nested quote's ownership can be ambiguous. |
| [Effective writing](https://www.grammarbook.com/grammar/effWrite.asp) | Configurable editorial convention | Parallel structure and fragments only in limited contexts. The author's tense, filtering, word choice and preference for action beats are personal. |
| Spelling of invented names and dialect | Requires semantic understanding | The active dictionaries and author preferences supply knowledge an English lexicon lacks. |
| Bibliographic formatting, scholarly omission rules and document layout | Outside intended scope | No general citation or formatting engine. |

## Engineering interpretation

- No registered ID lacked a positive provider probe. The deferred entries in the execution table have no active switch. Legacy catalogs used to defer series and appositives. Both now retain their original IDs with restricted paths.
- A switch can be on while its applicability gate is closed. Completed-paragraph checks, dialogue policy, optional punctuation, serial convention, repetition thresholds, narration tense and informational visibility matter. Outside the active block, terminal punctuation before an empty line now permits the same style observations as document analysis. Bracket and quotation checks retain stricter completion guards.
- Comma and dialogue attribution can offer the same edit. Qt merges identical edits under Dialogue and retains the explanations. Nonidentical alternatives stay separate. Opposed contraction preferences can reverse one another on reanalysis. Avoid enabling both as a working house style.
- The editor performs document repetition grouping separately from paragraph analysis. Triple repetition in a configured window and a pair in one paragraph need not produce the same result. Generic fiction negatives test basic silence and provide weak evidence about contextual usefulness.
- The largest remaining measurable opportunities are lexical coverage of names and historical prose, agreement recall beyond the bounded vocabulary, and clause attachment. Semantic priorities include identifying a dangling modifier's intended actor, relative-clause scope, time shifts, names versus common words, identity of speakers, and deliberate dialect. A correction must not invent the missing information.
