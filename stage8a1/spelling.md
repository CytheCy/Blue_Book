# Spelling correction benchmark

The [frozen list](spelling.jsonl) contains 442 error transformations, 15 valid controls and five real-word probes. The recorded rank is the position of the exact intended text among at most eight suggestions, with reciprocal rank zero if absent or unflagged. The original adapter adds a spacing preference to raw Hunspell. The native comparison removes just that preference in a temporary copy. Fresh process per timed invocation, input order fixed. Times cover an isolated token check and suggestions, including cache effects and any unflagged tokens. Popup times are measured separately.

|Run|N|Top 1|Top 3|Top 5|MRR|Absent|Median ms|p95 ms|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|[dev native](native-dev.json)|292|90.1%|94.9%|95.5%|0.9232|4.1%|15.26|22.18|
|[dev base](base-dev.json)|292|90.1%|94.9%|95.5%|0.9232|4.1%|15.55|24.35|
|[dev ranked](ranked-dev.json)|292|92.5%|96.9%|97.3%|0.9442|2.7%|15.51|22.26|
|[test native](native-test.json)|150|86.0%|94.0%|95.3%|0.9011|4.7%|15.31|26.01|
|[test base](base-test.json)|150|86.0%|94.0%|95.3%|0.9011|4.7%|13.86|24.19|
|[test ranked](ranked-test.json)|150|89.3%|96.7%|98.0%|0.9322|2.0%|15.36|25.75|
|pooled base|442|88.7%|94.6%|95.5%|0.9157|4.3%|14.79|24.27|
|nonwords base|440|89.1%|95.0%|95.9%|0.9198|3.9%|14.83|24.35|
|ordinary test base|145|88.3%|96.6%|97.9%|0.9253|2.1%|13.86|24.19|
|pooled ranked|442|91.4%|96.8%|97.5%|0.9401|2.5%|15.49|23.56|
|nonwords ranked|440|91.8%|97.3%|98.0%|0.9444|2.0%|15.51|23.79|
|ordinary test ranked|145|89.7%|97.2%|98.6%|0.9368|1.4%|15.47|25.75|

Test has 150 intended errors, including a valid real word. The new top counts are 134, 145 and 147. Raw Hunspell and Stage 8A each got 129, 141 and 143. Three intended test corrections are absent. The pooled metric includes development data. No valid controls or real-word probes were flagged on either split. The generated pairs preset → present and ruff → rough are valid dictionary inputs. They stay in the frozen totals and are excluded only from the supplemental nonword rows. A context error needs separate evidence.

## Candidate ordering

Native order favors some unrelated short edits, omits some common swaps and can lose curly punctuation. The engine retains that order except for explicit nearby personal or preferred entries, a matching negative contraction and dictionary-confirmed adjacent swaps. It restores curly apostrophes on output. These are alternatives that require selection. A document is never mined for vocabulary. No frequency list or new runtime was distributed.

The first two exploratory sorts below apply to saved development suggestions alone. The keyboard variant prefers a horizontal QWERTY neighbor at equal distance. Ties keep Hunspell order. These comparisons are descriptive and were computed after choosing the narrow rules. Neither alternative was selected on test outcomes.

|Run|N|Top 1|Top 3|Top 5|MRR|Absent|Median ms|p95 ms|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|distance|292|91.1%|94.9%|95.5%|0.9289|4.1%|—|—|
|distance + keyboard|292|91.4%|94.9%|95.5%|0.9306|4.1%|—|—|

Incremental contribution by error type, including configured terms. The development set has no rank losses. Three of the five first-place gains on test are configured invented terms. No independent estimate of ordinary English accuracy should rely solely on the pooled gain. Targets recur across splits under different corruptions, so the test measures unseen misspellings of partly familiar vocabulary.

|Split|Input|Target|Old rank|New rank|
|---|---|---|---:|---:|
|dev|do’nt|don’t|—|1|
|dev|captin’s|captain’s|—|1|
|dev|didnt|didn't|2|1|
|dev|dont|don't|6|1|
|dev|Fab-al|Fab-all|—|1|
|dev|floewr|flower|—|1|
|dev|arent|aren't|5|1|
|test|Hmues|Humes|—|1|
|test|isnt|isn't|3|1|
|test|Cerm|Crem|—|1|
|test|Fretal|Fertal|—|1|
|test|horsse’s|horse’s|—|1|

The profile and dictionary tests cover full phrases, case, explicit plural variants, compounds and possessives. The personal file format stores single tokens. Multiword preferred expressions travel with the profile and provide candidate tokens, so a typo in one component can be corrected without replacing the whole phrase. Recognition alone does not enforce capitalization or exact word order. A valid dictionary word wins over fuzzy matching.

## Error types across both splits

|Run|N|Top 1|Top 3|Top 5|MRR|Absent|Median ms|p95 ms|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|adjacent base|76|94.7%|100.0%|100.0%|0.9737|0.0%|13.73|22.83|
|adjacent ranked|76|94.7%|100.0%|100.0%|0.9737|0.0%|14.37|21.03|
|apostrophe base|4|75.0%|75.0%|75.0%|0.7500|25.0%|8.78|14.83|
|apostrophe ranked|4|100.0%|100.0%|100.0%|1.0000|0.0%|8.94|21.56|
|capitalization base|5|100.0%|100.0%|100.0%|1.0000|0.0%|10.76|14.27|
|capitalization ranked|5|100.0%|100.0%|100.0%|1.0000|0.0%|14.03|20.35|
|contraction base|7|42.9%|71.4%|85.7%|0.6000|0.0%|10.83|25.59|
|contraction ranked|7|100.0%|100.0%|100.0%|1.0000|0.0%|9.56|13.38|
|double base|7|85.7%|85.7%|85.7%|0.8571|14.3%|18.33|28.94|
|double ranked|7|85.7%|85.7%|85.7%|0.8571|14.3%|16.53|21.34|
|extra base|69|95.7%|100.0%|100.0%|0.9783|0.0%|17.34|28.14|
|extra ranked|69|95.7%|100.0%|100.0%|0.9783|0.0%|17.69|24.08|
|fiction base|5|20.0%|20.0%|20.0%|0.2000|80.0%|13.48|18.16|
|fiction ranked|5|100.0%|100.0%|100.0%|1.0000|0.0%|12.93|20.03|
|hyphen base|4|75.0%|75.0%|75.0%|0.7500|25.0%|22.54|37.34|
|hyphen ranked|4|75.0%|75.0%|75.0%|0.7500|25.0%|24.27|32.14|
|missing base|80|75.0%|92.5%|96.2%|0.8337|3.8%|11.26|18.82|
|missing ranked|80|75.0%|92.5%|96.2%|0.8337|3.8%|12.82|20.63|
|phonetic base|8|12.5%|25.0%|25.0%|0.1875|75.0%|6.77|17.74|
|phonetic ranked|8|12.5%|25.0%|25.0%|0.1875|75.0%|5.85|25.75|
|possessive base|4|50.0%|50.0%|50.0%|0.5000|50.0%|16.62|25.15|
|possessive ranked|4|100.0%|100.0%|100.0%|1.0000|0.0%|16.96|19.82|
|proper base|4|100.0%|100.0%|100.0%|1.0000|0.0%|17.63|24.27|
|proper ranked|4|100.0%|100.0%|100.0%|1.0000|0.0%|19.47|26.37|
|repeat base|76|98.7%|100.0%|100.0%|0.9934|0.0%|16.57|25.87|
|repeat ranked|76|98.7%|100.0%|100.0%|0.9934|0.0%|17.54|27.06|
|spacing base|6|83.3%|100.0%|100.0%|0.8889|0.0%|14.88|26.16|
|spacing ranked|6|83.3%|100.0%|100.0%|0.8889|0.0%|13.11|22.03|
|transposition base|80|98.8%|98.8%|98.8%|0.9875|1.2%|14.17|23.66|
|transposition ranked|80|100.0%|100.0%|100.0%|1.0000|0.0%|14.10|23.28|
|vowels base|7|100.0%|100.0%|100.0%|1.0000|0.0%|20.47|27.16|
|vowels ranked|7|100.0%|100.0%|100.0%|1.0000|0.0%|18.06|24.27|
