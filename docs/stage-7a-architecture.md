# Proposed Stage 7B design

Stage 7A keeps the existing Blue_Book engine, editor, settings and scheduling paths intact. This proposal is for a separately approved implementation decision.

## Reuse the deterministic pipeline

| Existing mechanism | Proposed use |
|---|---|
| Checking controller generations and revisions | Capture revision, profile identity, block/selection identity and an immutable source snapshot. Discard deliveries when the identity or generation differs. Preserve separate cancellation tokens for AI requests. [Checking controller](../blue_book/gui/checking.py) |
| Parser sentence spans and bounded paragraph cache | Use already-computed sentence offsets to choose complete preceding and following sentences. Keep the initial worker boundary at the absolute selection span and copy only bounded context. The worker consumes prepared text and span data. [Parser](../blue_book_engine/parser.py) |
| Dialogue/region classification and delimiter continuation | Classify with the incoming delimiter state for the selected paragraph. Translate marked speech, nested quotation and continuation spans to the selection. Pass protected words, fictional terminology and explicit user permissions into validation. Treat uncertain quotation as protected pending user selection. [Region map](../blue_book_engine/regions.py) · [Delimiters](../blue_book_engine/delimiters.py) |
| Existing finding and text edits | Review one stable finding at a time using its category, source span, rule ID and confidence. Independent discovery receives only scoped prose and context. Preview validated alternatives via the existing exact expected-text edit mechanism. Convert code-point positions to the GUI's UTF-16 offsets at the boundary. [Engine API](../blue_book_engine/__init__.py) |
| Catalog and education | Resolve source references and official explanations from stable catalog IDs. Retrieve at most a few relevant rules by the deterministic candidate or an independently chosen subject. Label generated reasoning as an experimental explanation and keep it distinct from the official rule guidance. [Catalog](../blue_book_engine/catalog.py) |
| Built-in and custom editorial profiles | Serialize a bounded, non-executable preference view of the active profile and vocabulary. Mark style preferences as optional and avoid treating an author setting as a grammar rule. [Profiles](../blue_book_engine/editorial.py) |
| Document service and worker cancellation | Keep the AI queue independent of both paragraph workers and whole-document observations. Permit at most one active selection request. Cancel on new selection, revision invalidation or close. Release idle worker memory and restart only on an explicit request after a runtime failure. [Document analysis](../blue_book/gui/document_analysis.py) · [Workers](../blue_book/gui/workers.py) |

## Worker boundary and delivery

An experimental selection prototype, if approved, should start on demand. Use local file paths checked against the manifest, a CPU worker with a small thread and context budget, and private IPC. The worker should accept only the editing schema. The caller should cap request and response sizes, maintain a monotonic request ID, enforce a deadline, and validate spans, correction boundaries, source identity, protected words and catalog rules. Process-group termination provides a fallback when cooperative cancellation misses its deadline. A process crash should leave the editor usable and record an ordinary local error.

A review result can be displayed alongside the original finding as an optional second opinion. An independent result or a selection finding is a preview requiring author action. A possible finding about ambiguity, passive voice with no known agent, or a narrative distinction such as attempt versus completion should support an explanation-only response. Suppressing a deterministic finding or changing prose remains the author’s decision.

An implementation should first reproduce the selected model's accuracy, meaning-preservation and timing findings on an independent editorial sample. If no configuration clears those gates, keep the author-facing experiment explanation-only or defer production exposure. Continuous checking requires an additional native stress replay, including deterministic feedback, long-document replacement and shutdown under in-flight inference.
