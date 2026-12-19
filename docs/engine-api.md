# Blue_Book engine API

The `blue_book_engine` package has no PySide6 imports. Copy/install the package onto another application's Python path, install native Hunspell plus en_US dictionaries, then:

```python
from blue_book_engine import CheckConfig, Category, check
from blue_book_engine.dictionary import Hunspell
from blue_book_engine.spelling import SpellingAnalyzer, SpellingOptions

# Convenient one-shot API (loads and releases a dictionary each call):
findings = check('A mispelled word.')

# Preferred repeated-use API, owned by the integrating application's worker:
dictionary = Hunspell()  # optional directory argument, en_US.aff and en_US.dic
try:
    analyzer = SpellingAnalyzer(dictionary)
    findings = analyzer.check(
        'A mispelled word.', CheckConfig(),
        options=SpellingOptions(), personal=frozenset({'zorblax'}),
        revision=42, cancelled=lambda: False, suggestions=False,
    )
    replacements = dictionary.suggest(findings[0].original_text)
finally:
    dictionary.close()
```

All checks are local. Imports alone perform no native/model loading or scheduling; the current version reads packaged rule metadata. `check` rejects non-string input. The synchronous API is suitable for caller-owned background execution. `Hunspell` serializes native calls with an RLock, releases the GIL during ctypes calls, and bounds lookup/suggestion caches (8192/512). Close after workers finish; do not use a closed instance. Cancellation is checked between tokens; a native suggestion call cannot be interrupted. Avoid unbounded suggestion queries: the analyzer skips tokens longer than 128 code points.

`tokenization.tokens(text)` yields immutable `Token(start,end,text)` records. Ranges refer to the original string, with combining marks included. Analysis normalizes NFC and curly apostrophes only in lookup copies. URLs, email addresses, inline/fenced code, Markdown link destinations and alphanumeric identifiers (by default) are skipped. Prose inside emphasis or link labels remains eligible. Hyphenated compounds are accepted if Hunspell accepts the whole word or all components. Personal words also accept possessive `'s`. Capitals and acronyms are checked rather than automatically accepted. These are conservative prose heuristics, not a Markdown parser or language detector.

`CheckConfig` independently enables categories and stable rule identifiers. Disabling a category wins over an override. `rules.RULES` registers spelling and implemented comma patterns; deferred inventory entries do not run. `execute_rules(text, config, providers)` is a GUI-independent dispatcher for future providers using the `Rule` protocol; it checks upper bounds and preserves overlapping/zero-length findings. `RuleDefinition` supports category, subcategory, conditions, exceptions, source reference, ignore options and positive/negative example metadata. These are contracts, not grammatical analysis.

`Finding` is frozen and contains `rule_id`, `category`, `rule_name`, `start`, `end`, `original_text`, `explanation`, tuple `suggestions`, `severity`, `confidence`, `definite`, optional `source_reference`, and `revision`. Ranges are half-open Python **code-point** offsets in the exact snapshot. `0 <= start <= end <= len(snapshot)`; equal endpoints represent an insertion. Severity and confidence are independent. Constructors validate ordered nonnegative ranges and confidence; rule dispatch validates upper bounds. Providers must supply original text and revision consistently.

Qt cursor positions count UTF-16 units. `to_qt_position` / `from_qt_position` convert individual boundaries and reject surrogate interiors. The GUI builds a linear boundary map for each analyzed paragraph. Combining sequences are multiple code points; astral emoji are one code point but two UTF-16 units. Use the editor's normalized LF/raw Unicode snapshot, not the disk's CRLF bytes. GUI paragraph findings use paragraph-relative offsets plus the live block position; standalone findings use full input offsets.

## Desktop adapter

`CheckingController` observes `contentsChange` on the GUI thread. One configurable single-shot timer (300 ms default, 50–5000 ms) coalesces edits. Only affected blocks are dirtied; initial/configuration checks enumerate blocks. Recent/cursor and first visible blocks get priority. Batches contain up to 32 blocks or approximately 16K characters (one exceptionally long block can exceed this budget). Snapshots are copied only for the next batch, never the full manuscript per keypress. A single-worker QThreadPool executes spelling; Stage 3 adds a separate single-worker grammar pool. No idle polling runs.

A generation invalidates jobs on edits, configuration changes and document replacement; findings carry the text revision. Completion is a GUI-thread QObject slot, checks generation plus exact text and block identity, and retains dirty work when stale results are rejected. Removed Qt block handles can still report valid, so document membership/user-data identity are also checked. A cancellation Event stops token iteration. Shutdown stops the timer, invalidates work, clears queued jobs, waits for running calls, then destroys Hunspell. A continuous typing stream deliberately postpones analysis until a pause.

`Decorations` uses QSyntaxHighlighter block formats, with category/severity styling, rather than modifying the document. Only dirty or newly decorated blocks are repainted. Other paragraphs retain native block-relative formats as text moves. Text, modified state and undo history are preserved. Stage 3 renders zero-length insertions using adjacent-word decoration while retaining exact insertion offsets. Multi-paragraph rules will need a larger contextual snapshot provider and a range splitter; those contracts do not imply implemented grammar rules.

Click lookup uses UTF-16 block ranges. The reusable native QMenu displays finding metadata, explicit correction actions and ignore actions. Suggestions load lazily in the same serialized worker pool. Corrections require the current generation and exact original text, and use one QTextCursor edit block. Future providers may supply multiple replacement strings directly and metadata for severity, confidence and source. Qt supplies Escape, outside-click dismissal, keyboard menu navigation and screen constraints. Native Wayland popup grabs require compositor input focus/serial; unattended programmatic popup launches can be rejected.

Ignore Once uses a tracked QTextCursor and rule ID. Nearby edits move its range; changed text or changed token boundaries cease matching. An edited occurrence that is re-created by undo may be flagged again. Ignore All is keyed by rule and normalized word for the current document session. New/Open clears both; toggling categories preserves them. Neither is saved to disk or added to the personal dictionary.

`PersonalDictionary(path)` is independent of Hunspell and Qt. The desktop uses `$XDG_DATA_HOME/Blue_Book/personal-dictionary.json` (normally `~/.local/share/Blue_Book/`). Entries are NFC/casefold matched, apostrophe variants are equivalent, and display spelling is retained. Single tokens up to 128 code points with at least one letter are accepted. JSON writes use same-directory atomic replacement; invalid JSON/encoding/shape loads an empty dictionary with a visible error and preserves damaged bytes as `.damaged` before the next edit. Existing backups are never overwritten. Import/export is UTF-8, one word per line; invalid imports fail atomically, blanks are ignored, duplicates collapse. No system dictionary is changed. Simultaneous editing from multiple Blue_Book processes is not coordinated.

## Stage 3 comma engine

The Stage 2 description above is historical. The current registry includes spelling and 18 comma pattern providers; deferred rules appear only in the catalog. Importing now reads small packaged JSON metadata, but performs no model, native-library or GUI loading.

~~~python
from blue_book_engine import Category, CheckConfig
from blue_book_engine.commas import CommaAnalyzer
from blue_book_engine.parser import SpacyParser

# Own and reuse this analyzer in a background worker.
analyzer = CommaAnalyzer(SpacyParser())
config = CheckConfig(
    frozenset({Category.COMMAS}),
    rule_overrides={"commas.splice": False},
    check_narration=True, check_dialogue=True,
    show_optional=False, suppress_low_confidence=True,
    serial_comma="either",  # either / require / omit
)
text = '“We found the passage” she said.'
for finding in analyzer.check(text, config, revision=3, cancelled=lambda: False):
    print(finding.classification, finding.explanation, finding.source_reference)
    # Only call after approval and validating the caller's current revision:
    corrected_snapshot = finding.corrections[0].apply(text)
~~~

SentenceParser.parse returns immutable ParsedParagraph, containing ParsedToken records and sentence token-index intervals. Token heads are indices into the paragraph token tuple. POS, dependency, tag and lexical information stay behind this Qt-independent boundary. SpacyParser loads CPU-only spaCy/model lazily, excludes NER and lemmatizer, and uses a memory zone to release transient vocabulary. It caches at most 256 paragraphs, each at most 8,192 characters; paragraphs beyond 24,000 characters bypass parsing. A cache key is exact paragraph text: edits naturally invalidate it, and old entries age out. Callers must serialize access to each parser instance.

All comma findings carry qualitative classification (definite, probable or optional). Existing spelling fields remain compatible. Display ranges decorate adjacent real text for an insertion; TextEdit retains exact correction boundaries. A Correction has a display label and an immutable edit tuple (start, end, expected, replacement). Its apply method validates bounds, overlap and expected originals before producing a string. It does not authorize mutation of an external editor. The desktop validates its generation and anchored original text, validates every edit against the paragraph snapshot, then applies descending edits in one Qt undo block.

The two desktop controllers share block user data and one highlighter but own separate single-thread pools, cancellation events, generations and timers. Spelling never queues behind grammar/model initialization. Both preserve the other category's findings when committing or clearing their own. Root controller enumeration exposes both categories. Grammar parses a paragraph once for all applicable rules; optional splice checks additionally parse candidate clause halves through the same cache. Model loading or one spaCy parse cannot be interrupted halfway; cancellation is checked before/after work and between sentences/findings. Shutdown waits for both pools.

Incremental units are Qt paragraphs, not isolated sentences. Editing a paragraph reparses all its sentences, supplying context for changed sentence boundaries within it. Split/merge edits dirty the resulting paragraph range. Cross-paragraph grammatical relationships are not inferred; multi-paragraph dialogue continuation is deferred. Long paragraphs remain a Qt layout/snapshot limitation. Visible and cursor blocks are prioritized; initial work uses the existing 32-block/about-16K-character batches. The desktop now injects ProcessParser: a lazy spawned CPU subprocess executes parsing behind the same protocol, isolating model imports and inference from the GUI GIL. The grammar thread waits for immutable parse results while the GUI and spelling worker remain available. Call ProcessParser.close after outstanding work finishes; the desktop shutdown does so. The in-process SpacyParser remains the default for standalone integrations. Process spawning adds interpreter/IPC overhead and keeps a model process resident after checking is disabled; it does no parsing while disabled.

Comma marks use palette-adapted solid blue underlines with a 2.5-logical-pixel stroke, extending across the adjacent word and any existing comma; spelling keeps its red wavy underline. The editor paints only visible segments using Qt's live line layouts, including wrapping and scrolling. Both hit testing and drawing use display ranges; correction anchors retain the exact punctuation range. An overlap retains the spelling wave and adds an overline cue. Both findings remain enumerated and the popup offers an “Also” action to inspect the other. These are layout formats only, with no inserted placeholder characters or document modifications.

The source URL opens only when the user selects the reference action. Checking, model inference and corrections operate offline. Missing parser/model errors surface in the status bar; spelling and editing remain available. Install the pinned model separately when installing from pyproject instead of requirements.txt.

The catalog 3.1.0 follow-up adds default connected-element checks and guarded introductory-boundary recovery. See [current coverage and supplementary source provenance](comma-checker-fix.md). Missing-comma recovery and preposition/object validation may request cached punctuation-only candidate parses in addition to the base paragraph parse.

## Stage 4 punctuation API

```python
from blue_book_engine import CheckConfig, Category
from blue_book_engine.punctuation import PunctuationAnalyzer
from blue_book_engine.commas import CommaAnalyzer

commas = CommaAnalyzer()  # lazy, local spaCy parser
punctuation = PunctuationAnalyzer(commas.parser)  # share cache and parse records
config = CheckConfig(frozenset({Category.COMMAS, Category.PUNCTUATION}))
text = "Its raining."
findings = commas.check(text, config) + punctuation.check(text, config)
# Caller must obtain explicit approval before applying:
corrected = findings[0].corrections[0].apply(text)
```

`PunctuationAnalyzer.check` takes the same `revision` and `cancelled` arguments as
CommaAnalyzer. It adds `completed=False` (live-safe default), `continuation=False`
and `incoming_brackets=()` for paragraph boundary context. A caller can request
finalized checks with `completed=True`; it must supply real completion evidence.
Offsets remain Python code points relative to the exact input snapshot. Corrections
validate all original substrings and edit bounds. Apply the returned immutable edits
in one caller-owned undo transaction only after revision validation and user approval.

`CheckConfig` adds independent `punctuation_narration`, `punctuation_dialogue`,
`punctuation_optional`, `em_dash_spacing` (`either`, `closed`, `spaced`) and
`ellipsis_representation` (`either`, `unicode`, `dots`). Unknown convention values
produce no convention findings. Per-rule overrides use permanent `punctuation.*`
identifiers. `PUNCTUATION_RULES` lists executable patterns; `PUNCTUATION_METADATA`
includes deferred inventory entries. No Qt import is required.

`blue_book_engine.delimiters.advance(paragraph, incoming)` returns an immutable
`DelimiterState(quote, brackets)`. Cache outgoing state per paragraph, invalidate the
edited paragraph, and recompute successors until outgoing state stops changing.
Repeated opening double quotes at paragraph start continue an existing speaker.
Straight/curly apostrophes are not quotation-state delimiters. Bracket state is bounded
at 64 levels; patterns skip paragraphs over 24,000 characters. General single quote
nesting and semantic quotation scope remain deferred. For multi-paragraph library
clients, analyze paragraphs separately with their incoming state; the convenience
`check(text)` remains a synchronous conservative check without document finalization.

PunctuationAnalyzer retains a caller-owned LRU of at most 256 exact text/context
results, with at most 8,192 characters and 128 findings per cached entry. `hits`,
`misses` and `cache` expose instrumentation. Cache keys include enabled rules,
conventions, narration/dialogue policy, finalization and boundary state. Reused
findings receive the current caller revision. Cancelled checks are never cached.

## Stage 5 core grammar

```python
from blue_book_engine import check, CheckConfig, Category
from blue_book_engine.grammar import GrammarAnalyzer
from blue_book_engine.parser import SpacyParser

config = CheckConfig(frozenset({Category.GRAMMAR}),
    rule_overrides={"grammar.article": False}, narration_tense="present")
parser = SpacyParser()  # lazy; imports alone do not load native code or Qt
analyzer = GrammarAnalyzer(parser)
findings = analyzer.check("The container of batteries are empty.", config,
                          revision=7, completed=True)
# Display corrections; only apply after explicit approval and revision validation.
corrected = findings[0].corrections[0].apply("The container of batteries are empty.")
```

Reuse the same parser for `CommaAnalyzer`, `PunctuationAnalyzer`, and
`GrammarAnalyzer`. `check()` also shares one parser across those categories.
`GrammarView` supplies dependency children, clause subjects, coordinated case roles,
and conservative lexical number; bounded `MORPH` supplies verified inflections.
No unknown-word or name-gender inference is performed. The parser's lemma field
is not trusted as a morphological dictionary (lemmatization is excluded).

New independent options: `grammar_narration=True`, `grammar_dialogue=False`,
`grammar_optional=False`, `grammar_probable=False`,
`grammar_suppress_uncertain=True`, `grammar_dialogue_reviews=False`.
To request probable dialogue findings, enable dialogue and probable errors, and
turn off uncertain suppression. Fragments/negation in dialogue additionally need
`grammar_dialogue_reviews`. Narration tense preference defaults to `unspecified`;
`present` and `past` are stored preferences only, with no consistency enforcement.
The desktop persists this preference in application settings; separate per-file
metadata is not implemented. `completed` gates optional fragments; the adapter
never finalizes the current composing paragraph for fragment review.

Disabled rules are excluded from dispatch. Lexical-only configurations do not
start a parser; syntactic rules have lexical candidate gates. Findings keep
code-point correction offsets and independent display ranges; the Qt adapter maps
both to UTF-16. Fused clauses provide a semicolon edit or a two-edit period and
capitalization alternative, without inventing a conjunction. Some findings are
explanation-only. Generation/snapshot/expected-text checks and one undo transaction
are inherited from Stage 4.

The process adapter now keeps a bounded 256-entry parent LRU in addition to the
child parser LRU, avoiding repeated IPC when categories share a paragraph. Entries
over 8,192 characters are not cached; paragraphs over 24,000 characters bypass
analysis. This uses additional bounded memory for immutable token records.
Spelling retains its independent worker. Grammar uses existing visible/cursor
priority, 32-block/16 KiB batches, cancellation and stale-result rejection.
Delimiter state now propagates when either Grammar or Punctuation needs dialogue
classification. Grammar's dash underline is distinct from the red spelling wave,
blue comma stroke and purple punctuation dash-dot. Popup Also actions preserve
distinct overlaps. Exact duplicate structured corrections retain the earlier
category owner. Broad semantic conflict arbitration remains deferred.

Stage 6 adds `FictionAnalyzer`, `FictionDocument`, declarative `CustomRule`, `EditorialProfile`, `DocumentIndex` and statistics APIs. See [fiction engine integration](fiction-engine.md) for lifecycle, offsets, cancellation and limitations.

## Stage 6C integration points for a future optional provider

The editor already supplies immutable paragraph text, incoming delimiter state and a completion flag to paragraph analyzers. An integration can use the effective CheckConfig for category, rule, profile and narration/dialogue preferences. FictionDocument supplies a caller-owned whole-document session for document-level observations. Its private block IDs are session-local. The source text and IDs should travel together when an analysis job needs surrounding paragraphs.

CheckingController captures a generation, content revision and the selected (block, text) pairs at dispatch. Its GUI-thread completion slots gate publication on generation, block validity and unchanged snapshot text. DocumentAnalysis uses its own epoch and cancellation event. These are separate lifetimes. A future adapter would need to capture the document instance as well as the revision at submission and preserve those identities until publication.

The controller schedules the cursor and visible blocks first, coalesces dirty work by block and shares a parser across paragraph categories. Spelling uses its own single-worker pool. Objective partial findings can reach the editor before Style completes. Document observations use a debounced single-worker service after paragraph workers settle. An optional provider can use the same cancellation predicate at work boundaries and return immutable results through queued signals. A blocking external operation would require its own cancellation and shutdown strategy.

Finding uses half-open code-point ranges against the exact submitted text. The display range may differ from the edit range, including for insertions. Related ranges follow the finding's coordinate system. GUI installation converts ranges to Qt UTF-16 and keeps cross-paragraph related locations relative to the finding's block. Rule ID, category, classification, explanation, rule name and source reference carry attribution. A provider would need its own stable source and rule identifiers.

Correction contains a label and one or more TextEdit values. The editor previews a proposal, checks its live generation, document and selected text, validates every expected substring and boundary, then applies the selected edits in reverse order in a single undo transaction. A provider can supply observations without edits. Applying any proposed change remains an explicit editor action. These are integration points in the existing code. Stage 6C adds no provider runtime.

## Stage 8A refinements

No analysis service or extra model is required. The desktop and public API share the same catalogs. Settings still use stable string identifiers. A saved override wins over a recommended default, and a disabled category prevents execution without changing the override.

- New comma paths are `commas.series`, `commas.appositive` and `commas.predicate`. The first two activate formerly deferred principles. `commas.splice`, `commas.address` and `commas.intro_phrase` now default on for supported evidence. Weaker terminal address and fallback splice paths still require optional visibility.
- `punctuation.hyphen_compound` checks a narrow class of numbered adjectives. `punctuation.spacing` now defaults on for internal double spaces between letters. Extra spaces after punctuation still require optional punctuation. The separate spelling switch is `spelling.dictionary`. Personal words are respected before suggestions.
- New grammar switches are `grammar.affect`, `grammar.passed`, `grammar.lose`, `grammar.supposed`, `grammar.whose` and `grammar.were`. The affect review is explanation-only. The were review requires probable findings and uncertain suppression off. For grammatical review of speech, enable `grammar_dialogue`, `grammar_probable`, set `grammar_suppress_uncertain=False`, and choose an appropriate dialogue policy. Conservative and punctuation-only policies continue to suppress grammatical rewrites of speech.
- These grammar paths inspect the original text and existing dependency graph. There is no new corrected-text parsing loop. The older, bounded comma counterfactuals remain. A shared parser and caller-owned analyzers amortize cold loading. The one-shot API constructs a fresh parser each call.
- For insertions, `start == end` remains the correction point. The adjacent display span may cover a word. A suggestion can contain multiple validated edits. Consumers must preserve every edit and guard against a changed revision. Display the explanation even when there is no correction. An observed diagnostic and a verified repair are different measurements.

The [rule inventory](../stage8a/rules.md), [development example](../stage8a/diagnostic.md) and [verification notes](../stage8a/README.md) describe evaluation scope and exceptions. Use the active catalogs for current defaults where historical stage reports differ.
