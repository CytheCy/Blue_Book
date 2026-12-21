# Stage 3 comma reference

**Follow-up:** The lighthouse manual test exposed missed unnecessary commas. The current catalog has 18 patterns, 14 enabled by default; [see the correction report](comma-checker-fix.md). Counts, defaults and measurements below describe the initial Stage 3 delivery.

Verified 2026-12-06 against [GrammarBook: Commas](https://www.grammarbook.com/punctuation/commas.asp). All explanations and examples here are original. This is restricted coverage, not a complete implementation of the source.

The JSON inventory has schema version 1 and catalog version 3.0.0. Identifiers are permanent settings keys. Deferred entries are excluded from the executable registry and sidebar. Fields describe obligation, conditions, exceptions, source provenance, default settings, qualitative confidence and limitations. Future categories can use the same schema.

Confidence is a rule policy, not a measured probability: definite uses constrained lexical punctuation evidence; probable uses parsed syntax with contextual uncertainty; optional expresses convention or intentional-rhythm uncertainty. The inherited numeric spelling confidence field remains for compatibility but is not displayed or interpreted for comma findings. No low-confidence findings are emitted in this version; the suppression setting is reserved for providers that do emit them.

## Implemented patterns

All 15 providers are partial implementations of their source principles. Optional suggestions are hidden globally by default; serial convention defaults to accepting either. Narration and dialogue checks default on.

### commas.compound — Independent clauses joined by a coordinator

Two clauses with their own subjects and finite predicates need separation before their joining conjunction.

Reference: Rule 3b; verified 2026-12-06.
Detection: Require coordinated finite predicates with distinct parsed subjects. Suppress when either clause is four words or fewer.
Exceptions: Short closely related clauses may omit the comma.
Default: enabled; conditional; severity warning.
Holdout (all rules/options on): TP 1, FP 0, FN 0; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: The sentinel opens the heavy gate and the children run into the courtyard.
Accepted comparison: The sentinel opens the heavy gate and walks into the courtyard.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.splice — Comma between independent statements

A comma alone usually cannot join two independent statements.

Reference: Rule 3a; verified 2026-12-06.
Detection: For a single comma, parse both candidate statements through the shared cache. Require independent roots and subjects with no subordinators. Suggest only a semicolon; no invented conjunction.
Exceptions: Deliberate rhetoric and dialogue may use splices.
Default: disabled; conditional; severity warning.
Holdout (all rules/options on): TP 2, FP 1, FN 0; precision 0.6666666666666666. These samples are too small for per-rule guarantees.
Example to review: The guard was tired, he was hungry.
Accepted comparison: The guard was tired, but he kept walking.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.intro_clause — Introductory dependent clause

Separate a preceding dependent clause from the main statement.

Reference: Rule 4a; verified 2026-12-06.
Detection: Require an initial marked adverbial clause, its own subject, a later main subject and a finite main predicate. If a semicolon occupies the comma position, the correction replaces it. For example, “Although I tried; I failed.” becomes “Although I tried, I failed.”
Exceptions: Trailing dependent clauses generally need no separating comma.
Default: enabled; conditional; severity warning.
Holdout (all rules/options on): TP 1, FP 0, FN 1; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: When the lights fail we light candles.
Accepted comparison: We light candles when the lights fail.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.intro_phrase — Introductory participial phrase

A substantial introductory modifier can be separated from the main clause.

Reference: Rule 4a; verified 2026-12-06.
Detection: Require a parsed initial participial modifier of at least five tokens, followed by the main subject. Optional only.
Exceptions: Brief phrases and many prepositional openings permit omission.
Default: disabled; conditional; severity warning.
Holdout (all rules/options on): TP 1, FP 0, FN 0; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: Smiling at the nervous children he opened the gate.
Accepted comparison: Smiling at the nervous children, he opened the gate.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.serial — Serial comma convention

A final list separator may follow the selected manuscript convention.

Reference: Rule 1; verified 2026-12-06.
Detection: Require noun coordination with an earlier comma. Apply only the selected convention and show as optional. No missing internal list separator inference.
Exceptions: Either convention is accepted by default; complex grouped items need interpretation.
Default: enabled; stylistic; severity suggestion.
Holdout (all rules/options on): TP 2, FP 0, FN 0; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: She gathers copper, silver and gold.
Accepted comparison: She gathers copper, silver, and gold.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.supplement — Closing supplementary comma

An explicitly opened supplementary relative clause needs a closing boundary.

Reference: Rule 5a; verified 2026-12-06.
Detection: Require an existing opening comma, a parsed who/which relative clause and a later finite predicate. Supply only the closing comma.
Exceptions: Essential relative clauses must retain their meaning.
Default: enabled; conditional; severity warning.
Holdout (all rules/options on): TP 1, FP 0, FN 0; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: The machine, which was damaged stopped.
Accepted comparison: The machine that was damaged stopped.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.address — Direct address boundary

A clearly addressed person is separated from the surrounding statement.

Reference: Rule 7; verified 2026-12-06.
Detection: Suggest a terminal proper name attached as an adverbial to a subjectless imperative, or an explicit vocative dependency. Never infer address from capitalization alone.
Exceptions: Names can instead be subjects, objects, or labels.
Default: disabled; conditional; severity warning.
Holdout (all rules/options on): TP 1, FP 0, FN 0; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: Listen carefully Mara.
Accepted comparison: Mara listens carefully.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.response — Introductory response word

Separate an independent opening response from the statement that follows.

Reference: Rule 6a; verified 2026-12-06.
Detection: Recognize a small set of opening response words followed by a personal pronoun. No standalone word or noun-determiner inference.
Exceptions: No can determine a noun; well can describe an action; punctuation affects rhythm.
Default: enabled; conditional; severity warning.
Holdout (all rules/options on): TP 4, FP 0, FN 0; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: Yes I can hear you.
Accepted comparison: No lantern survived.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.transition — Introductory transition

Separate a clear sentence transition from the following statement.

Reference: Rule 6b; verified 2026-12-06.
Detection: Recognize a small set of initial transitions followed by a pronoun or article. Suppress degree however.
Exceptions: However can introduce a degree construction.
Default: enabled; conditional; severity warning.
Holdout (all rules/options on): TP 2, FP 0, FN 0; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: However the guard was awake.
Accepted comparison: However hard she tried, it stayed shut.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.tag_before — Quotation before speech attribution

A declarative quotation preceding an attribution takes a comma inside its closing quotation mark.

Reference: Rule 12b; verified 2026-12-06.
Detection: Recognize matched straight/curly quotation plus a restricted pronoun/name and speech verb. Insert or replace a final period with a comma; preserve question, exclamation, dash and ellipsis endings.
Exceptions: Questions and exclamations retain their marks; action beats form separate statements.
Default: enabled; conditional; severity warning.
Holdout (all rules/options on): TP 3, FP 0, FN 0; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: “I found the key” she said.
Accepted comparison: “I found the key.” She smiled.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.tag_after — Speech attribution before quotation

A speech attribution introducing a multiword direct quotation takes a comma.

Reference: Rule 12a; verified 2026-12-06.
Detection: Recognize a restricted subject and speech verb immediately introducing a matched quotation of at least two words.
Exceptions: One-word quotations permit omission; embedded quotations and titles differ.
Default: enabled; conditional; severity warning.
Holdout (all rules/options on): TP 2, FP 0, FN 0; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: She said “We can leave now.”
Accepted comparison: She said that “we can leave now.”
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.subject — Comma between simple subject and predicate

Keep a simple subject directly attached to its predicate unless an intervening construction needs boundaries.

Reference: Rule 3c / 5a (structural inference); verified 2026-12-06.
Detection: Require one comma immediately between a simple parsed subject and root finite predicate. Inferred structural advice, disabled by default; the cited source discusses connected predicates and supplementary exceptions rather than stating this exact prohibition.
Exceptions: Parentheticals, supplements and deliberate pauses can justify punctuation.
Default: disabled; conditional; severity warning.
Holdout (all rules/options on): TP 0, FP 0, FN 1; precision None. These samples are too small for per-rule guarantees.
Example to review: The robot, stops beside the hatch.
Accepted comparison: The robot, which was broken, stopped.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.date — Month-day-year boundaries

Separate the year in a full month-day-year date and close it within a continuing sentence.

Reference: Rule 8; verified 2026-12-06.
Detection: Recognize spelled-out English month, day digits and four-digit year. Add missing year boundaries in one transaction when lowercase prose follows.
Exceptions: Month-year and day-month-year dates follow different conventions.
Default: enabled; conditional; severity warning.
Holdout (all rules/options on): TP 4, FP 0, FN 0; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: On March 12 2140 the ship vanished.
Accepted comparison: In March 2140 the ship vanished.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.suffix — Closing name-suffix comma

When a name suffix has an opening comma, close it before the statement continues.

Reference: Rule 10; verified 2026-12-06.
Detection: Require an opening comma before Jr./Sr., then a short allowlist of continuing predicates. Add the closing comma.
Exceptions: A name with no comma before Jr. or Sr. is acceptable.
Default: enabled; conditional; severity warning.
Holdout (all rules/options on): TP 1, FP 0, FN 0; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: Dorian Vale, Jr. arrived.
Accepted comparison: Dorian Vale Jr. arrived.
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

### commas.tag_question — Statement followed by tag question

Separate a statement from its appended confirmation question.

Reference: Rule 13; verified 2026-12-06.
Detection: Recognize a contracted negative auxiliary plus pronoun and question mark. Probable only, disabled by default.
Exceptions: Embedded questions and elliptical dialogue can be ambiguous.
Default: disabled; conditional; severity warning.
Holdout (all rules/options on): TP 1, FP 0, FN 0; precision 1.0. These samples are too small for per-rule guarantees.
Example to review: He is ready isn’t he?
Accepted comparison: He is ready, isn’t he?
Limitations: Restricted patterns only; context and author intent can override syntax. No claim of full source-rule coverage.

## Deferred inventory

- commas.series (Rule 1): Missing list separators. Compound expressions and unmarked noun groups can be ambiguous.
- commas.adjectives (Rule 2): Coordinate adjectives. Cumulative modifiers have an ordered relationship.
- commas.appositive (Rule 5b): Supplementary appositives. Identification depends on author knowledge and context.
- commas.geography (Rule 9): City and state boundaries. Reliable geographic identification requires a location lexicon.
- commas.degree (Rule 11): Degrees following names. Abbreviations and titles need reliable name recognition.
- commas.contrast (Rule 14): Contrasting expressions. Ordinary negation and connected predicates are different constructions.
- commas.because (Rule 3d): Meaning-sensitive because clauses. Syntax does not resolve intended negation or motivation.
- commas.too (Rule 6c): Supplementary too. Sentence-final too generally needs no comma.
- commas.examples (Rule 15a): Terms introducing examples. Including is often integrated rather than supplementary.
- commas.etc (Rule 15b): Et cetera boundaries. Sentence boundaries and abbreviation parsing need special handling.

Other sections accounted for: 3c supplies shared-predicate suppression; 4b supplies trailing-clause suppression; 5b identification is deferred; 12c supplies embedded-quotation suppression; 12d preserves question marks. Rule 4a infinitive/prepositional openings, 5a fully missing pairs, 6b internal interruptions, 7 general initial/middle address, 8 incomplete dates, 10 suffixes beyond the allowlist and 12a interrupted quotations are deferred. General comma removal between verb/object, auxiliary/verb and preposition/object lacks verified guidance on this primary page and is not implemented.

Nested quotations, cross-paragraph dialogue state, multiword names in attribution, quotation continuation across attribution, semantic contrasts, ambiguous list grouping and appositive essentiality remain limitations. No fragment checker, broader Dialogue category or Stage 4 behavior is supplied.
