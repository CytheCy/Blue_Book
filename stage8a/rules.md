# Executable rule audit
120 built-ins passed positive execution and switch probes. 10 newly executable IDs include two formerly deferred entries. 31 existing IDs changed by direct detection, correction or control work. Shared morphology can also affect other paths.
Every entry uses tests/test_stage8a.py test_every_switch with the quoted development trigger. The category test module supplies the original controls. The fiction negative shared across many rules is a weak check of semantic precision. See the focused tests for stronger counterexamples. The three repetition rules also run through FictionDocument. Source sections are catalog labels. Original editorial conventions have no attributed book rule.
Scores are TP / FP / FN for the legacy category evaluator and for the three Stage 8A sets in Strict, respectively. A dash indicates no scored events. Tests and development triggers do not count as evaluation positives. Preference observations without independent labels are unscored. See accuracy.json, reserve-scores.json and final-scores.json for other profiles, misses and review candidates.
## Spelling (1)
### spelling.dictionary · Dictionary spelling
refined, default on. [spelling.py](../blue_book_engine/spelling.py) · [tests](../tests/test_spelling.py) · dictionary or editorial convention
Hunspell en_US with personal entries and supported compound parts. Named entities, historical spellings and British variants dominate unmatched alerts. The spacing candidate for alot is ranked first.
Probe “The mispelled word.” · — · 60/98/0 · 30/81/0 · 31/106/0
## Commas (21)
### commas.compound · Independent clauses joined by a coordinator
refined, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 3b](https://www.grammarbook.com/punctuation/commas.asp)
Direct coordination with distinct subjects and finite heads, including a guarded name attachment. Nested clauses and auxiliaries still confuse the parser. Short clauses can omit the comma. Short closely related clauses may omit the comma.
Probe “The sentinel opens the heavy gate and the children run into the courtyard.” · 1/0/0 · 0/1/0 · 0/3/0 · 22/14/9
### commas.splice · Comma between independent statements
refined, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 3a](https://www.grammarbook.com/punctuation/commas.asp)
One local comma with two subjects and finite heads, or a counted inversion. Optional independent parse fallback. Deliberate rhetorical parallelism may trigger. Deliberate rhetoric and dialogue may use splices.
Probe “The guard was tired, he was hungry.” · 2/1/0 · 2/0/0 · 0/1/0 · 2/0/0
### commas.intro_clause · Introductory dependent clause
refined, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 4a](https://www.grammarbook.com/punctuation/commas.asp)
Dependency subtree or verified repair for event predicates, plus explicit modal conditionals. Intervening modifiers can obscure the boundary. Trailing dependent clauses generally need no separating comma.
Probe “When the lights fail we light candles.” · 1/0/1 · 1/1/0 · 0/3/0 · 11/4/9
### commas.intro_phrase · Introductory participial phrase
refined, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 4a](https://www.grammarbook.com/punctuation/commas.asp)
Substantial participial opener followed by an explicit name or personal pronoun and finite main predicate. Exact snapshot boundaries remain valid; category, rule and fiction filters allow this finding. Brief phrases and many prepositional openings permit omission.
Probe “Smiling at the nervous children he opened the gate.” · 1/0/0 · — · — · —
### commas.serial · Serial comma convention
existing, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 1](https://www.grammarbook.com/punctuation/commas.asp)
Convention requires explicit selection and optional visibility. Complex final list members are easily missed. Either convention is accepted by default; complex grouped items need interpretation.
Probe “She gathers copper, silver and gold.” · 2/0/0 · — · — · —
### commas.series · Missing list separators
new, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 1](https://www.grammarbook.com/punctuation/commas.asp)
Inventory verb, adjacent plural item nouns, quantified plural and final coordination. Unknown vocabulary, compounds and ambiguous grouping.
Probe “She found keys coins two lamps and a coat.” · — · — · — · —
### commas.supplement · Closing supplementary comma
existing, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 5a](https://www.grammarbook.com/punctuation/commas.asp)
Explicitly opened relative only. Bare which does not establish nonrestrictiveness. Essential relative clauses must retain their meaning.
Probe “The machine, which was damaged stopped.” · 1/0/0 · — · — · —
### commas.appositive · Supplementary appositives
new, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 5b](https://www.grammarbook.com/punctuation/commas.asp)
Opening comma after a singular common noun, named possessive, identifying adjective, singular noun and finite predicate. Identification depends on author knowledge and context.
Probe “The harp, Mae’s only treasure falls.” · — · — · — · —
### commas.address · Direct address boundary
refined, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 7](https://www.grammarbook.com/punctuation/commas.asp)
Opening name before a paired motion command, or optional vocative evidence. Plural names and non-name salutations can be missed. Names can instead be subjects, objects, or labels.
Probe “Listen carefully Mara.” · 1/0/0 · — · — · 1/0/0
### commas.response · Introductory response word
existing, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 6a](https://www.grammarbook.com/punctuation/commas.asp)
Recognize a small set of opening response words followed by a personal pronoun. No standalone word or noun-determiner inference. Exact snapshot boundaries remain valid; category, rule and fiction filters allow this finding. No can determine a noun; well can describe an action; punctuation affects rhythm.
Probe “Yes I can hear you.” · 4/0/0 · 1/0/0 · — · 1/0/0
### commas.transition · Introductory transition
existing, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 6b](https://www.grammarbook.com/punctuation/commas.asp)
Recognize a small set of initial transitions followed by a pronoun or article. Suppress degree however. Exact snapshot boundaries remain valid; category, rule and fiction filters allow this finding. However can introduce a degree construction.
Probe “However the guard was awake.” · 2/0/0 · — · — · —
### commas.tag_before · Quotation before speech attribution
refined, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rules 12b, 12d](https://www.grammarbook.com/punctuation/commas.asp)
Declarative or inverted question plus asks. Interruption, ellipsis and independent follow-up statements can require judgment. Questions and exclamations retain their marks; action beats form separate statements.
Probe ““I found the key” she said.” · 3/0/0 · — · — · 1/0/0
### commas.tag_after · Speech attribution before quotation
existing, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 12a](https://www.grammarbook.com/punctuation/commas.asp)
Recognize a restricted subject and speech verb immediately introducing a matched quotation of at least two words. Exact snapshot boundaries remain valid; category, rule and fiction filters allow this finding. One-word quotations permit omission; embedded quotations and titles differ.
Probe “She said “We can leave now.”” · 2/0/0 · — · — · —
### commas.subject · Comma between simple subject and predicate
existing, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Superfluous Commas, item 1](https://our-languages.canada.ca/en/hypergrammar-2/the-comma)
A parsed simple or possessive subject is immediately separated from its finite predicate or auxiliary. No intervening relative, appositive, parenthetical or other supplementary expression. Parentheticals, supplements and deliberate pauses can justify punctuation.
Probe “The keeper, climbed the stairs, his boots echoing.” · 0/0/1 · — · 0/1/0 · 0/1/0
### commas.date · Month-day-year boundaries
existing, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 8](https://www.grammarbook.com/punctuation/commas.asp)
Recognize spelled-out English month, day digits and four-digit year. Add missing year boundaries in one transaction when lowercase prose follows. Exact snapshot boundaries remain valid; category, rule and fiction filters allow this finding. Month-year and day-month-year dates follow different conventions.
Probe “On March 12 2140 the ship vanished.” · 4/0/0 · — · — · —
### commas.suffix · Closing name-suffix comma
existing, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 10](https://www.grammarbook.com/punctuation/commas.asp)
Require an opening comma before Jr./Sr., then a short allowlist of continuing predicates. Add the closing comma. Exact snapshot boundaries remain valid; category, rule and fiction filters allow this finding. A name with no comma before Jr. or Sr. is acceptable.
Probe “Dorian Vale, Jr. arrived.” · 1/0/0 · — · — · —
### commas.tag_question · Statement followed by tag question
existing, default off. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 13](https://www.grammarbook.com/punctuation/commas.asp)
Recognize a contracted negative auxiliary plus pronoun and question mark. Probable only, disabled by default. Exact snapshot boundaries remain valid; category, rule and fiction filters allow this finding. Embedded questions and elliptical dialogue can be ambiguous.
Probe “He is ready isn’t he?” · 1/0/0 · — · — · —
### commas.verb_object · Comma between verb and object
existing, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Superfluous Commas, item 2](https://our-languages.canada.ca/en/hypergrammar-2/the-comma)
Direct dependency and adjacent phrase boundary agree; no intervening supplementary material. Parenthetical interruptions, appositives, coordinate adjectives and direct quotation boundaries are preserved.
Probe “He lifted, his heavy pack.” · — · — · 0/1/0 · —
### commas.preposition_object · Comma between preposition and object
existing, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Superfluous Commas, item 2](https://our-languages.canada.ca/en/hypergrammar-2/the-comma)
Direct dependency and adjacent phrase boundary agree; no intervening supplementary material. Parenthetical interruptions, appositives, coordinate adjectives and direct quotation boundaries are preserved.
Probe “A wave crashed against, the tower.” · — · — · — · —
### commas.modifier · Comma between adjective and noun
existing, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Unnecessary Commas](https://www.soka.edu/writing-center/fixing-errors-commas)
Direct dependency and adjacent phrase boundary agree; no intervening supplementary material. Parenthetical interruptions, appositives, coordinate adjectives and direct quotation boundaries are preserved.
Probe “She wore a heavy, coat.” · — · — · — · —
### commas.predicate · Shared subject
new, default on. [commas.py](../blue_book_engine/commas.py) · [tests](../tests/test_commas.py) · [Rule 3c](https://www.grammarbook.com/punctuation/commas.asp)
Short transitive pairs, matching finite tags and shared subject. Intentional emphatic pauses may trigger. Lists, emphasis or changed subjects
Probe “She opened the door, and closed it.” · — · — · 0/1/0 · 1/0/0
## Punctuation (28)
### punctuation.period_abbreviation · Duplicate abbreviation period
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 2](https://www.grammarbook.com/punctuation/periods.asp)
Allowlisted titles, suffixes, etc. and capital initials immediately followed by exactly two dots. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: Dr. Vale weighs 3.5 kilograms.
Probe “He called Dr.. Vale.” · 1/0/0 · — · — · —
### punctuation.question_period · Period after a question mark
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 2a](https://www.grammarbook.com/punctuation/qMarks.asp)
A question mark immediately followed by exactly one period; trailing ellipses are exempt. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: Who called?
Probe “Who called?.” · 1/0/0 · — · — · —
### punctuation.direct_question · Direct question ending in a period
existing, default off. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rules 1 and 3b](https://www.grammarbook.com/punctuation/qMarks.asp)
Question-word plus auxiliary word order ending with a period. Review only; rhetorical demands are accepted. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: She knows where you are going.
Probe “Where are you going.” · 1/0/1 · — · — · —
### punctuation.indirect_question · Indirect question ending
existing, default off. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 3a](https://www.grammarbook.com/punctuation/qMarks.asp)
Pronoun subject plus ask/wonder and an embedded question ending in ?. Review only. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: Where is he going?
Probe “She asks where he is going?” · 1/0/0 · — · — · —
### punctuation.exclamation_period · Period after an exclamation
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 2](https://www.grammarbook.com/punctuation/exclaim.asp)
An exclamation immediately followed by exactly one period; trailing ellipses are exempt. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: Run!!
Probe “Run!.” · 2/0/0 · — · — · —
### punctuation.exclamation_comma · Comma after an exclamation
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 2](https://www.grammarbook.com/punctuation/exclaim.asp)
A comma adjacent to the final exclamation and closing double quote. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: “Run!” She opened the gate.
Probe ““Run!,” she shouted.” · 1/0/0 · — · — · —
### punctuation.semicolon_dependent · Semicolon before a because clause
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 1a (structural inference); Rule 3 exception](https://www.grammarbook.com/punctuation/semicolons.asp)
One semicolon followed immediately by because; parser subjects/predicates on both sides; no commas or other semicolons, excluding complex lists. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: We met in Reno, Nevada; and Salem, Oregon.
Probe “The lamp fails; because the wire is broken.” · 1/0/0 · — · — · —
### punctuation.semicolon_transition · Comma after a semicolon transition
existing, default off. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 2](https://www.grammarbook.com/punctuation/semicolons.asp)
Semicolon followed by however/therefore/nevertheless, no comma, then a parsed clause. Optional because source calls the comma preferable. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: The lamp fails; however, the door opens.
Probe “The lamp fails; however the door opens.” · 1/0/0 · — · — · —
### punctuation.colon_object · Colon between verb and list
existing, default off. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 2](https://www.grammarbook.com/punctuation/colons.asp)
Parsed verb immediately before colon followed by a comma list without a clause. Report verbs excluded. Optional. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: She needs three things: batteries, wire, and tools.
Probe “She needs: batteries, wire, and tools.” · 1/0/0 · — · — · —
### punctuation.its_contraction · Missing apostrophe in it’s
refined, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rules 5 and 8](https://www.grammarbook.com/punctuation/apostro.asp)
Also opening state with covered or progressive plus determiner. Follow-on finite verbs may block detection. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: Its rain collector failed.
Probe “Its raining.” · 2/0/0 · 1/0/0 · — · —
### punctuation.its_possessive · Possessive its
refined, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rules 5 and 8](https://www.grammarbook.com/punctuation/apostro.asp)
Known body parts, folding verbs, spatial prepositions or corroborating plural predicates. Unknown possessions are missed. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: It lost its battery.
Probe “It lost it's battery.” · 1/0/0 · 0/0/1 · — · 1/0/0
### punctuation.pronoun_possessive · Apostrophe in a possessive pronoun
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 8](https://www.grammarbook.com/punctuation/apostro.asp)
your/her/our/their plus apostrophe-s; supports straight and curly. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: The lamp is yours.
Probe “The lamp is your's.” · 1/0/0 · — · — · —
### punctuation.quote_period · Period outside a quotation
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 4](https://www.grammarbook.com/punctuation/quotes.asp)
Paired double quote immediately followed by period; skip numeric and already terminal interiors. Structured replacement relocates both characters. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: “I waited.”
Probe ““I waited”.” · 1/0/0 · — · — · —
### punctuation.quote_comma · Comma outside a quotation
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 4](https://www.grammarbook.com/punctuation/quotes.asp)
Paired double quote immediately followed by comma; already terminal interiors are left to redundant-terminal rules. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: “Wait,” she said.
Probe ““Wait”, she said.” · 1/0/0 · — · — · —
### punctuation.question_comma · Comma after a quoted question
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 5b](https://www.grammarbook.com/punctuation/quotes.asp)
A comma adjacent to a question mark and closing double quote. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: “Who?” she asked.
Probe ““Who?”, she asked.” · 1/0/0 · — · — · —
### punctuation.quote_unmatched · Unclosed double quotation
existing, default off. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rules 1 and 9](https://www.grammarbook.com/punctuation/quotes.asp)
Explicitly completed passage leaving a double quote open; continuing paragraph openings suppressed. Optional. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: “I waited.”
Probe ““I waited.” · 1/0/0 · — · — · —
### punctuation.delimiter · Unmatched or misnested delimiter
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Parentheses Rule 1; Brackets Rule 1 (pairing inference)](https://www.grammarbook.com/punctuation/parens.asp)
Stack of parentheses and brackets; correct wrong closing type or remove surplus closing. Append missing closers only in explicitly completed checks. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: She waited (by the door).
Probe “She waited (by the door].” · 1/0/0 · — · — · —
### punctuation.parenthesis_period · Period inside a sentence-ending aside
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Parentheses Rules 1 and 2a](https://www.grammarbook.com/punctuation/parens.asp)
Lowercase parenthetical aside after lowercase prose ending in period plus closing parenthesis; move period outside. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: She waited (by the door).
Probe “She waited (by the door.)” · 1/0/0 · — · — · —
### punctuation.hyphen_adverb · Hyphen after a clear adverb
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Hyphens Between Words Rule 3](https://www.grammarbook.com/punctuation/hyphens.asp)
Allowlisted unambiguous adverbs followed by hyphen and lowercase modifier; friendly/family are exempt. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: A friendly-looking machine waits.
Probe “A highly-advanced machine waits.” · 1/0/0 · — · — · —
### punctuation.hyphen_age · Hyphens in an age modifier
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Hyphens Between Words Rule 4](https://www.grammarbook.com/punctuation/hyphens.asp)
Digit or one–twelve, singular year old, then a small ordinary-noun inventory; normalize spaces/hyphens. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: The child is five years old.
Probe “A five year old child waits.” · 1/0/0 · — · — · —
### punctuation.hyphen_number · Hyphen in a compound number
existing, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Hyphens Between Words Rule 8](https://www.grammarbook.com/punctuation/hyphens.asp)
Lowercase spelled tens twenty–ninety plus one–nine, separated by one space. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: She counted twenty-three lamps.
Probe “She counted twenty three lamps.” · 1/0/0 · — · — · —
### punctuation.dash_spacing · Em dash spacing preference
existing, default off. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 3](https://www.grammarbook.com/punctuation/dashes.asp)
Only em dashes between word characters; explicit closed/spaced convention and optional suggestions required. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: She waits—silently.
Probe “She waits — silently.” · 1/2/0 · — · — · —
### punctuation.range_dash · En dash in a year range
existing, default off. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Hyphens Between Words Rule 6](https://www.grammarbook.com/punctuation/hyphens.asp)
Four-digit year hyphen range; optional en dash substitution. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: They lived there in 2100–2110.
Probe “They lived there in 2100-2110.” · 1/1/0 · — · — · —
### punctuation.ellipsis_count · Unusual ellipsis point count
refined, default off. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Definition; four-dot method; Rule 2](https://www.grammarbook.com/punctuation/ellipses.asp)
Two, five or more or four before a question mark. Four elsewhere can include a sentence period. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: “Well.... Perhaps.”
Probe ““Well.. perhaps.”” · 1/0/0 · — · — · —
### punctuation.ellipsis_form · Ellipsis representation preference
existing, default off. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Definition and spacing discussion](https://www.grammarbook.com/punctuation/ellipses.asp)
Exactly three periods to Unicode ellipsis or Unicode to dots only under explicit convention. Spaced points accepted without conversion. Rule and category independently enabled; permitted prose context. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: “Well… perhaps.”
Probe ““Well... perhaps.”” · 1/1/0 · — · — · —
### punctuation.spacing · Extra spaces in prose
refined, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 1](https://www.grammarbook.com/punctuation/spacing.asp)
Internal double spaces between letters. Post-punctuation spacing is optional. Tabs and table-like prose are excluded from the word check. Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference. Accepted example: She waits. He sleeps.
Probe “She waits.  He sleeps.” · 1/0/0 · 56/0/10 · 25/0/0 · 26/0/0
### punctuation.missing_period · Missing period in finalized prose
existing, default off. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 1](https://www.grammarbook.com/punctuation/periods.asp)
Explicitly finalized prose, five or more words, one finite parsed root with a subject, lowercase ending and no quotation/interruption marks. Optional. Rule and category independently enabled; permitted prose context. Live text, headings, fragments, quotations, ambiguous parses. Accepted example: The guard opens the heavy door.
Probe “The guard opens the heavy door” · — · — · — · —
### punctuation.hyphen_compound · Compound modifier
new, default on. [punctuation.py](../blue_book_engine/punctuation.py) · [tests](../tests/test_punctuation.py) · [Rule 1a](https://www.grammarbook.com/punctuation/hyphens.asp)
Number plus legged, winged or eyed before noun Predicates and existing hyphens
Probe “A four legged drone.” · — · — · — · 1/0/0
## Grammar (33)
### grammar.agreement · Subject and finite verb number
refined, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Basic Rule; Rules 1–6, 8b](https://www.grammarbook.com/grammar/subjectVerbAgree.asp)
Known number and finite morphology, explicit one of, direct relative subject, proximity coordination and plural positional inversion. Collective, conditional, compound and unknown readings can remain uncertain. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “The container of batteries are cold.” · 52/0/0 · 2/0/1 · 61/0/59 · 42/0/60
### grammar.existential · There is / there are
existing, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Basic Rule; Rules 1–6, 8b](https://www.grammarbook.com/grammar/subjectVerbAgree.asp)
There plus be plus a numeral and known plural count noun; no lists or units. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “There was three guards outside.” · 16/0/0 · — · — · —
### grammar.participle · Perfect auxiliary and participle
existing, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Present, past, and participle discussion](https://www.grammarbook.com/blog/verbs/irregular-verbs/)
Parsed auxiliary attached to a listed irregular past form. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “She had wrote the warning.” · 42/0/5 · 1/0/0 · — · 1/0/0
### grammar.modal_base · Base form after a modal
existing, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Present, past, and participle discussion](https://www.grammarbook.com/blog/verbs/irregular-verbs/)
Adjacent modal and a verified inflected verb with an auxiliary dependency. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “The robot can moves independently.” · 16/0/0 · 1/0/0 · — · —
### grammar.do_base · Base form after do
existing, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Present, past, and participle discussion](https://www.grammarbook.com/blog/verbs/irregular-verbs/)
Do auxiliary with a verified inflected main verb, allowing not. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “She didn't went outside.” · 16/0/0 · — · — · —
### grammar.progressive · Progressive participle
existing, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Present, past, and participle discussion](https://www.grammarbook.com/blog/verbs/irregular-verbs/)
Be followed by a bounded base action verb and a directional phrase; suppress passive ambiguity. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “He is walk toward the hatch.” · 16/0/0 · — · — · —
### grammar.subject_case · Subject pronoun case
refined, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Rules 1, 4, 10](https://www.grammarbook.com/grammar/pronoun.asp)
Excludes nonfinite subject-like objects of causative and perception verbs. Embedded finite misparses remain possible. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “Him and Jill enter the room.” · 16/5/0 · — · — · —
### grammar.object_case · Object pronoun case
refined, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Rules 1, 4, 10](https://www.grammarbook.com/grammar/pronoun.asp)
Excludes comparison objects after than/as. Coordinated ellipsis remains uncertain. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “The robot follows Jeffrey and I.” · 16/0/0 · — · — · —
### grammar.reflexive · Local reflexive agreement
existing, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Rules 1, 4, 10](https://www.grammarbook.com/grammar/pronoun.asp)
Explicit I/we/he/she/it subject and direct reflexive object; accept singular they variants. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “The robots repair itself.” · 16/0/0 · — · — · —
### grammar.who_subject · Who and whoever as subjects
existing, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Rules 1–2](https://www.grammarbook.com/blog/whowhomwhoeverwhomever/whoever-vs-whomever/)
Whom or whomever parsed as subject immediately before a finite predicate. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “Whomever needs it may enter.” · 16/0/0 · — · — · —
### grammar.whom_formal · Formal whom after a preposition
existing, default off. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Subject and object discussion](https://www.grammarbook.com/grammar/whoVwhom.asp)
Preposition plus who followed by a question auxiliary; optional formality review. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “To who does it belong?” · 10/0/0 · — · — · —
### grammar.comparison · Double comparison
existing, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Rule 5: comparative and superlative degrees](https://www.grammarbook.com/grammar/adjAdv.asp)
More/most immediately before bounded comparative/superlative adjectives. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “This is the most fastest robot.” · 0/0/16 · — · — · —
### grammar.article · A or an by sound
existing, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [A versus an: sound discussion](https://www.grammarbook.com/blog/pronouns/in-print-is-forever/)
Small pronunciation lexicon and unambiguous initialisms only. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “She waits a hour.” · 16/0/0 · 2/0/0 · 1/0/24 · 2/0/24
### grammar.demonstrative · Demonstrative number
existing, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Singular and plural demonstratives](https://www.grammarbook.com/blog/adjectives-adverbs/thisthatthesethose-demonstrative-adjectives/)
Adjacent demonstrative and known count noun; exclude noun compounds. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “This machines are broken.” · 16/0/0 · — · — · —
### grammar.could_have · Could have, not could of
refined, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Rules 1, 3](https://www.grammarbook.com/grammar/probPrep.asp)
Modal of followed by known participle, including bounded irregular and regular additions. Unknown participles and protected dialogue can be missed. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “She could of repaired it.” · 16/0/5 · 1/0/0 · 3/0/1 · 4/0/0
### grammar.should_have · Should have, not should of
refined, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Rules 1, 3](https://www.grammarbook.com/grammar/probPrep.asp)
Modal of followed by known participle, including bounded irregular and regular additions. Unknown participles and protected dialogue can be missed. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “She should of repaired it.” · 16/0/0 · — · 4/0/1 · 8/0/0
### grammar.would_have · Would have, not would of
refined, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Rules 1, 3](https://www.grammarbook.com/grammar/probPrep.asp)
Modal of followed by known participle, including bounded irregular and regular additions. Unknown participles and protected dialogue can be missed. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “She would of repaired it.” · 16/0/0 · — · 11/0/5 · 13/0/1
### grammar.parallel · Gerund list parallelism
existing, default off. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Rule 5](https://www.grammarbook.com/grammar/effWrite.asp)
Two gerunds followed by and to plus base verb; explanation only because intent may differ. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “She enjoys reading, writing, and to swim.” · 10/0/0 · — · — · —
### grammar.double_negative · Review negative concord
existing, default off. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Negative concord and deliberate negation discussion](https://www.grammarbook.com/blog/definitions/i-cant-not-write-this/)
Do not have no plus a known plural noun; optional, dialogue separately opt-in. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “I don't have no batteries.” · 10/0/0 · — · — · —
### grammar.fragment · Review dependent-clause fragment
existing, default off. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Rule 8](https://www.grammarbook.com/grammar/effWrite.asp)
Completed narration with preposition or short adjective-noun shape and no finite main clause. Excludes detected imperatives. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “Because the door opens.” · 10/0/0 · — · — · —
### grammar.redundant_at · Redundant final at
existing, default off. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Rules 1, 3](https://www.grammarbook.com/grammar/probPrep.asp)
Where is/are pronoun at question only; optional voice-sensitive suggestion. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “Where is she at?” · 10/0/0 · — · — · —
### grammar.their · Their / there / they're
refined, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Meaning and Usage sections](https://www.grammarbook.com/blog/pronouns/their-there-theyre/)
Progressive destination frame including quotation openings. Gerund subjects remain valid. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “Their going to the tower.” · 16/0/0 · — · — · —
### grammar.your · Your / you're
refined, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [You're, Your](https://www.grammarbook.com/homonyms/youre-your.asp)
Also opening Your going to + selected infinitives. A gerund subject must be distinguished from progressive speech. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “Your holding the wrong container.” · 16/0/5 · 0/0/1 · — · —
### grammar.then_than · Then / than
refined, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Than, Then](https://www.grammarbook.com/homonyms/than-then.asp)
Bounded comparative and noun or possessive target. Temporal then without a target remains acceptable. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “The box is larger then the other one.” · 16/0/0 · 0/0/1 · — · 1/0/0
### grammar.to_too · To / too / two
refined, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Difference Between To and Too](https://www.grammarbook.com/blog/spelling/to-vs-too-vs-two/)
Includes two in the excess adjective plus infinitive frame. Quantities and direction remain unaltered. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “The box is to heavy to move.” · 16/0/0 · — · — · —
### grammar.reflexive_case · Reflexive without a local antecedent
existing, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Rule 10](https://www.grammarbook.com/grammar/pronoun.asp)
Please give/send/bring ... to myself imperative only. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “Please give the container to myself.” · 16/0/0 · — · — · —
### grammar.fused · Fused independent clauses
refined, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Independent clause definition](https://www.grammarbook.com/grammar/clause-phrase.asp)
Pronoun-led complements after a short intransitive list. Excludes event dependencies such as when. Noun-led boundary recovery remains open. Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.
Probe “The door opens she enters.” · 16/0/5 · — · — · 1/0/0
### grammar.passed · Passed or past
new, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Passed or past](https://www.grammarbook.com/homonyms/passed-past.asp)
Finite walk, run or drive followed by passed and a determiner Separate events and passive readings
Probe “She ran passed a pier.” · — · — · — · 1/0/0
### grammar.supposed · Supposed to
new, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Supposed to](https://www.grammarbook.com/homonyms/suppose-to.asp)
Be plus suppose to and infinitive Active suppose
Probe “You are suppose to wait.” · — · 1/0/0 · — · 1/0/0
### grammar.lose · Loose or lose
new, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Loose or lose](https://www.grammarbook.com/homonyms/loose-lose.asp)
Modal plus loose and an idiom of loss Literal release
Probe “We might loose sight of land.” · — · — · — · 1/0/0
### grammar.affect · Affect or effect
new, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Affect or effect](https://www.grammarbook.com/homonyms/affect-effect.asp)
Modal effect followed by an existing concrete system Creating a result or change
Probe “It might effect our equipment.” · — · — · — · —
### grammar.whose · Whose or who’s
new, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Whose or who’s](https://www.grammarbook.com/homonyms/whos-whose.asp)
Question with progressive and object or possessive inversion Indirect questions and gerunds
Probe “Whose wearing my hat?” · — · — · — · 1/0/0
### grammar.were · Were or we’re
new, default on. [grammar.py](../blue_book_engine/grammar.py) · [tests](../tests/test_grammar.py) · [Contractions](https://www.grammarbook.com/punctuation/apostro.asp)
Standalone progressive statement without subject Inverted questions and intentional voice
Probe “Were going home.” · — · — · — · —
## Dialogue (12)
### dialogue.tag_punctuation · Comma before a following speech tag
refined, default on. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · [Dialogue tags](https://www.grammarbook.com/punctuation/quotes.asp)
Period plus explicit speaker and speech verb. Repair pronoun case in the same command. Non-prose excluded; ambiguous semantics are not resolved.
Probe ““I understand.” she says.” · 24/0/0 · 1/0/0 · 24/0/2 · 28/0/3
### dialogue.tag_capitalization · Lowercase pronoun in a speech tag
refined, default on. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · [Dialogue capitalization](https://jenniadlima.naiwe.org/dialogue-and-action-tags/)
Capitalized pronoun after question, exclamation or comma and speech verb. Names retain capitals. Non-prose excluded; ambiguous semantics are not resolved.
Probe ““Ready?” She asks.” · 24/0/0 · 1/0/0 · — · 1/0/0
### dialogue.beat_punctuation · Separate an independent action beat
refined, default on. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · [Action beats](https://jenniadlima.naiwe.org/dialogue-and-action-tags/)
Comma before recognized physical action. Convert to a sentence boundary and capitalize the pronoun. Non-prose excluded; ambiguous semantics are not resolved.
Probe ““Ready,” she closes the door.” · 24/0/0 · 1/0/0 · — · —
### dialogue.beat_capitalization · Capitalize an independent action beat
refined, default on. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · [Action beats](https://jenniadlima.naiwe.org/dialogue-and-action-tags/)
Lowercase pronoun before independent physical action after terminal punctuation. Non-prose excluded; ambiguous semantics are not resolved.
Probe ““Ready?” she opens the door.” · 24/0/0 · — · — · 0/0/1
### dialogue.opening · Capitalize an attributed full quotation
refined, default on. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · [Dialogue capitalization](https://www.grammarbook.com/punctuation/quotes.asp)
Lowercase opening after attribution and comma. Suppress potential interruptions even with a misplaced period. Non-prose excluded; ambiguous semantics are not resolved.
Probe “Jill says, “hello.”” · — · — · — · —
### dialogue.resumption · Continued dialogue capitalization
existing, default on. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · [Interrupted dialogue](https://www.grammarbook.com/punctuation/quotes.asp)
Limited capitalized pronouns following a comma-delimited attribution. Names and I excluded. Non-prose excluded; ambiguous semantics are not resolved.
Probe ““I thought,” she says, “You were leaving.”” · — · — · — · —
### dialogue.tags_after · Review tags after dialogue
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Known speech verb following a closed quote. Conventional usage may be intentional. Non-prose excluded; ambiguous semantics are not resolved.
Probe ““Ready,” Jill says.” · — · — · — · —
### dialogue.tags_before · Review tags before dialogue
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Explicit speaker and speech verb before a comma and quotation. Non-prose excluded; ambiguous semantics are not resolved.
Probe “Jill says, “Ready.”” · — · — · — · —
### dialogue.tags_interrupt · Preserve uninterrupted speech
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Following tag plus comma and reopened quotation. Speaker continuity is inferred. Non-prose excluded; ambiguous semantics are not resolved.
Probe ““I thought,” she says, “you were leaving.”” · — · — · — · —
### dialogue.repeated_tags · Repeated speech tags
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Three or more apparent attributions in a paragraph. Ambiguous verbs can overcount. Non-prose excluded; ambiguous semantics are not resolved.
Probe ““One,” she says. “Two,” she says. “Three,” she says.” · — · — · — · —
### dialogue.beats_before · Prefer action before dialogue
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Following speech attribution. No missing action is inferred. Non-prose excluded; ambiguous semantics are not resolved.
Probe ““Ready,” Jill says.” · — · — · — · —
### dialogue.speakers · Review explicit speaker changes
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Two or more distinct capitalized tag subjects unless recognized pronouns. Aliases and attribution ambiguity remain. Non-prose excluded; ambiguous semantics are not resolved.
Probe ““Yes,” Jill says. “No,” Jeffrey replies.” · — · — · — · —
## Style (25)
### style.filter · Filter words
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Configured perception or cognition verb plus complement or participial object in context mode. Literal perception may be essential. Non-prose excluded; ambiguous semantics are not resolved.
Probe “Jeffrey sees a robot standing beside the door.” · — · — · — · —
### style.weasel · Hedges and uncertainty
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Configured hedge phrase, excluding configured exceptions. Uncertainty can be meaningful. Non-prose excluded; ambiguous semantics are not resolved.
Probe “Perhaps the signal will return.” · 8/0/0 · — · — · —
### style.filler · Qualifiers
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Configured phrase and contextual intensity subset, or strict matching. Temporal just is guarded. Non-prose excluded; ambiguous semantics are not resolved.
Probe “The robot is very tall.” · 8/0/0 · — · — · —
### style.passive · Passive voice
refined, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Passive auxiliary and participle. Selected states and supposed to are suppressed. State versus action remains ambiguous. Non-prose excluded; ambiguous semantics are not resolved.
Probe “The container is opened by Jeffrey.” · — · — · — · —
### style.speech_adverb · Speech-tag adverbs
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Parsed adverb attached to a speech verb. Lexical ambiguity remains. Non-prose excluded; ambiguous semantics are not resolved.
Probe ““Leave,” she says angrily.” · — · — · — · —
### style.action_adverb · Action-verb adverbs
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Parsed adverb attached to a non-speech verb. Includes locative and temporal adverbs. Non-prose excluded; ambiguous semantics are not resolved.
Probe “She walks slowly.” · — · — · — · —
### style.ly_adverb · Adverbs ending in -ly
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Adverb tag plus ly ending. Other adverbs are outside this pattern. Non-prose excluded; ambiguous semantics are not resolved.
Probe “She walks slowly.” · — · — · — · —
### style.stacked_adverbs · Consecutive adverbs
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Adjacent parsed adverbs. Fixed phrases may also match. Non-prose excluded; ambiguous semantics are not resolved.
Probe “She walks very slowly.” · — · — · — · —
### style.intensifier · Intensifying adverbs
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Small lexical degree list. Context can justify the degree. Non-prose excluded; ambiguous semantics are not resolved.
Probe “She is really tired.” · — · — · — · —
### style.redundant_adverb · Potentially redundant adverbs
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Selected fixed verb-adverb pairs. Inflected variants can escape. Non-prose excluded; ambiguous semantics are not resolved.
Probe “They whisper quietly.” · — · — · — · —
### style.redundancy · Redundant expressions
refined, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Configured repeated meanings, including small little. Emphasis may be intentional. Non-prose excluded; ambiguous semantics are not resolved.
Probe “She will return back.” · 8/0/0 · — · — · —
### style.duplicate · Consecutive duplicate words
refined, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Adjacent equal tokens except had and that. Repeated qualifiers and negatives can be review-only. Non-prose excluded; ambiguous semantics are not resolved.
Probe “She opens the the door.” · 8/0/0 · 53/0/2 · 30/0/0 · 31/0/0
### style.repetition · Nearby distinctive words
existing, default off. [repetition.py](../blue_book_engine/repetition.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Single word, frequency and distance thresholds. Excludes short, ignored or protected terms. Non-prose excluded; ambiguous semantics are not resolved.
Probe “The container opens. A container falls. Another container breaks.” · — · — · — · —
### style.phrase_repetition · Repeated phrases
existing, default off. [repetition.py](../blue_book_engine/repetition.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Three-token groups or configured expressions in the document window. Single-paragraph provider uses local counts. Non-prose excluded; ambiguous semantics are not resolved.
Probe “The metal container opens. The metal container falls.” · — · — · — · —
### style.openings · Repeated sentence openings
existing, default off. [repetition.py](../blue_book_engine/repetition.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Two-token sentence starts clustered over configured windows. Deliberate parallelism is valid. Non-prose excluded; ambiguous semantics are not resolved.
Probe “She opens doors. She opens boxes. She opens hatches.” · — · — · — · —
### style.weak · Indirect verb constructions
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Selected onset, ability and attempt phrases. Removing modality can change events. Non-prose excluded; ambiguous semantics are not resolved.
Probe “Jeffrey begins to walk.” · 8/0/0 · — · — · —
### style.length · Sentence length and complexity
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Completed sentence exceeding word, clause or dependency-depth limits. Parsing errors can distort counts. Non-prose excluded; ambiguous semantics are not resolved.
Probe “She opens the door and walks into the silent empty room.” · — · — · — · —
### style.fragment · Complete narration preference
refined, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Completed narration with preposition or short adjective-noun shape and no finite main clause. Excludes detected imperatives. Non-prose excluded; ambiguous semantics are not resolved.
Probe “A large metal container beside the door.” · — · — · — · —
### style.contractions · Contraction opportunities
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Explicit mapping before a following word. Emphasis and stranded forms require judgment. Non-prose excluded; ambiguous semantics are not resolved.
Probe “They are not leaving.” · — · — · — · —
### style.avoid_contractions · Expanded forms preferred
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Inverse contraction mapping. Ambiguous abbreviations and dialect need review. Non-prose excluded; ambiguous semantics are not resolved.
Probe “They aren't leaving.” · — · — · — · —
### style.tense · Local coordinated tense
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Coordinated finite verbs with different tenses under an explicit target. Earlier-event markers suppress some candidates. Non-prose excluded; ambiguous semantics are not resolved.
Probe “Jeffrey opens the door and walked inside.” · — · — · — · —
### style.emotion · Direct emotional descriptions
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Third-person pronoun plus selected linking verb and emotion adjective. No action is fabricated. Non-prose excluded; ambiguous semantics are not resolved.
Probe “She feels nervous.” · — · — · — · —
### style.cliche · Configured clichés
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Fixed familiar expressions. Original or literal readings can be valid. Non-prose excluded; ambiguous semantics are not resolved.
Probe “The metal is cold as ice.” · — · — · — · —
### style.wordiness · Potentially wordy phrases
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Fixed indirect expressions. Some carry intentional emphasis. Non-prose excluded; ambiguous semantics are not resolved.
Probe “She waits in order to see.” · — · — · — · —
### style.exclamations · Repeated exclamation marks
existing, default off. [fiction.py](../blue_book_engine/fiction.py) · [tests](../tests/test_fiction.py) · dictionary or editorial convention
Runs of at least two exclamation marks. Repetition may be expressive. Non-prose excluded; ambiguous semantics are not resolved.
Probe “Run!!” · — · — · — · —
## No measured TP in these columns
commas.series, commas.appositive, commas.subject, commas.verb_object, commas.preposition_object, commas.modifier, punctuation.missing_period, grammar.comparison, grammar.affect, grammar.were, dialogue.opening, dialogue.resumption, dialogue.tags_after, dialogue.tags_before, dialogue.tags_interrupt, dialogue.repeated_tags, dialogue.beats_before, dialogue.speakers, style.filter, style.passive, style.speech_adverb, style.action_adverb, style.ly_adverb, style.stacked_adverbs, style.intensifier, style.redundant_adverb, style.repetition, style.phrase_repetition, style.openings, style.length, style.fragment, style.contractions, style.avoid_contractions, style.tense, style.emotion, style.cliche, style.wordiness, style.exclamations

## Deferred metadata without switches
- commas.adjectives · Coordinate adjectives
- commas.geography · City and state boundaries
- commas.degree · Degrees following names
- commas.contrast · Contrasting expressions
- commas.because · Meaning-sensitive because clauses
- commas.too · Supplementary too
- commas.examples · Terms introducing examples
- commas.etc · Et cetera boundaries
- punctuation.possession · Possession
- punctuation.quote_nesting · Quote Nesting
- punctuation.lexical_hyphens · Lexical Hyphens
- punctuation.slashes · Slashes
- punctuation.colon_capitalization · Colon Capitalization
- punctuation.quote_scope · Quote Scope
- punctuation.dash_pairing · Dash Pairing
