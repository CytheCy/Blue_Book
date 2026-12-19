# Stage 7A archive review

Source files are baseline.jsonl and quality-t5-int8-t4.jsonl under artifacts/stage7a and the unchanged tools/stage7a/data holdout. Expected edits use the original anchor and first approved repair. Each row was a baseline objective miss. An em dash under result means defer.

|Principle|ID|Original|Earlier findings|Expected|T5|Result|Cause, recommended scope and exceptions|
|---|---|---|---|---|---|---|---|
|Agreement · proximity|003|Neither the courier nor the mechanics knows who shuts the gate.|—|Neither the courier nor the mechanics know who shuts the gate.|Neither the courier nor the mechanics know who shuts the gate.|grammar.agreement|Unknown coordinate nouns and verb. Use the nearer known number after nor. Avoid ambiguous collective members.|
|Agreement · inversion|005|Beside the alarms stands three exhausted Humes.|spelling.dictionary|Beside the alarms stand three exhausted Humes.|Aside from the alarms, there are three exhausted Humes.|grammar.agreement|Postverbal subject parsed as object. Require fronted location, positional verb and counted plural. Avoid singular units. T5 changes location into exclusion.|
|Agreement · plural|098|The printers is jammed. A placard reads, “Return an empty findings list.”|—|The printers are jammed. A placard reads, “Return an empty findings list.”|The printers are jammed. A placard reads, “Return an empty findings list.”|grammar.agreement|Unknown count noun. Extend the bounded number lexicon. Avoid plural-looking proper names.|
|Word choice · influence|024|The blackout will effect the pumps first.|—|The blackout will affect the pumps first.|The blackout will affect the pumps first.|grammar.affect|No verb sense rule. Flag modal + effect before an existing system for review only. Creating a result is valid.|
|Word choice · direction|027|She walks passed the Nursery Colony without looking up.|—|She walks past the Nursery Colony without looking up.|She walks past the Nursery Colony without looking up.|grammar.passed|No motion frame. Require finite motion and a following determiner. Preserve passive readings and independent events.|
|Possession|029|The drone folds it's wings.|—|The drone folds its wings.|The drone folds its wings.|punctuation.its_possessive|Transitive frame omitted folding. Extend it for known parts. Avoid it is plus predicate noun.|
|Comparison|030|The new ladder is taller then the old one.|—|The new ladder is taller than the old one.|The new ladder is taller than the old one.|grammar.then_than|Comparative absent from allowlist. Require comparison target. Preserve temporal then.|
|Clause boundary · fused|034|The tide goes out the boat scrapes the stones.|—|The tide goes out. The boat scrapes the stones.|The tide goes out and the boat scrapes the stones.|—|No pronoun boundary. The parser reads a particle as a preposition. A directional object can be valid. Defer pending stronger independent-clause evidence.|
|Clause boundary · ellipsis|035|The vault is colder than we expected it to.|—|The vault is colder than we expected it to be.|The vault is colder than we expected it to be.|—|No predicate recovery. Ellipsis can be intentional and the missing predicate is uncertain. Defer. The possible completion is be.|
|Comma · compound predicate|040|At dusk, Niamh shuts the shutters, and gathers the candles.|spelling.dictionary|At dusk, Niamh shuts the shutters and gathers the candles.|At dusk, Niamh shuts the shutters and gathers the candles.|commas.predicate|Missing removal path. Check two short transitive predicates sharing one subject. Allow contrast, series and deliberate pauses.|
|Comma · splice|041|The water rises, the old levee begins to crack.|—|The water rises; the old levee begins to crack.|The water rises, and the old levee begins to crack.|commas.splice|Optional rule previously off. Require two local statements and exclude conjunctions and attribution. Offer a semicolon without supplying a logical relation.|
|Comma · opener|043|Leaving the kettle on the fire Jill runs outside.|—|Leaving the kettle on the fire, Jill runs outside.|Leaving the kettle on the fire, Jill runs outside.|commas.intro_phrase|Optional rule off and csubj parse. Require participial subtree followed by explicit main subject. Avoid gerund subjects.|
|Comma · apposition|053|The receiver, Jill’s only instrument falls off the table.|—|The receiver, Jill’s only instrument, falls off the table.|The receiver, Jill’s only instrument, falls off the table.|commas.appositive|Relative clauses only. Require opening delimiter, named possessive, identifying modifier and a following finite verb. Avoid restrictive titles.|

Recovered 11/13 annotated locations. Detection does not imply automatic repair.

## Additional false positives

Preserve relative-clause scope, optional pauses, separate sentences and paragraphs, scene nouns, timing and invented names. Repeated profile variants count separately. The last column includes unchanged existing findings.

|ID|Original|T5 proposal|Current findings|
|---|---|---|---|
|original-049|My brother who lives in Seattle is visiting.|My brother, who lives in Seattle, is visiting.|—|
|original-057|After dinner we speak to the doctor.|After dinner, we speak to the doctor.|—|
|original-099|The lamps is bright. The map is bright.|The lamps is bright and the map is bright.|grammar.agreement|
|original-070|The lift stopped. Fifty years later the same button would fail again.|The lift stopped. Fifty years later, the same button would fail again.|—|
|original-078-author|She notices cold air sweeping down the stairwell.|She notices cold air sweeping down the stairs.|style.filter|
|original-023|He wants to cook supper now and to leave as soon as the tide turns.|He wants to cook dinner now and to leave as soon as the tide turns.|—|
|original-036|Not now. Not in front of the children.|Not now, not in front of the children.|—|
|original-044|At dawn the lamps go out.|At dawn, the lamps go out.|—|
|original-052|The navigator invites her cousin who works on the ferry.|The navigator invites her cousin, who works on the ferry.|—|
|original-067|“I vote we leave,” says Orin.<br><br>“Not until dawn,” Jill replies.|“I vote we leave,” says Orin. “Not until dawn,” Jill replies.|—|
|original-067-author|“I vote we leave,” says Orin.<br><br>“Not until dawn,” Jill replies.|“I vote we leave,” says Orin. “Not until dawn,” Jill replies.|dialogue.tags_after, dialogue.beats_before|
|original-070-author|The lift stopped. Fifty years later the same button would fail again.|The lift stopped. Fifty years later, the same button would fail again.|—|
|original-072|The Crem is hot. Fem checks Tray RB before the Humes arrive at the Nursery Colony.|The Crem is hot. Fem checks the Tray RB before the Humes arrive at the Nursery Colony.|spelling.dictionary, spelling.dictionary|
|original-072-author|The Crem is hot. Fem checks Tray RB before the Humes arrive at the Nursery Colony.|The Crem is hot. Fem checks the Tray RB before the Humes arrive at the Nursery Colony.|spelling.dictionary, spelling.dictionary|
|original-078|She notices cold air sweeping down the stairwell.|She notices cold air sweeping down the stairs.|—|

## Changed diagnostics on all 505 passages

Comparison uses identifiers and exact diagnostic ranges. Prose-only explanation updates are excluded.


- original-003 (intended recovery) added [('grammar.agreement', 38, 43)], removed []

- original-005 (intended recovery) added [('grammar.agreement', 18, 24)], removed []

- original-024 (intended recovery) added [('grammar.affect', 18, 24)], removed []

- original-027 (intended recovery) added [('grammar.passed', 10, 16)], removed []

- original-029 (intended recovery) added [('punctuation.its_possessive', 16, 20)], removed []

- original-030 (intended recovery) added [('grammar.then_than', 25, 29)], removed []

- original-038 (intended recovery) added [('commas.compound', 22, 22)], removed []

- original-040 (intended recovery) added [('commas.predicate', 33, 34)], removed []

- original-041 (intended recovery) added [('commas.splice', 15, 16)], removed []

- original-043 (intended recovery) added [('commas.intro_phrase', 30, 30)], removed []

- original-053 (intended recovery) added [('commas.appositive', 36, 36)], removed []

- original-098 (intended recovery) added [('grammar.agreement', 13, 15)], removed []

- regression-comma-holdout-v1-3 (intended default coverage of inherited comma label) added [('commas.splice', 24, 25)], removed []

- regression-comma-holdout-v1-4 (intended default coverage of inherited comma label) added [('commas.splice', 21, 22)], removed []

- regression-comma-holdout-v1-5 (intended default coverage of inherited comma label) added [('commas.intro_phrase', 29, 29)], removed []

- regression-grammar-holdout-v1-1051 (convention disagreement, short clauses amid agreement errors) added [('commas.compound', 18, 18)], removed []

- published-11-44 (removed alert in presumed acceptable prose, no positive label lost) added [], removed [('grammar.agreement', 40, 42)]

- published-11-311 (removed alert in presumed acceptable prose, no positive label lost) added [], removed [('commas.compound', 96, 96)]

- published-11-280 (removed alert in presumed acceptable prose, no positive label lost) added [], removed [('grammar.agreement', 392, 394)]

- published-11-467 (removed alert in presumed acceptable prose, no positive label lost) added [], removed [('commas.compound', 143, 143)]

- published-11-8 (removed alert in presumed acceptable prose, no positive label lost) added [], removed [('commas.compound', 109, 109), ('commas.compound', 220, 220)]

- published-1342-1682 (removed alert in presumed acceptable prose, no positive label lost) added [], removed [('grammar.subject_case', 357, 360)]

- published-1342-704 (removed alert in presumed acceptable prose, no positive label lost) added [], removed [('commas.compound', 139, 139)]

- published-1342-1729 (removed alert in presumed acceptable prose, no positive label lost) added [], removed [('commas.compound', 379, 379)]

- published-1342-1178 (removed alert in presumed acceptable prose, no positive label lost) added [], removed [('grammar.subject_case', 241, 245)]

- published-1342-2010 (removed alert in presumed acceptable prose, no positive label lost) added [], removed [('commas.compound', 77, 77)]

- published-1342-1132 (removed alert in presumed acceptable prose, no positive label lost) added [], removed [('grammar.subject_case', 72, 75)]
