# Core grammar rule reference

Stage 5: 27 implemented restricted patterns. Every source principle is partially covered; no entry claims complete linguistic coverage. Metadata lives in `blue_book_engine/grammar_catalog.json`, execution in `grammar.py`, shared structural evidence in `grammatical.py`. Verified 2026-12-06. No supplementary references.

The frozen, separately generated evaluation is agent-authored and template-checked, not independently human reviewed. Per-rule counts below include all enabled options and dialogue. Sample correlation prevents interpreting these counts as real-world accuracy. See `artifacts/grammar-evaluation-v1.json` for subgroup, narration/dialogue, tense, classification and uncertainty details.

## grammar.agreement — Subject and finite verb number

Original example: The container of batteries are cold. → The container of batteries is cold.

A finite verb agrees with its grammatical subject, rather than a noun inside a describing phrase.

Group: Subject-verb agreement. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Subject-Verb Agreement](https://www.grammarbook.com/grammar/subjectVerbAgree.asp) — Basic Rule; Rules 1–6, 8b; verified 2026-12-06.

Detection: Dependency subject plus bounded known nouns or explicit pronouns; be/have/do and verified present inflections.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 52, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.existential — There is / there are

Original example: There was three guards outside. → There were three guards outside.

In an existential construction the following noun phrase determines the number of be.

Group: Subject-verb agreement. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Subject-Verb Agreement](https://www.grammarbook.com/grammar/subjectVerbAgree.asp) — Basic Rule; Rules 1–6, 8b; verified 2026-12-06.

Detection: There plus be plus a numeral and known plural count noun; no lists or units.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.participle — Perfect auxiliary and participle

Original example: She had wrote the warning. → She had written the warning.

Have, has, and had take a past participle to build a perfect verb phrase.

Group: Verb forms. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Irregular Verbs](https://www.grammarbook.com/blog/verbs/irregular-verbs/) — Present, past, and participle discussion; verified 2026-12-06.

Detection: Parsed auxiliary attached to a listed irregular past form.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 42, FP 0, FN 5. Precision 1.0; recall 0.8936170212765957. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.modal_base — Base form after a modal

Original example: The robot can moves independently. → The robot can move independently.

A modal auxiliary takes the base form of the following verb.

Group: Verb forms. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Irregular Verbs](https://www.grammarbook.com/blog/verbs/irregular-verbs/) — Present, past, and participle discussion; verified 2026-12-06.

Detection: Adjacent modal and a verified inflected verb with an auxiliary dependency.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.do_base — Base form after do

Original example: She didn't went outside. → She didn't go outside.

An auxiliary form of do carries tense; its lexical verb uses the base form.

Group: Verb forms. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Irregular Verbs](https://www.grammarbook.com/blog/verbs/irregular-verbs/) — Present, past, and participle discussion; verified 2026-12-06.

Detection: Do auxiliary with a verified inflected main verb, allowing not.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.progressive — Progressive participle

Original example: He is walk toward the hatch. → He is walking toward the hatch.

Be needs an appropriate participle when it acts as an auxiliary to an action verb.

Group: Verb forms. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Irregular Verbs](https://www.grammarbook.com/blog/verbs/irregular-verbs/) — Present, past, and participle discussion; verified 2026-12-06.

Detection: Be followed by a bounded base action verb and a directional phrase; suppress passive ambiguity.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.subject_case — Subject pronoun case

Original example: Him and Jill enter the room. → He and Jill enter the room.

Subject pronouns identify the actor of a finite clause.

Group: Pronoun case. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Pronouns](https://www.grammarbook.com/grammar/pronoun.asp) — Rules 1, 4, 10; verified 2026-12-06.

Detection: Parsed subject or coordinated subject using me/him/us/them; exclude her ambiguity.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 10, FN 0. Precision 0.6153846153846154; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.object_case — Object pronoun case

Original example: The robot follows Jeffrey and I. → The robot follows Jeffrey and me.

Objects of verbs and prepositions use object case, including coordinated objects.

Group: Pronoun case. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Pronouns](https://www.grammarbook.com/grammar/pronoun.asp) — Rules 1, 4, 10; verified 2026-12-06.

Detection: Parsed object or coordinated object using I/he/she/we/they; exclude predicate complements.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.reflexive — Local reflexive agreement

Original example: The robots repair itself. → The robots repair themselves.

A reflexive object refers back to the subject of its own clause.

Group: Pronoun agreement. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Pronouns](https://www.grammarbook.com/grammar/pronoun.asp) — Rules 1, 4, 10; verified 2026-12-06.

Detection: Explicit I/we/he/she/it subject and direct reflexive object; accept singular they variants.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.who_subject — Who and whoever as subjects

Original example: Whomever needs it may enter. → Whoever needs it may enter.

Choose who or whoever when the pronoun is the subject inside its own clause.

Group: Pronoun case. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Whoever vs. Whomever](https://www.grammarbook.com/blog/whowhomwhoeverwhomever/whoever-vs-whomever/) — Rules 1–2; verified 2026-12-06.

Detection: Whom or whomever parsed as subject immediately before a finite predicate.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.whom_formal — Formal whom after a preposition

Original example: To who does it belong? → To whom does it belong?

Formal object case uses whom after a preposition when the pronoun itself is its object.

Group: Pronoun case. Default: disabled. Classification: stylistic. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Who vs. Whom](https://www.grammarbook.com/grammar/whoVwhom.asp) — Subject and object discussion; verified 2026-12-06.

Detection: Preposition plus who followed by a question auxiliary; optional formality review.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 10, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.comparison — Double comparison

Original example: This is the most fastest robot. → This is the fastest robot.

Use one comparative or superlative form for a single comparison.

Group: Adjectives and adverbs. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Adjectives and Adverbs](https://www.grammarbook.com/grammar/adjAdv.asp) — Rule 5: comparative and superlative degrees; verified 2026-12-06.

Detection: More/most immediately before bounded comparative/superlative adjectives.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 0, FP 0, FN 16. Precision None; recall 0.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.article — A or an by sound

Original example: She waits a hour. → She waits an hour.

The indefinite article follows the initial sound of the next spoken word.

Group: Articles and determiners. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — In Print Is Forever](https://www.grammarbook.com/blog/pronouns/in-print-is-forever/) — A versus an: sound discussion; verified 2026-12-06.

Detection: Small pronunciation lexicon and unambiguous initialisms only.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.demonstrative — Demonstrative number

Original example: This machines are broken. → These machines are broken.

This and that indicate one; these and those indicate more than one.

Group: Articles and determiners. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — This/That/These/Those](https://www.grammarbook.com/blog/adjectives-adverbs/thisthatthesethose-demonstrative-adjectives/) — Singular and plural demonstratives; verified 2026-12-06.

Detection: Adjacent demonstrative and known count noun; exclude noun compounds.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.could_have — Could have, not could of

Original example: She could of repaired it. → She could have repaired it.

Could takes have when introducing a perfect verb phrase.

Group: Commonly confused words. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Prepositions](https://www.grammarbook.com/grammar/probPrep.asp) — Rules 1, 3; verified 2026-12-06.

Detection: Could of followed by a verified participle.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 5. Precision 1.0; recall 0.7619047619047619. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.should_have — Should have, not should of

Original example: She should of repaired it. → She should have repaired it.

Should takes have when introducing a perfect verb phrase.

Group: Commonly confused words. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Prepositions](https://www.grammarbook.com/grammar/probPrep.asp) — Rules 1, 3; verified 2026-12-06.

Detection: Should of followed by a verified participle.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.would_have — Would have, not would of

Original example: She would of repaired it. → She would have repaired it.

Would takes have when introducing a perfect verb phrase.

Group: Commonly confused words. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Prepositions](https://www.grammarbook.com/grammar/probPrep.asp) — Rules 1, 3; verified 2026-12-06.

Detection: Would of followed by a verified participle.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.parallel — Gerund list parallelism

Original example: She enjoys reading, writing, and to swim. → She enjoys reading, writing, and swimming.

Elements sharing a grammatical role generally keep a compatible form.

Group: Parallel structure. Default: disabled. Classification: stylistic. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Effective Writing](https://www.grammarbook.com/grammar/effWrite.asp) — Rule 5; verified 2026-12-06.

Detection: Two gerunds followed by and to plus base verb; explanation only because intent may differ.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 10, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.double_negative — Review negative concord

Original example: I don't have no batteries. → I don't have any batteries.

Negative concord can be intentional voice or dialect; standard edited narration may use a single negative.

Group: Negation. Default: disabled. Classification: stylistic. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — I Can’t Not Write This](https://www.grammarbook.com/blog/definitions/i-cant-not-write-this/) — Negative concord and deliberate negation discussion; verified 2026-12-06.

Detection: Do not have no plus a known plural noun; optional, dialogue separately opt-in.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 10, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.fragment — Review dependent-clause fragment

Original example: Because the door opens. → The door opens because she enters.

A standalone dependent clause can be an intentional fiction fragment; review only if a complete statement was intended.

Group: Sentence fragments. Default: disabled. Classification: stylistic. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Effective Writing](https://www.grammarbook.com/grammar/effWrite.asp) — Rule 8; verified 2026-12-06.

Detection: Completed sentence beginning because/although/unless with finite clause and no main clause.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 10, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.redundant_at — Redundant final at

Original example: Where is she at? → Where is she?

A final location preposition may be unnecessary when where already supplies that role.

Group: Other grammar rules. Default: disabled. Classification: stylistic. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Prepositions](https://www.grammarbook.com/grammar/probPrep.asp) — Rules 1, 3; verified 2026-12-06.

Detection: Where is/are pronoun at question only; optional voice-sensitive suggestion.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 10, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.their — Their / there / they're

Original example: Their going to the tower. → They're going to the tower.

Their expresses possession; they’re supplies the subject and finite verb they are.

Group: Commonly confused words. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Their / there / they're](https://www.grammarbook.com/blog/pronouns/their-there-theyre/) — Meaning and Usage sections; verified 2026-12-06.

Detection: Sentence opening Their/There going/coming followed by to and a bare destination determiner; excludes gerund subjects.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.your — Your / you're

Original example: Your holding the wrong container. → You're holding the wrong container.

Your marks possession; you’re supplies the subject and finite verb you are.

Group: Commonly confused words. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Your / you're](https://www.grammarbook.com/homonyms/youre-your.asp) — You're, Your; verified 2026-12-06.

Detection: Sentence opening Your holding/carrying followed by the/a and an object; require a full stop and exclude an additional finite predicate.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 5. Precision 1.0; recall 0.7619047619047619. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.then_than — Then / than

Original example: The box is larger then the other one. → The box is larger than the other one.

Than introduces a comparison; then locates an event in sequence.

Group: Commonly confused words. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Then / than](https://www.grammarbook.com/homonyms/than-then.asp) — Than, Then; verified 2026-12-06.

Detection: Bounded comparative adjective followed by then the/any/another.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.to_too — To / too / two

Original example: The box is to heavy to move. → The box is too heavy to move.

Too marks excess; to can introduce an infinitive or a prepositional object.

Group: Commonly confused words. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — To / too / two](https://www.grammarbook.com/blog/spelling/to-vs-too-vs-two/) — Difference Between To and Too; verified 2026-12-06.

Detection: Be followed by to plus a bounded adjective plus to infinitive.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.reflexive_case — Reflexive without a local antecedent

Original example: Please give the container to myself. → Please give the container to me.

Use an object pronoun when a reflexive has no matching local subject.

Group: Pronoun case. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Reflexive without a local antecedent](https://www.grammarbook.com/grammar/pronoun.asp) — Rule 10; verified 2026-12-06.

Detection: Please give/send/bring ... to myself imperative only.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 0. Precision 1.0; recall 1.0. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## grammar.fused — Fused independent clauses

Original example: The door opens she enters. → The door opens; she enters.

Independent statements need a boundary when no conjunction joins them.

Group: Run-on sentences. Default: enabled. Classification: conditional. Status: partial.

Reference: [The Blue Book of Grammar and Punctuation — Fused independent clauses](https://www.grammarbook.com/grammar/clause-phrase.asp) — Independent clause definition; verified 2026-12-06.

Detection: Known intransitive root followed by a pronoun-led finite ccomp without punctuation or complementizer; no speech/thought verbs.

Exceptions: Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.

Limits: Restricted pattern coverage; no semantic or cross-sentence resolution. See grammar-source-inventory.md for deferred source coverage.

Frozen evaluation: TP 16, FP 0, FN 5. Precision 1.0; recall 0.7619047619047619. Rule-level sample is the full 1134-row corpus; positive examples vary substantially by rule.

## Deferred and partial coverage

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


Additional limits: unrestricted misplaced/dangling modifiers need semantic evidence and are deferred. Fused clauses are restricted to a small intransitive lexicon. General adjective/adverb substitutions and all missing-article inference are deferred. A/an uses a small pronunciation table, not a pronunciation model. Collective subjects and unfamiliar nouns have no inferred number. Proper names can support coordinated subjects but never gender. Reflexive correction is limited to explicit grammatical pronouns and listed plural common nouns. No gendered correction is offered for Jill. Comparative case ellipsis and broad antecedent or possessive agreement are deferred.

Its/it’s and possessive apostrophes remain owned by Punctuation. Grammar does not duplicate those rules. Whose/who’s and most semantic confusion groups are deferred. Their/your patterns omit gerund subjects and are intentionally narrow. To/too only handles excess-adjective constructions; two and broader contexts are deferred. Lie/lay, rise/raise, sit/set and semantic confusion distinctions have no working controls. Negation is an optional review, never a judgment about dialect.
