# Stage 4 engine and desktop integration

Punctuation extends the existing immutable `Finding`, `TextEdit`, `Correction`,
`CheckConfig`, JSON catalog, rule registry, parser protocol and Qt worker adapter.
There is no second parser, model or external service. Dependencies are unchanged.
Every executable punctuation entry has a permanent ID and independent persistent
switch. The catalog distinguishes source classification from diagnostic certainty.
All current source principles have restricted coverage; seven inventory entries
are deferred and absent from executable controls.

Punctuation also keeps a 256-entry exact-text/context LRU, excluding text over
8,192 characters and paragraphs with over 128 findings. Cache hits preserve
immutable corrections and refresh the revision; configuration and boundary state
are part of the key.

The grammar worker calls CommaAnalyzer and PunctuationAnalyzer with the same
ProcessParser. The parser's 256-entry, 8,192-character-entry LRU remains bounded;
24,000-character paragraphs bypass expensive patterns. Punctuation invokes parsing
only for semicolon/because, semicolon/transition, verb/colon/list, or explicitly
finalized missing-period candidates. Character and lexical patterns never load a
model. Neither grammatical category enabled means no grammar jobs; spelling has
its own independently controlled worker. A previously loaded parser remains idle
until application shutdown, as in Stage 3.

Paragraph jobs retain visible/cursor priority, 32-block/16 KiB batches, cancellation
between calls, exact snapshot/generation rejection and UTF-16 mapping. Boundary
state stores the outgoing double quotation and bracket stack in existing block
userdata. Edited paragraphs recompute a cheap transition from their predecessor;
changed output queues the successor, stopping at a fixed point. A quote-state
change can require work through the remaining manuscript; this work is bounded
into scheduled batches rather than a synchronous manuscript rescan per keystroke.
The boundary transition scans only selected paragraph text. Very long individual
paragraphs can still cost layout and transition time on Qt's thread; that is a
known limitation, not a hard latency guarantee. General nested single-quote state
is not implemented; valid nested quotations and apostrophes are accepted.

Punctuation uses a purple dash-dot underline and spelling a red wave. Existing
comma marks retain their thicker blue solid stroke. Shape distinguishes categories
without relying only on color; theme-sensitive punctuation colors adapt to light
and dark palettes. Zero-length findings display on the adjacent character and keep
their exact insertion offset. The highlighter changes layout only. Related edits
use the existing explicit-approval popup and one undo transaction; revision,
expected text and nonoverlapping edit bounds are validated before mutation. Rule
source actions now resolve metadata from both catalogs. Full assistive technology,
physical Wayland interaction and theme contrast review remain manual work.

Coordination is deliberately narrow:

- Existing comma providers own comma-splice and attribution-comma insertion.
- Punctuation owns redundant terminal commas and American quotation relocation.
- Exact duplicate structured corrections in the grammar batch retain one owner.
- Abbreviation double periods suppress an overlapping malformed-ellipsis review.
- A contraction/possessive punctuation finding owns a spelling finding on exactly
  the same token; disabling Punctuation rechecks and restores spelling ownership.
- Distinct overlaps remain findings and can be reached through popup Also actions.

No rule suggests combining adjacent sentences. A comma-splice semicolon correction
therefore receives no opposite punctuation warning unless its resulting text
independently violates a supported semicolon condition. Broad semantic overlap
arbitration is intentionally avoided.

Conventions are persisted separately under `punctuation/*`. Both em dash spacing
choices and all usual ellipsis forms are accepted by default. A selected convention
still requires its rule enabled and optional findings shown. Singular names ending
in S accept both apostrophe conventions; no unreliable name-normalization switch
is exposed. General possessive, prefix, lexical compound, quotation scope,
colon-capitalization, slash and ampersand prescriptions are deferred. Those limits
are in the rule reference and catalog rather than advertised as working controls.

Performance review also found that the Stage 3 dispatcher filtered its entire dirty
queue twice for every bounded batch. Stage 4 validates at most 64 queued handles
per dispatch, validates selected handles against current document identity, and
schedules another bounded cleanup when only deleted blocks remain. This avoids
quadratic GUI work during large loads and quote-state propagation while preserving
stale-block rejection and visible-text priority.

Cross-paragraph state participates in analysis, but current GUI diagnostics remain
anchored to a single paragraph (for example, an insertion at its end). A decoration
or popup correction spanning several blocks is not implemented. Missing outer
closures that would require an ambiguous cross-paragraph repair remain suppressed.

A downstream state change recruits successor paragraphs into the current bounded
batch (up to 32 blocks/16 KiB) before dispatch. This avoids one worker round trip
per paragraph when an early quotation changes the remainder of a manuscript.
Unchanged outgoing state still stops propagation immediately.
