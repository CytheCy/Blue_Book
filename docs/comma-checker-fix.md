# Stage 3 follow-up: missed unnecessary commas

The lighthouse passage supplied during manual testing exposed a coverage gap. With recommended settings, the initial 15-pattern engine returned no comma findings for this passage. The narrow subject–predicate rule was disabled by default, rejected sentences containing more than one comma, and rejected possessive subjects. Other checks for broken grammatical connections had not been implemented. The initial completion summary overstated practical coverage.

The current catalog is version 3.1.0: 18 implemented patterns, 14 enabled by default. Explicit saved rule overrides still take precedence.

## Changes

- Enable commas.subject by default. Accept simple and possessive subjects with a directly following finite predicate or auxiliary. Evaluate each comma rather than rejecting an entire sentence with multiple commas. Preserve intervening appositives, relative clauses and parentheticals.
- Add commas.verb_object: a directly adjacent object or complement identified by dependencies. Speech verbs and intervening supplementary phrases are excluded.
- Add commas.preposition_object: an adjacent object phrase identified by dependencies. When the comma itself breaks the parse, verify a punctuation-only repair for a clear noun-phrase opening.
- Add commas.modifier: an adjective directly linked to the following noun. Commas between coordinate adjectives are preserved.
- Recover a restricted introductory event-clause pattern, including “When the alarm sounds everyone leaves.” Require separate subjects/predicates and confirmation from parsing the proposed comma boundary. The extra candidate parses share the bounded cache. Intentional dependent fragments and reporting complements remain suppressed.
- Source actions now open each rule's actual verified reference rather than always opening the Blue Book page.

These findings are probable errors, not calibrated certainty. All corrections remain explicit and undoable. The checks run in the existing parser process. No Stage 4 functionality was added.

## Source provenance

The Blue Book comma page remains the primary reference. It does not explicitly enumerate all the connected-element prohibitions above; the new rules do not invent Blue Book section numbers.

Supplementary references, retrieved 2026-12-06:

- [HyperGrammar 2 — The comma](https://our-languages.canada.ca/en/hypergrammar-2/the-comma), “Superfluous Commas,” items 1 and 2: subject/predicate, verb/object or complement, preposition/object. Published through the Government of Canada's Language Portal; copyright credited to the University of Ottawa.
- [Soka University of America — Fixing Errors and Commas](https://www.soka.edu/writing-center/fixing-errors-commas), “Unnecessary Commas”: includes adjective/modifier connections.

Metadata and popup references explicitly identify these as supplementary sources. Other advice on those pages, such as a different preference for brief introductory phrases, has not replaced the Blue Book's optional usages.

## Lighthouse reproduction

The complete supplied passage is retained locally as tests/corpus/lighthouse-regression.txt. With default rules it produces seven verified comma findings:

- keeper, trudged
- Arthur, adjusted
- violent, moods
- storm, was
- heart, skipped
- frantic, energy
- Arthur, gripped

Engine tests and an end-to-end desktop test exercise the complete passage. Further fixtures test direct objects, prepositions, quoted dialogue, Unicode, accepted punctuation, corrections, independent switches and source metadata.

This is not exhaustive correction of that passage. Existing misspellings and many interacting punctuation errors can disrupt parsing. Commas before prepositional or participial phrases can mark legitimate supplementary information, so they are not removed wholesale. Essentiality, run-on boundaries and direct address are still limited. The user passage is a development regression fixture, not an independent accuracy corpus.

The original 75-sentence holdout is unchanged. The latest rerun is artifacts/comma-evaluation-v1-latest.json; original Stage 3 measurements remain in comma-evaluation-v1.json. New rules have development positives and holdout negatives, but lack independently annotated positive holdout examples; no per-rule precision guarantee is claimed.

Restart Blue_Book to load the updated code. Commas should be enabled; existing explicit overrides are preserved. New rules appear under Unnecessary commas. Restoring recommended defaults enables the expanded subject rule if it was explicitly turned off.

## Verification

- Offscreen: 169 passed in 38.32s.
- Native Wayland: 169 passed in 38.03s.
- compileall and dependency compatibility checks passed.
- The unchanged holdout rerun remains TP 26, FP 1, FN 2 with all optional rules on. This does not establish independent accuracy for the added rules.
- Original Stage 3 performance tables are historical; the full benchmark matrix was not repeated for this detection fix. Existing incremental, rapid-editing, cancellation and shutdown tests pass.

## Underline visibility follow-up

Blue comma underlines now cover the preceding word and any existing comma, rather than only a tiny punctuation character. They use a solid 2.5-logical-pixel stroke, scaled by Qt for display density. Missing commas retain their exact insertion offset; the longer underline is only a visual and clickable range. The editor paints visible line segments from live UTF-16 Qt layouts. Spelling remains a red wavy underline. Text, cursor positions, file contents, modified state and undo behavior are preserved.

The rendered dark-theme Wayland window was captured and inspected in artifacts/comma-underlines-thicker.png. A raster test checks that the blue stroke occupies multiple pixel rows and that a correction still inserts the comma at the original boundary.
