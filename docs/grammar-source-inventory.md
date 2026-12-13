# Stage 5 source coverage inventory

Reviewed online 2026-12-06 before implementation. Explanations and examples in
this project are original. GrammarBook is the primary reference; blog sections
are identified by heading, not invented book rule numbers.

| Verified source | Sections | Planned scope and omissions |
|---|---|---|
| [Subject-Verb Agreement](https://www.grammarbook.com/grammar/subjectVerbAgree.asp) | Basic Rule; 1–6; 8a–8b | Dependency subjects with corroborated number; compound and proximity subjects; existential constructions. Defer portions, units, ambiguous collective nouns, relative antecedents. Accept collective alternatives. |
| [Pronouns](https://www.grammarbook.com/grammar/pronoun.asp) | 1, 4, 6–10 | Subject/object case and local reflexives. Defer comparative ellipsis, gender inference, cross-sentence antecedents. Accept singular they and informal predicate pronouns. |
| [Who vs. Whom](https://www.grammarbook.com/grammar/whoVwhom.asp) | Subject and object discussion | Restricted subject whom; optional formal preposition usage. |
| [Whoever vs. Whomever](https://www.grammarbook.com/blog/whowhomwhoeverwhomever/whoever-vs-whomever/) | Rules 1–2 | Subordinate subject whomever only; outer preposition never determines inner case. |
| [Irregular Verbs](https://www.grammarbook.com/blog/verbs/irregular-verbs/) | Present, past, past participle discussion | Bounded verified irregular morphology and auxiliary forms; defer unknown verbs. |
| [Past participles](https://www.grammarbook.com/blog/definitions/past-participles/) | Perfect tenses; passive voice | Distinguish participles from finite verbs; no narrative tense enforcement. |
| [Adjectives and Adverbs](https://www.grammarbook.com/grammar/adjAdv.asp) | 1–7 | Restricted comparison forms; defer broad -ly substitutions, linking verbs, flat adverbs. |
| [Prepositions](https://www.grammarbook.com/grammar/probPrep.asp) | 1, 3 | Modal of/have and optional redundant at; defer disputed like/as, different than, motion prepositions. Accept final prepositions. |
| [Effective Writing](https://www.grammarbook.com/grammar/effWrite.asp) | 5–8 | Restricted parallelism, optional fragment review; defer semantic modifier attachment. Style advice in 1–4 is outside scope. |
| [This/That/These/Those](https://www.grammarbook.com/blog/adjectives-adverbs/thisthatthesethose-demonstrative-adjectives/) | Opening explanation | Determiner number only for known count nouns. |
| [In Print Is Forever](https://www.grammarbook.com/blog/pronouns/in-print-is-forever/) | a/an discussion | Sound-based bounded vocabulary and unambiguous initialisms; defer invented pronunciations and variable acronyms. |
| [Lie vs. Lay](https://www.grammarbook.com/blog/definitions/no-lielay/) | Usage chart | Deferred: transitivity and narrative timing need stronger disambiguation. |

Failed guessed paths `/grammar/prep.asp`, `/grammar/verbs.asp`, and
`/grammar/whovwhomever.asp` are not source references. Correct preposition and
whoever sources above were located and reviewed instead.

Semantic confusion groups (affect/effect, accept/except, lose/loose, passed/past,
principal/principle, complement/compliment, advice/advise, breath/breathe,
rise/raise, sit/set), broad possessive antecedents, missing articles, much/many,
less/fewer idioms, narrative tense consistency, semantic dangling modifiers and
unrestricted fused clauses remain deferred unless independently verified with
sufficient syntactic evidence. Unimplemented entries will not appear as controls.
No supplementary source currently used. This inventory records bounded source
coverage, not a claim to implement every principle on each page.

Additional sources reviewed before extending the initial implementation:
[Finding Nouns, Verbs, and Subjects](https://www.grammarbook.com/grammar/subjectVerb.asp),
[Clauses and Phrases](https://www.grammarbook.com/grammar/clause-phrase.asp),
[Their/There/They're](https://www.grammarbook.com/blog/pronouns/their-there-theyre/),
[Confusing Words index](https://www.grammarbook.com/homonyms/confusing-words.asp),
and [A vs. An](https://www.grammarbook.com/blog/effective-writing/a-or-an/).
The clause definitions support restricted fused-clause analysis; omitted semantic
cases remain deferred. The confusion index links to individual verified entries.

The additional concrete confusion references were verified before rule code was
added: [You're/Your](https://www.grammarbook.com/homonyms/youre-your.asp),
[Than/Then](https://www.grammarbook.com/homonyms/than-then.asp), and
[To/Too/Two](https://www.grammarbook.com/blog/spelling/to-vs-too-vs-two/).
Only the restricted contexts recorded in the catalog are executable. No rule
assumes a word is wrong simply because another member of its confusion group
would be possible. The optional negative-concord review uses
[I Can't Not Write This](https://www.grammarbook.com/blog/definitions/i-cant-not-write-this/),
which also recognizes deliberate double negation and historical/dialect usage.
