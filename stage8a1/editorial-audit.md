# Editorial audit and review queue

## What the checks establish

The [mechanical replay](replay/verification.json) exercised 3,279 distinct offered edits through the real offscreen editor. Each was applied to a document containing an astral character, undone, tried again against stale state, then redone. The [Stage 8A result](../stage8a/verification.json) covered 2,362. These are different candidate sets. The count includes alternative suggestions a copy editor should reject.

The [paired audit](pairs.jsonl) uses 42 development pairs, four additional protection cases and the 241 newly matched Strict locations with a replacement across A–F. That includes 68 in D, 46 in E and 18 in F. The remaining new D location, 413, is an explanation only. [The audit script](quality.py) applies the first proposal and compares the entire result to the reference with just that location corrected. It reruns the objective providers. All 287 results were exact. These are checks against an explicit reading, with zero observed meaning changes on those pairs. They cannot establish semantic safety in arbitrary manuscripts.

- Tests cover the controlling noun across intervening phrases, the active finite auxiliary and an independent second error in the sentence. The speaker and quoted words survive the change from a full stop to a reporting comma. The positive and negative probes preserve names, the Unicode apostrophe, three and seven as quantities, not, might, an earlier event in past tense and intentional nonstandard dialogue.
- One rescan, C379, surfaced another compound-clause comma after changing were to was. The clauses and coordination already existed in the source. The repaired verb changed the parse. No new grammatical error was identified in the corrected construction. The scan compares counts by rule and marked text, so a moved duplicate may escape that test. It does not apply a second edit automatically.
- Application remains opt-in. Unmatched alerts and alternatives are outside the paired denominator. A spelling suggestion can be a dictionary word that is wrong for the sentence.

## First proposals differing from the reference

[All original and proposed texts](replay/review.jsonl) are recorded per profile, including unmatched alerts. The following is a conservative editorial screen of matched Strict proposals. It treats a different lexical item or tense as a meaning risk even if the resulting sentence is ungrammatical. It does not claim that every such item produces a coherent alternative meaning.

|Set|Before → after|Assessment|
|---|---:|---|
|A|45 → 45|44 lexical or word-boundary failures after an artificial qzx corruption. A203 reverses with to without. A182 changes the action from stooped to stopped. A167 narrows breast to breastbone. A58 introduces wherever. A517 instead capitalizes the subject of a separate action sentence, a defensible correction despite the label.|
|B|0 → 0|No first-choice disagreement on matched locations.|
|C|0 → 0|No first-choice disagreement on matched locations.|
|D|2 → 1|D177 previously offered pace for piece, changing the noun. The adjacent swap now supplies piece. D461 still splits the day name incorrectly. Wednesday appears lower in the list.|
|E|16 → 16|Fifteen mutations of there to thre rank thee first. This repeated transformation dominates the statistic. E143 offers happens for happened, changing tense. The intended word is present in each list. The safety replay did not change these ranks.|
|F|2 → 2|The suggestion haired changes heard in F14. In F118 berth changes breath. Both are wrong for the sentence. The [confirmation ledger](replay/confirmation-review.jsonl) preserves both proposals and references.|

Across A–E the screen counts 62 → 61 wrong lexical first choices at matched locations, plus the one disputed capitalization in each build. Counts of exact edits, disagreements, explanation-only alerts and unlabelled locations are distinct. An exact match can still be inappropriate if the seed itself is questionable. There has been no independent human adjudication.

At surviving unmatched locations, the first suggestion changed on three A, five C and nine E items. In every instance the change preserved the curly apostrophe while retaining the rest of the previous proposal. This improves typography only. For example, changing a character's surname in E256 from Manette to Nanette would still change the reference. None of these edits should be applied without review.

## The four unmatched D alerts

|Zero-based location|Finding|Disposition|
|---|---|---|
|2|Arven|Invented place. Unknown to the empty American lexicon. Prefer the configured spelling if supplied.|
|20|Nalu|Name modifying relay. Treat as author vocabulary, without exempting arbitrary capitals.|
|206|Drellic|Invented language. The dictionary lacks this term. Preserve for author decision.|
|227|your's|The punctuation rule actually fires. The frozen scorer sees a spelling proposal for yours before the specific correction and de-duplicates that edit. This counts as one spelling FP and one punctuation FN. The editor already gives exact-range ownership to punctuation. With punctuation disabled the spelling rule remains available.|

The [91-case ledger](misses.jsonl) includes original offsets, reference text, rule, principle, classification, risk, recommendation, disposition and the unchanged parser output. Tokens hold text, Penn tag, dependency and zero-based head index. Sentence ranges use exclusive ends. The shorter [review notes](misses.psv) can be read without a JSON viewer. Primary causes are exclusive. E accounts for 62 misses due to narrow conditions, D for 12 attachment or tagging failures, A for four missing agreement paths, G for three configuration gates and H for one scorer collision. I covers four ambiguous constructions and J covers five meaning-dependent ones. After refinement, ten D, three G, one H and eight I/J remain. No evidence here required a new standalone rule, offset repair or tokenizer change.

## Questionable annotations and remaining decisions

- Seven agent-authored quotation examples have a defect in the reference itself. E11, E32, E119, E142, F4, F36 and F94 ask for a comma or question mark before a speaker tag but omit the closing quotation mark from both the input and reference. They measure two intertwined problems. All seven count as misses for both builds. The original samples, labels and scores stand. A human editor should mark the missing closing quote separately in any future edition.
- Of the other 15 misses on F, eight are agreement cases (1, 21, 31, 34, 44, 49, 52, 105). The noun and verb lists have limited coverage, and the opening “Outside” in F44 falls outside the positional pattern for “stands”. F8 involves a comparison with an intervening adverb. F27 and F88 require irregular participles. The onset in F30 falls outside the checked article list. F29 and F112 have unmarked condition or time boundaries. F53 joins two independent statements with a comma. F21 also contains a comparison, which was detected. These are review notes after scoring. The engine has not been tuned against F.

- D162 could retain past cut with a past second verb or use two present verbs. D281 and D285 have pseudo-cleft or notional readings. D447 could retain a deliberate pause in parallel commands. D367 and D399 can describe independent actions. D449 needs the intended reading of time. D475 could need a contraction or an elided possessive. D413 is conditional advice because effect as a verb can be valid. D106, D244 and D353 encounter closed configuration gates. D227 is a scoring issue. None of the labels were changed.
- The [provisional FP inventory](false-positives.jsonl) preserves each unmatched Strict location for both endpoints of A–E. The classification is a triage aid. In particular, capitalization is evidence for manual review, never a production exemption. British forms such as colour and traveller, historical inflections, place names, compounds, contracted dialect and technical terms require different editorial choices. The engine continues to use the existing American Hunspell files.
- In A–C, the new unmatched A121 and B259 are as-led time clauses left open in the published source. Both commas are defensible under the selected modern convention. The previous compound misparse at A308 and removals at B95 and B101 were resolved. Other old examples include the parenthetical structure at C337, a rhythmic repeated opening at B77 and uncertain reported speech at C78. Source punctuation is presumed acceptable for scoring.
- On E first, the engine would split the possessive at E14, delete address commas at E230 and E244, insert punctuation immediately after reopened quotes at E368 and E475, change he to him after by at E415 and E418, and treat a relative supplement as a statement at E427. Those are defects. The replay also leaves the adverb boundary at E431 alone and accepts yesterday's at E112. Of the 120 remaining alerts, 117 concern spelling. E376 has a questionable boundary in a complex historical condition. E396 and E425 have plausible modern punctuation absent in the source. The original output and [first-run scores](replay/first-unseen-scores.json) remain available.
- The separate legacy comma false positive H069 reads a concessive however clause as a splice. Four optional punctuation flags concern ellipsis form, two dash spaces and a numeric range. All five older grammar false positives are repetitions of a dialect subject-case disagreement. No new labels or relaxed assertions were used.

## Fabrication-room fixture

[Original](../stage8a/original.txt) · [Reference edit](../stage8a/corrected.txt) · [Frozen annotations](../stage8a/expected.psv) · [All misses and proposals](replay/diagnostic.json)

|Configuration|Stage 8A → 8A.1 definite|Probable now|Unmatched empty → configured|First disagreement|
|---|---:|---:|---:|---:|
|General Fiction|28 → 28 of 33|3/8|1 → 0|0|
|Strict Copy Editing|29 → 29 of 33|3/8|1 → 0|0|
|Custom Author Profile|28 → 28 of 33|3/8|1 → 0|0|
|All applicable|33 → 33 of 33|6/8|1 → 0|0|

All three built-ins protect the spoken would of, could of, suppose and Your in paragraphs 14, 17 and 28. General and Custom also leave the repeated article at paragraph 25 outside their duplicate-word policy. These five differences are intentional. All switches is a diagnostic, including opposing style preferences. The configured vocabulary resolves Crem. Neither the original nor its reference edit has been rewritten here.
