# Punctuation rule reference — Stage 4

Primary source: [GrammarBook punctuation index](https://www.grammarbook.com/punctuation_rules.asp). All thirteen linked punctuation sections were retrieved and reviewed on 2026-12-06. Metadata stores actual URLs and exact sections. Explanations and examples below are original. These are restricted pattern implementations, not exhaustive coverage of the book. Mandatory/conditional/stylistic describes the source principle; finding confidence and default enablement are separate.

## Shared policy

The library’s `completed=True` opts into finalized checks. The desktop defers these checks while you edit a paragraph, even if you pause typing. Leaving the edited paragraph allows the checks to run. Moving the cursor back into unchanged text keeps the findings visible. A following nonempty paragraph supplies the required boundary, unless it starts with an opening quotation that could continue dialogue. Open cross-paragraph parentheses are retained as boundary context. The final manuscript paragraph remains conservative.

Markdown headings, bullets, numbered lists, blockquotes, fenced/code paragraphs, links, URLs, common file extensions and paths bypass patterns. This coarse policy sacrifices recall. Unknown mathematical or programming notation outside those forms may still be mistaken for prose. Single quotation/apostrophe nesting, semantic quotation scope, and ambiguous lexical compounds are deferred. Ordinary apostrophes and nested valid quotations are accepted without broad normalization.

Definite findings require an exact lexical pattern or restricted parser evidence. Confidence is qualitative and uncalibrated. All optional patterns require their own enabled switch and Show optional suggestions. Both accepted dash conventions and three/four-dot ellipses remain valid by default.

## punctuation.period_abbreviation — Duplicate abbreviation period

An abbreviation’s final period also closes a statement.

Source: [The Blue Book of Grammar and Punctuation — Periods](https://www.grammarbook.com/punctuation/periods.asp) — Rule 2; verified 2026-12-06.

Status: partial. Classification: mandatory. Default: enabled. Severity: warning.

Detection: Allowlisted titles, suffixes, etc. and capital initials immediately followed by exactly two dots.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: Dr. Vale weighs 3.5 kilograms.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: He called Dr.. Vale.

Accepted example: Dr. Vale weighs 3.5 kilograms.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.question_period — Period after a question mark

A question mark already closes the question; a second period is redundant.

Source: [The Blue Book of Grammar and Punctuation — Question Marks](https://www.grammarbook.com/punctuation/qMarks.asp) — Rule 2a; verified 2026-12-06.

Status: partial. Classification: mandatory. Default: enabled. Severity: warning.

Detection: A question mark immediately followed by exactly one period; trailing ellipses are exempt.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: Who called?

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: Who called?.

Accepted example: Who called?

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.direct_question — Direct question ending in a period

An explicit interrogative normally ends with a question mark. Fiction can use rhetorical demands, so this is an optional review.

Source: [The Blue Book of Grammar and Punctuation — Question Marks](https://www.grammarbook.com/punctuation/qMarks.asp) — Rules 1 and 3b; verified 2026-12-06.

Status: partial. Classification: conditional. Default: disabled. Severity: suggestion.

Detection: Question-word plus auxiliary word order ending with a period. Review only; rhetorical demands are accepted.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: She knows where you are going.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: Where are you going.

Accepted example: She knows where you are going.

Holdout: TP 1, FP 0, FN 1; precision 1.0, recall 0.5. No annotated positive means precision is unmeasured, not perfect.

## punctuation.indirect_question — Indirect question ending

A reported question is usually a statement. Character voice may instead make the whole utterance a question.

Source: [The Blue Book of Grammar and Punctuation — Question Marks](https://www.grammarbook.com/punctuation/qMarks.asp) — Rule 3a; verified 2026-12-06.

Status: partial. Classification: conditional. Default: disabled. Severity: suggestion.

Detection: Pronoun subject plus ask/wonder and an embedded question ending in ?. Review only.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: Where is he going?

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: She asks where he is going?

Accepted example: Where is he going?

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.exclamation_period — Period after an exclamation

An exclamation point supplies the terminal mark without an added period.

Source: [The Blue Book of Grammar and Punctuation — Exclamation Points](https://www.grammarbook.com/punctuation/exclaim.asp) — Rule 2; verified 2026-12-06.

Status: partial. Classification: mandatory. Default: enabled. Severity: warning.

Detection: An exclamation immediately followed by exactly one period; trailing ellipses are exempt.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: Run!!

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: Run!.

Accepted example: Run!!

Holdout: TP 2, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.exclamation_comma — Comma after an exclamation

An exclamation replaces a dialogue comma before an attribution.

Source: [The Blue Book of Grammar and Punctuation — Exclamation Points](https://www.grammarbook.com/punctuation/exclaim.asp) — Rule 2; verified 2026-12-06.

Status: partial. Classification: mandatory. Default: enabled. Severity: warning.

Detection: A comma adjacent to the final exclamation and closing double quote.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: “Run!” She opened the gate.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: “Run!,” she shouted.

Accepted example: “Run!” She opened the gate.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.comma_semicolon — Adjacent comma and semicolon

The live checker detects `,;` and `;,` in prose. This warning is enabled by default under Semicolons and works independently of the comma checker. The check uses the existing prose and dialogue filters.

The checker marks only the character it suggests removing. In “Although I tried,; I failed.” the opening clause depends on the main clause, so the correction removes the semicolon. In “I tried,; I failed.” both clauses can stand alone, so it removes the comma. If the parser cannot establish two independent statements, the suggestion favors the comma. Complex lists and incomplete sentences may need manual review.

This check infers that the marks are alternatives from the uses of semicolons in [The Blue Book of Grammar and Punctuation — Semicolons](https://www.grammarbook.com/punctuation/semicolons.asp), Rules 1a and 3.

## punctuation.semicolon_dependent — Semicolon before a because clause

A semicolon can join independent clauses, but a following because clause depends on the preceding statement. Complex lists are exempt.

Source: [The Blue Book of Grammar and Punctuation — Semicolons](https://www.grammarbook.com/punctuation/semicolons.asp) — Rule 1a (structural inference); Rule 3 exception; verified 2026-12-06.

Status: partial. Classification: conditional. Default: enabled. Severity: warning.

Detection: One semicolon followed immediately by because; parser subjects/predicates on both sides; no commas or other semicolons, excluding complex lists.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: We met in Reno, Nevada; and Salem, Oregon.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: The lamp fails; because the wire is broken.

Accepted example: We met in Reno, Nevada; and Salem, Oregon.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.semicolon_transition — Comma after a semicolon transition

A transition introducing an independent clause after a semicolon conventionally takes a following comma.

Source: [The Blue Book of Grammar and Punctuation — Semicolons](https://www.grammarbook.com/punctuation/semicolons.asp) — Rule 2; verified 2026-12-06.

Status: partial. Classification: stylistic. Default: disabled. Severity: suggestion.

Detection: Semicolon followed by however/therefore/nevertheless, no comma, then a parsed clause. Optional because source calls the comma preferable.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: The lamp fails; however, the door opens.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: The lamp fails; however the door opens.

Accepted example: The lamp fails; however, the door opens.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.colon_object — Colon between verb and list

Avoid inserting a colon between a verb and the list that supplies its object.

Source: [The Blue Book of Grammar and Punctuation — Colons](https://www.grammarbook.com/punctuation/colons.asp) — Rule 2; verified 2026-12-06.

Status: partial. Classification: stylistic. Default: disabled. Severity: suggestion.

Detection: Parsed verb immediately before colon followed by a comma list without a clause. Report verbs excluded. Optional.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: She needs three things: batteries, wire, and tools.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: She needs: batteries, wire, and tools.

Accepted example: She needs three things: batteries, wire, and tools.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.its_contraction — Missing apostrophe in it’s

The contraction it’s means it is or it has; possessive its has no apostrophe.

Source: [The Blue Book of Grammar and Punctuation — Apostrophes](https://www.grammarbook.com/punctuation/apostro.asp) — Rules 5 and 8; verified 2026-12-06.

Status: partial. Classification: conditional. Default: enabled. Severity: warning.

Detection: its before raining, snowing or been; preserves initial capitalization and prefers curly if present in context.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: Its rain collector failed.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: Its raining.

Accepted example: Its rain collector failed.

Holdout: TP 2, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.its_possessive — Possessive its

Use its before a possessed noun; it’s expands to it is or it has.

Source: [The Blue Book of Grammar and Punctuation — Apostrophes](https://www.grammarbook.com/punctuation/apostro.asp) — Rules 5 and 8; verified 2026-12-06.

Status: partial. Classification: conditional. Default: enabled. Severity: warning.

Detection: it’s before a small possessed-noun inventory, with a preceding allowlisted transitive verb.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: It lost its battery.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: It lost it's battery.

Accepted example: It lost its battery.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.pronoun_possessive — Apostrophe in a possessive pronoun

Possessive pronouns such as yours and theirs do not take apostrophes.

Source: [The Blue Book of Grammar and Punctuation — Apostrophes](https://www.grammarbook.com/punctuation/apostro.asp) — Rule 8; verified 2026-12-06.

Status: partial. Classification: mandatory. Default: enabled. Severity: warning.

Detection: your/her/our/their plus apostrophe-s; supports straight and curly.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: The lamp is yours.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: The lamp is your's.

Accepted example: The lamp is yours.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.quote_period — Period outside a quotation

American prose places a period inside the closing quotation mark.

Source: [The Blue Book of Grammar and Punctuation — Quotation Marks](https://www.grammarbook.com/punctuation/quotes.asp) — Rule 4; verified 2026-12-06.

Status: partial. Classification: conditional. Default: enabled. Severity: warning.

Detection: Paired double quote immediately followed by period; skip numeric and already terminal interiors. Structured replacement relocates both characters.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: “I waited.”

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: “I waited”.

Accepted example: “I waited.”

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.quote_comma — Comma outside a quotation

American prose places a comma inside the closing quotation mark.

Source: [The Blue Book of Grammar and Punctuation — Quotation Marks](https://www.grammarbook.com/punctuation/quotes.asp) — Rule 4; verified 2026-12-06.

Status: partial. Classification: conditional. Default: enabled. Severity: warning.

Detection: Paired double quote immediately followed by comma; already terminal interiors are left to redundant-terminal rules.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: “Wait,” she said.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: “Wait”, she said.

Accepted example: “Wait,” she said.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.question_comma — Comma after a quoted question

A question mark at the end of quoted dialogue replaces the attribution comma.

Source: [The Blue Book of Grammar and Punctuation — Quotation Marks](https://www.grammarbook.com/punctuation/quotes.asp) — Rule 5b; verified 2026-12-06.

Status: partial. Classification: mandatory. Default: enabled. Severity: warning.

Detection: A comma adjacent to a question mark and closing double quote.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: “Who?” she asked.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: “Who?”, she asked.

Accepted example: “Who?” she asked.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.quote_unmatched — Unclosed double quotation

Direct quotations use paired marks, except that continuing paragraphs repeat the opening mark and close only the last paragraph.

Source: [The Blue Book of Grammar and Punctuation — Quotation Marks](https://www.grammarbook.com/punctuation/quotes.asp) — Rules 1 and 9; verified 2026-12-06.

Status: partial. Classification: conditional. Default: disabled. Severity: suggestion.

Detection: Explicitly completed passage leaving a double quote open; continuing paragraph openings suppressed. Optional.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: “I waited.”

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: “I waited.

Accepted example: “I waited.”

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.delimiter — Unmatched or misnested delimiter

An aside or editorial insertion needs matching enclosing delimiters.

Source: [The Blue Book of Grammar and Punctuation — Parentheses and Brackets](https://www.grammarbook.com/punctuation/parens.asp) — Parentheses Rule 1; Brackets Rule 1 (pairing inference); verified 2026-12-06.

Status: partial. Classification: conditional. Default: enabled. Severity: warning.

Detection: Stack of parentheses and brackets; correct wrong closing type or remove surplus closing. Append missing closers only in explicitly completed checks.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: She waited (by the door).

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: She waited (by the door].

Accepted example: She waited (by the door).

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.parenthesis_period — Period inside a sentence-ending aside

When an aside is part of the surrounding sentence, put its closing period after the closing parenthesis.

Source: [The Blue Book of Grammar and Punctuation — Parentheses and Brackets](https://www.grammarbook.com/punctuation/parens.asp) — Parentheses Rules 1 and 2a; verified 2026-12-06.

Status: partial. Classification: conditional. Default: enabled. Severity: warning.

Detection: Lowercase parenthetical aside after lowercase prose ending in period plus closing parenthesis; move period outside.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: She waited (by the door).

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: She waited (by the door.)

Accepted example: She waited (by the door).

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.hyphen_adverb — Hyphen after a clear adverb

An adverb ending in ly does not need a hyphen to attach to the following modifier. This does not apply to adjectives such as friendly.

Source: [The Blue Book of Grammar and Punctuation — Hyphens](https://www.grammarbook.com/punctuation/hyphens.asp) — Hyphens Between Words Rule 3; verified 2026-12-06.

Status: partial. Classification: conditional. Default: enabled. Severity: warning.

Detection: Allowlisted unambiguous adverbs followed by hyphen and lowercase modifier; friendly/family are exempt.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: A friendly-looking machine waits.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: A highly-advanced machine waits.

Accepted example: A friendly-looking machine waits.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.hyphen_age — Hyphens in an age modifier

A singular-unit age before a noun uses connecting hyphens; plural predicate ages remain open.

Source: [The Blue Book of Grammar and Punctuation — Hyphens](https://www.grammarbook.com/punctuation/hyphens.asp) — Hyphens Between Words Rule 4; verified 2026-12-06.

Status: partial. Classification: conditional. Default: enabled. Severity: warning.

Detection: Digit or one–twelve, singular year old, then a small ordinary-noun inventory; normalize spaces/hyphens.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: The child is five years old.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: A five year old child waits.

Accepted example: The child is five years old.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.hyphen_number — Hyphen in a compound number

Written compound numbers between twenty-one and ninety-nine take a hyphen.

Source: [The Blue Book of Grammar and Punctuation — Hyphens](https://www.grammarbook.com/punctuation/hyphens.asp) — Hyphens Between Words Rule 8; verified 2026-12-06.

Status: partial. Classification: mandatory. Default: enabled. Severity: warning.

Detection: Lowercase spelled tens twenty–ninety plus one–nine, separated by one space.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: She counted twenty-three lamps.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: She counted twenty three lamps.

Accepted example: She counted twenty-three lamps.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.dash_spacing — Em dash spacing preference

Both spaced and closed em dashes are accepted editorial conventions.

Source: [The Blue Book of Grammar and Punctuation — Dashes](https://www.grammarbook.com/punctuation/dashes.asp) — Rule 3; verified 2026-12-06.

Status: partial. Classification: stylistic. Default: disabled. Severity: suggestion.

Detection: Only em dashes between word characters; explicit closed/spaced convention and optional suggestions required.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: She waits—silently.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: She waits — silently.

Accepted example: She waits—silently.

Holdout: TP 1, FP 2, FN 0; precision 0.3333333333333333, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.range_dash — En dash in a year range

A hyphen is accepted in ranges; many publishers prefer an en dash.

Source: [The Blue Book of Grammar and Punctuation — Hyphens](https://www.grammarbook.com/punctuation/hyphens.asp) — Hyphens Between Words Rule 6; verified 2026-12-06.

Status: partial. Classification: stylistic. Default: disabled. Severity: suggestion.

Detection: Four-digit year hyphen range; optional en dash substitution.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: They lived there in 2100–2110.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: They lived there in 2100-2110.

Accepted example: They lived there in 2100–2110.

Holdout: TP 1, FP 1, FN 0; precision 0.5, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.ellipsis_count — Unusual ellipsis point count

An ellipsis uses three points; four can combine a sentence period with an omission. Longer runs may be intentional expression.

Source: [The Blue Book of Grammar and Punctuation — Ellipses](https://www.grammarbook.com/punctuation/ellipses.asp) — Definition; four-dot method; Rule 2; verified 2026-12-06.

Status: partial. Classification: stylistic. Default: disabled. Severity: suggestion.

Detection: Exactly two or at least five contiguous periods; three and four accepted. Duplicate abbreviation diagnostics take priority. Optional.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: “Well.... Perhaps.”

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: “Well.. perhaps.”

Accepted example: “Well.... Perhaps.”

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.ellipsis_form — Ellipsis representation preference

Three dots, spaced dots, and a typographic ellipsis are accepted representations.

Source: [The Blue Book of Grammar and Punctuation — Ellipses](https://www.grammarbook.com/punctuation/ellipses.asp) — Definition and spacing discussion; verified 2026-12-06.

Status: partial. Classification: stylistic. Default: disabled. Severity: suggestion.

Detection: Exactly three periods to Unicode ellipsis or Unicode to dots only under explicit convention. Spaced points accepted without conversion.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: “Well… perhaps.”

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: “Well... perhaps.”

Accepted example: “Well… perhaps.”

Holdout: TP 1, FP 1, FN 0; precision 0.5, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.spacing — Extra spaces after punctuation

A single following space is the reference’s computer typography convention. Manuscript house styles can differ.

Source: [The Blue Book of Grammar and Punctuation — Spacing With Punctuation](https://www.grammarbook.com/punctuation/spacing.asp) — Rule 1; verified 2026-12-06.

Status: partial. Classification: stylistic. Default: disabled. Severity: suggestion.

Detection: Two or more ASCII spaces after ordinary punctuation; optional. Never normalizes whole text.

Exceptions: Active unfinished text; Markdown/code/URLs; ambiguous semantics; see rule reference.; Accepted example: She waits. He sleeps.

Limits: Conservative pattern coverage only; not exhaustive coverage of the source principle.

Original review example: She waits.  He sleeps.

Accepted example: She waits. He sleeps.

Holdout: TP 1, FP 0, FN 0; precision 1.0, recall 1.0. No annotated positive means precision is unmeasured, not perfect.

## punctuation.missing_period — Missing period in finalized prose

A completed statement conventionally ends in a period; fragments and unfinished prose need no automatic terminal mark.

Source: [The Blue Book of Grammar and Punctuation — Periods](https://www.grammarbook.com/punctuation/periods.asp) — Rule 1; verified 2026-12-06.

Status: partial. Classification: conditional. Default: disabled. Severity: suggestion.

Detection: Explicitly finalized prose, five or more words, one finite parsed root with a subject, lowercase ending and no quotation/interruption marks. Optional.

Exceptions: Live text, headings, fragments, quotations, ambiguous parses.; Accepted example: The guard opens the heavy door.

Limits: Optional and disabled by default. Desktop does not finalize paragraphs automatically; library callers can explicitly request finalized checks.

Original review example: The guard opens the heavy door

Accepted example: The guard opens the heavy door.

Holdout: TP 0, FP 0, FN 0; precision None, recall None. No annotated positive means precision is unmeasured, not perfect.

## punctuation.possession — Possession

Singular/plural, joint/separate possession and invented names need semantic evidence.

Source: [The Blue Book of Grammar and Punctuation — Apostrophes](https://www.grammarbook.com/punctuation/apostro.asp) — Rules 1–4; verified 2026-12-06.

Status: deferred. Classification: conditional. Default: disabled. Severity: suggestion.

Deferred: Singular/plural, joint/separate possession and invented names need semantic evidence.

## punctuation.quote_nesting — Quote Nesting

General single-quote versus apostrophe disambiguation is deferred.

Source: [The Blue Book of Grammar and Punctuation — Quotation Marks](https://www.grammarbook.com/punctuation/quotes.asp) — Rule 7; verified 2026-12-06.

Status: deferred. Classification: conditional. Default: disabled. Severity: suggestion.

Deferred: General single-quote versus apostrophe disambiguation is deferred.

## punctuation.lexical_hyphens — Lexical Hyphens

Lexical and semantic compound interpretation is deferred.

Source: [The Blue Book of Grammar and Punctuation — Hyphens](https://www.grammarbook.com/punctuation/hyphens.asp) — Hyphens Between Words Rules 1a, 11, 12; verified 2026-12-06.

Status: deferred. Classification: conditional. Default: disabled. Severity: suggestion.

Deferred: Lexical and semantic compound interpretation is deferred.

## punctuation.slashes — Slashes

Slash replacement is editorial and may change meaning.

Source: [The Blue Book of Grammar and Punctuation — Slashes](https://www.grammarbook.com/punctuation/slashes.asp) — Slashes discussion; verified 2026-12-06.

Status: deferred. Classification: conditional. Default: disabled. Severity: suggestion.

Deferred: Slash replacement is editorial and may change meaning.

## punctuation.colon_capitalization — Colon Capitalization

Capitalization depends on syntax, proper names and editorial convention.

Source: [The Blue Book of Grammar and Punctuation — Colons](https://www.grammarbook.com/punctuation/colons.asp) — Rules 1b, 4–6; verified 2026-12-06.

Status: deferred. Classification: conditional. Default: disabled. Severity: suggestion.

Deferred: Capitalization depends on syntax, proper names and editorial convention.

## punctuation.quote_scope — Quote Scope

Question/exclamation scope depends on meaning; semicolon/colon relocation also deferred.

Source: [The Blue Book of Grammar and Punctuation — Quotation Marks](https://www.grammarbook.com/punctuation/quotes.asp) — Rule 5a; verified 2026-12-06.

Status: deferred. Classification: conditional. Default: disabled. Severity: suggestion.

Deferred: Question/exclamation scope depends on meaning; semicolon/colon relocation also deferred.

## punctuation.dash_pairing — Dash Pairing

Single em dashes can legitimately interrupt or introduce supplementary text.

Source: [The Blue Book of Grammar and Punctuation — Dashes](https://www.grammarbook.com/punctuation/dashes.asp) — Opening discussion; verified 2026-12-06.

Status: deferred. Classification: conditional. Default: disabled. Severity: suggestion.

Deferred: Single em dashes can legitimately interrupt or introduce supplementary text.

