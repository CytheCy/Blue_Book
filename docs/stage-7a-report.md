# Stage 7A local AI evaluation

The reference host is the HP EliteBook 830 G5 with a Core i5-8350U, four physical cores, eight logical threads, 16 GiB RAM and Fedora 44 on KDE Wayland. The machine was on AC with its existing powersave governor. CPU workers ran in Linux network namespaces with only the disconnected loopback interface. The hardware remained in ordinary desktop use. All inference inputs were authored fixtures, frozen evaluation records, or excerpts from public-domain books.

The Stage 6 closure provides the comparison floor. It recorded 461 offscreen passes, 457 native Wayland passes and four compositor-dependent skips, with a 408.1 MiB deterministic peak, 86.1 MiB pre-parser idle, and highest pooled typing percentiles of 6.53 ms at p95 and 18.48 ms at p99. Stage 7A reran the unchanged offscreen suite and obtained 461 passes. Native editor workload replays used the existing tools. [Stage 6 closure](stage-6c-report.md) · [Stage 7A offscreen run](../artifacts/stage7a/tests-offscreen.txt)

## Method

- **Holdout and development.** The freeze contains 505 passages, including 137 new authored profile-specific cases, 138 inherited rule-label cases and 230 public-domain extracts presumed acceptable. The authored set has 39 objective-error, 85 clean, six ambiguity and seven preference cases. Eleven development cases are separate. The original datasets and their existing hashes were preserved. Per-case records record exact anchors and approved replacements where available, dialogue and vocabulary protections, source, profile, and review status. The fixed comparison panel has 75 requests. Its 56 authored cases are eligible for span-level scores. The additional cases sample historical prose and inherited labels whose location or acceptability still needs adjudication. [Freeze and panel](../tools/stage7a/data/)
- **Mode A.** The worker receives a single deterministic candidate. The ablation adds verified guidance, then source context, then the profile. The records label candidates by origin. Controlled cases include meaningful qualifiers, nonvisual uses of perception verbs, and relatives with different readings. Verdicts are advisory. The counterfactual counts supported findings a model would have rejected.
- **Mode B.** The language model starts from the unannotated passage. Authored-case detection is scored from class, overlap with the annotated location, and for the rewrite-only provider the actual changed region. Objective-only scores exclude positive ambiguity and preference cases. Exact acceptable corrections require equality to a frozen approved rewrite. The coverage metric assesses detection overlap. Free-form grammatical explanations require direct inspection. The engine/AI union de-duplicates same-category overlapping findings without using annotations. False-positive counts and additional genuine findings refer to the annotated test sample. The T5 adapter uses the passage field to return a rewrite.
- **Mode C.** A new present-tense passage has a seeded agreement error. Complete sentence prefixes approximate 20, 50, 100, 250 and 500 words. The worker is already loaded for the inference timings. The benchmark distinguishes client wall time, first streamed token, prompt and generation rates, and sampled process-tree RSS. Startup includes initialization through the health check. A cache-advised run requests per-file page-cache eviction on Linux. This estimates a cold load at the individual file level. Values with fewer than 20 observations use medians and observed maxima.
- **Safety and statistics.** Fixed case labels and small direct editorial audits supplement automatic validation. A schema-success count measures structurally valid delivery. Dialogue violations are counted even when blocked. The automated sensitive-token screen supplements direct meaning judgment. Wilson 95% intervals in the summary are descriptive because multiple profile and context variations can share a passage. The examples and ranking require independent human review before an acceptance decision.

[Research comparisons](stage-7a-research.md) · [Pinned model manifest](../tools/stage7a/models.json) · [Reproduction commands](../tools/stage7a/README.md) · [Raw benchmark records](../artifacts/stage7a/) · [Machine-readable summary](../artifacts/stage7a/summary.json)

## Model comparison

Precision, recall, false positives and validation use the authored cases run for each configuration. The matched comparisons below and in the summary control for different samples. The two warm columns show attempted wall time, including outputs that failed validation. Sentence latency uses Mode A for instruction models and a short Mode B rewrite for T5. Paragraph latency uses the approximately 100-word fixture. The LLM caps were 80 review tokens, 160 independent detection tokens and 360 selection tokens.

| Model | Params | Quant | Download | Peak AI RSS | Cold load | Warm sentence | Warm paragraph | Authored N | Precision | Recall | Extra objective hits / safe repairs | False positives | Meaning changes observed | Output passed validation | Live | Manual selection |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Granite 4.0 350M | 0.352B | Q4_K_M | 0.237 GB | 479 MiB | 0.86 s | 1.83 s | 2.37 s | 33 | — | 0.0% | 0 / 0 | 0 | 0 observed | 22/33 | Below gate | Below gate |
| Qwen3.5 0.8B | 0.8B | Q4_K_M | 0.533 GB | 927 MiB | 1.78 s | 5.30 s | 21.71 s | 28 | 50.0% | 18.8% | 2 / 0 | 3 | ≥2 | 6/28 | Below gate | Below gate |
| Qwen3.5 2B | 2B | Q4_K_M | 1.281 GB | 1,805 MiB | 3.46 s | 13.91 s | 44.71 s | 25 | 0.0% | 0.0% | 0 / 0 | 9 | 0 observed | 9/25 | Below gate | Below gate |
| Qwen3.5 2B | 2B | Q5_K_M | 1.435 GB | 1,631 MiB | 1.78 s | 10.89 s | 30.65 s | 12 | 0.0% | 0.0% | 0 / 0 | 5 | ≥1 | 5/12 | Below gate | Below gate |
| Granite 4.1 3B | 3.4B | Q4_K_M | 2.100 GB | 3,665 MiB | 4.70 s | 17.04 s | 72.31 s | 14 | 50.0% | 22.2% | 2 / 0 | 2 | ≥1 | 9/14 | Below gate | Below gate |
| Vennify T5-base grammar correction | 0.22B | ONNX int8 | 0.253 GB | 740 MiB | 2.45 s | 1.45 s | 4.81 s | 137 | 54.5% | 34.6% | 13 / 12 | 15 | ≥2 | 134/137 (text adapter) | Below gate | Narrow research only |

The large-model latency measurements used four threads. The 350M, 0.8B and T5 rows used two threads for latency. Cold loading used per-file Linux cache eviction advice. Meaning-change counts are observed lower bounds from direct Mode B inspection. They exclude rejected proposals and the separate passage probes. The T5 validation column measures locally adapted text. The remaining rows measure schema and field validity.

The Qwen 2B Q5 selection requests took 35.22 seconds at 20 words and 30.65 seconds at 100 words. Both failed field validation, and its 10.89-second review response truncated. Q5 used a larger weight file than Q4. The measured peak for this invocation was lower, which is a result of this run and runtime configuration. [Q5 performance](../artifacts/stage7a/performance-qwen2-q5-t4.jsonl) · [Verified file sizes and digests](../artifacts/stage7a/install-verification.json)

One Q5 output returned the literal string “null” as a replacement for a causal clause. The original validator accepted it as text. The final validator rejects this particular multiword replacement and verifies both selection-relative and document-relative locations. Historical scores preserve the actual outcomes. [Final validation probes](../artifacts/stage7a/release-validation/reliability-validator.jsonl)

## Concurrent native editor replay

The AI-disabled and AI-active runs each exercised 100,000 repeated-prose words in three fresh native Wayland processes. Each row pools 300 timed keystrokes. The AI replay used Qwen3.5 0.8B Q4_K_M, two CPU threads, and nice +5, with repeated 250-word selection requests in a separate worker.

| Workload | Typing p95 / p99 | Paragraph workers | End to end | Scroll p95 | Popup suggestions | Peak combined RSS |
|---|---:|---:|---:|---:|---:|---:|
| AI disabled | 4.98 / 7.87 ms | 12.11 s | 12.92 s | 6.46 ms | 41.23 ms | 294.6 MiB |
| Qwen 0.8B on two threads | 4.83 / 12.79 ms | 18.69 s | 19.68 s | 11.80 ms | 60.26 ms | 1,221.7 MiB |

Both rows met the pooled typing thresholds. The median end-to-end deterministic analysis took 6.76 seconds longer under simultaneous inference. Average combined CPU use rose from approximately 0.92 to 2.91 logical-core equivalents. In the separate busy worker probe, the test terminated in-flight AI while leaving the editor running and measured visible spelling and grammar delivery throughout. The document lifecycle workload rotated editorial profiles, replaced twelve documents, and checked for release of the previous block objects. This is automated Qt interaction under native Wayland. The tests cover the repeated corpus under the measured scheduling and workload. [Concurrent records](../artifacts/stage7a/concurrent.jsonl)

## Reliability

The independent validator rejected malformed JSON, duplicate keys, unsupported references, stale document identity, ambiguous and fabricated quotes, protected edits, excessive input and overlapping finding ranges. A missing file, a directory passed as a model, and a corrupt GGUF all failed locally before serving. The Granite worker recovered after a deliberately killed process. The in-flight hard cancellation stopped its process in 1.57 seconds including the kill fallback. Eight further requests stayed within about 1.27 MiB of their first settled RSS. The unconstrained comparison returned a plain sentence, while constrained generation emitted parseable objects on that probe. Full evaluation reveals additional failures after parsing, including contradictory abstentions, fabricated quotes and unacceptable replacements. [Validator records](../artifacts/stage7a/reliability-validator.jsonl) · [Worker probes](../artifacts/stage7a/reliability-granite350-q4.jsonl)

The busy probe measured median spelling feedback of 317.70 ms with AI disabled and 320.75 ms with inference. Grammar feedback was 397.04 and 412.65 ms, respectively. Hard cancellation while the editor was alive took a median 1.47 seconds across three trials. The AI-active document lifecycle run released all 256 retired blocks at the final replacement. The editor exited during an in-flight request, and the harness reaped the separate worker. [Concurrent records](../artifacts/stage7a/concurrent.jsonl)

## Thread and passage measurements

The 0.8B worker swept one, two, four and eight threads on the same sentence and prompt. Each cell contains three requests. The pass count requires a complete parsed and validated response. It measures delivery alone.

| Threads | Warm review median | Successfully delivered |
|---:|---:|---:|
| 1 | 12.28 s | 0/3 |
| 2 | 5.30 s | 3/3 |
| 4 | 6.51 s | 0/3 |
| 8 | 15.57 s | 0/3 |

Greedy generation produced different response lengths and termination behavior across thread configurations. This sweep measures request latency, which includes the amount of work the model chose to do. See the raw generation rates for decoder throughput. The raw records contain prompt and generation token rates and first-token time. The two-thread configuration is the useful reference for judging small-model cost on this host. [Thread sweep](../artifacts/stage7a/summary.json)

Granite 350M finished the 20-word and 100-word selection requests quickly (1.47 and 2.37 seconds median) while missing the seeded agreement correction. Its single 250-word attempt truncated after 21.22 seconds, and the 500-word attempt failed finding validation after 18.68 seconds. Qwen 0.8B took 21.71, 23.71 and 26.54 seconds for the 100/250/500-word requests. Those attempts truncated or failed field validation. The T5 comparator produced 20/50/100-word rewrites in 2.70/5.65/10.43 seconds median in the initial measured run. Its tokenizer limit rejected the long selections. T5's valid sentence corrections did not carry over to the longer fixture safely. It changed present-tense narration in the 20-word test while repairing the agreement error. [Raw size sweep](../artifacts/stage7a/summary.json) · [Direct editorial observations](../tools/stage7a/data/audit-v1.json)

## Dedicated grammar correction and the existing engine

The T5 adapter completed all 137 authored cases. This comparison includes objective errors, ambiguity and author preferences. Spelling findings are outside the scoring scope. The union uses the original deterministic results and adds validated T5 proposals, de-duplicating overlapping same-category findings and equivalent correction previews.

| Pipeline | TP | FP | FN | Precision | Recall | F1 | False positives per 1,000 words |
|---|---:|---:|---:|---:|---:|---:|---:|
| Deterministic engine | 17 | 20 | 35 | 45.9% | 32.7% | 0.382 | 17.3 |
| T5 INT8 rewrite | 18 | 15 | 34 | 54.5% | 34.6% | 0.424 | 13.0 |
| Deterministic + T5 | 30 | 35 | 22 | 46.2% | 57.7% | 0.513 | 30.3 |

T5 proposals overlapped 13 additional annotated objective issues and matched 16 approved rewrites. Direct inspection found 12 meaning-preserving repairs among those additions. The remaining rewrite changed the Humes’ physical relation to the alarms from “beside” to “aside from.” It correctly changed “effect the pumps” to “affect the pumps,” repaired a fused sentence with a conjunction, and supplied a missing comma in a participial opening. It also added optional commas, selected a nonrestrictive reading for “My brother who lives in Seattle is visiting” despite the two-brother context, and tried to standardize deliberately protected speech. Three authored responses attempted protected edits and were blocked. The added recall is real on this sample. The additional false positives and context-dependent rewrites keep the union below the editorial acceptance bar. [Quality records](../artifacts/stage7a/quality-t5-int8-t4.jsonl) · [Editorial inspections](../tools/stage7a/data/audit-v1.json)

Profile-conditioned labels yielded 17/11/24 TP/FP/FN in General Fiction and 1/4/10 in Custom Author Profile for T5. The model receives the same text-only task under both profiles. Those differences reflect the labels and source composition of the two subsets. [Breakdown](../artifacts/stage7a/summary.json)

The four-thread larger-model pass timed each size once. Qwen 2B Q4 took 29.64/44.71/42.19 seconds at 20/100/250 words, with rejected fields in each request. Its 13.91-second review response truncated, and the visible verdict contradicted its explanation. Granite 4.1 3B Q4 took 43.61/72.31/26.54 seconds for selection and 17.04 seconds for review. The 250-word output abstained. The 100-word output attempted to change the single north platform into multiple platforms while correcting the verb. Granite's 3.58 GiB peak exceeded the preferred 3 GiB budget and fit within the extended 5 GiB trial budget. These experiments record one observation per larger-model size.

The separately run two-thread T5 cold-cache test loaded in 2.45 seconds and peaked at 740.0 MiB. It took 1.45/3.38/4.81 seconds for 20/50/100 words. The 20-word result changed “Mara pockets” to “Mara pocketed” while repairing the seeded agreement. The 256-input-token adapter cap rejected both 250- and 500-word inputs. [Raw Qwen 2B trials](../artifacts/stage7a/performance-qwen2-q4-t4.jsonl) · [Raw Granite 3B trials](../artifacts/stage7a/performance-granite-q4-t4.jsonl) · [Raw T5 two-thread trials](../artifacts/stage7a/performance-t5-int8-t2.jsonl)


## Matched four-bit and five-bit trial

The Qwen 2B builds use the same upstream model and conversion revision. Q5_K_M adds 154.4 MB of weights. The two-thread paired run covers 12 identical authored requests in the same order. Q4_K_M delivered one fully validated response and produced one false positive. Q5_K_M delivered five fully validated responses and produced five false positives across all its accepted findings. Both missed all 12 intended findings and matched zero approved corrections. The higher quantization improved delivery on this slice. Editorial quality still missed the acceptance bar. [Paired results and intervals](../artifacts/stage7a/summary.json)

The first Qwen Q5 transfer had a valid file digest, but the experimental manifest omitted two hexadecimal digits. The failed comparison led to a redundant download. The manifest now matches the exact publisher metadata, the second transfer passed SHA-256, and the installer validates manifest syntax before a transfer and preserves a failed full-size download for inspection. The Granite 3B Q5 attempt was stopped after the Q4 trials exceeded the manual latency targets and produced meaning-changing output. The partial files remain outside Git. [Q5 retry log](../artifacts/stage7a/install-quant-retry.log) · [Manifest](../tools/stage7a/models.json)



## Contextual review and rule grounding

Each cell below shows correct verdicts over paired candidates, followed by median wall time. The rows include controlled plausible proposals alongside actual deterministic findings. The sample is too small for a reliable estimate of general accuracy.

| Model at two threads | Plain | Rule | Rule and context | Rule, context and profile |
|---|---:|---:|---:|---:|
| Granite 350M Q4 | 3/10 · 2.43 s | 1/10 · 3.86 s | 1/10 · 4.09 s | 1/10 · 4.14 s |
| Qwen 0.8B Q4 | 0/2 · 11.47 s | 0/2 · 20.74 s | 0/2 · 16.03 s | 0/2 · 21.90 s |
| Qwen 2B Q4 | 1/6 · 12.49 s | 1/6 · 19.75 s | 0/6 · 17.09 s | 0/6 · 16.56 s |

Median prompt length rose from 195 to 296 tokens for Granite 350M and from 203 to 319 for Qwen 2B between the plain and full variants. The Qwen 2B full variant truncated on four cases. On “Jeffrey sees a robot standing beside the door,” the full General Fiction result truncated and the Custom Author result dismissed the annotated filter-word preference. Neither provided a reliable paired editorial judgment.

In the full variant, Granite 350M would have rejected one of three supported deterministic candidates, and Qwen 2B would have rejected one of two. They classified actual errors as acceptable or unnecessary, which makes automatic suppression unsafe. [Paired review data and prompt costs](../artifacts/stage7a/summary.json)

## Examples, confidence and coverage

- T5 corrected the agreement in “The printers is jammed” while leaving the in-world placard instruction intact. Qwen 0.8B changed “The lamps is bright” to “The lamps are bright” and left the nearby “The map is bright” alone. Both requests used exact source spans. [T5 records](../artifacts/stage7a/quality-t5-int8-t4.jsonl) · [Qwen 0.8B records](../artifacts/stage7a/quality-qwen08-q4-t2.jsonl)
- Qwen 0.8B interpreted the author's term Crem as a crematorium and proposed changing “hot” to “cold.” Granite 3B correctly explained “affect” versus “effect” and supplied the single word “affect” as a replacement for the entire sentence. Both outputs passed basic span validation. The problem was the proposed meaning and replacement scope. [Direct inspections](../tools/stage7a/data/audit-v1.json)
- On the common 25-case authored slice, T5 had 6 TP, 3 FP and 10 FN. Qwen 0.8B had 3 TP, 2 FP and 13 FN. Qwen 2B Q4 had 0 TP and 9 FP. Granite 350M delivered no findings. The T5 recall interval is 18.5–61.4% and the Qwen 0.8B interval is 6.6–43.0%. These intervals are descriptive and broad. The larger Granite probe contains 14 targeted authored cases and should be interpreted separately. [Paired slice and uncertainty](../artifacts/stage7a/summary.json)

The deterministic engine covers all 505 holdout passages. The local providers use measured subsets. T5 covers all 137 authored cases plus 19 sampled inherited or public-domain records. The instruction models used shorter panels because hundreds of requests per configuration would require hours at the measured CPU latencies. Historical and inherited cases require separate adjudication before they can contribute trustworthy span-level error counts. Error rates from the reference laptop do not estimate performance on other Fedora machines or a private manuscript.

## Stage 7B decision

The evidence supports keeping all production findings on the deterministic path. The offscreen suite, native workload and source diff confirm the same editor and rule-engine entry points. The next architecture remains a proposal. [Integration design](stage-7a-architecture.md)

1. **Best grammatical accuracy.** The T5 rewrite comparator supplies the strongest demonstrated narrow correction accuracy. It produced 16 exact approved fixes on the authored holdout. General fiction review still needs strong contextual evidence.
2. **Best preservation of intended meaning.** The study establishes no clear winner. T5 changed relative-clause meaning and narrative tense. Granite 3B proposed a new physical fact. Low suggestion rates alone give limited evidence of preservation.
3. **Fewest false positives.** Granite 350M was the most conservative delivered detector, with low coverage and unsuccessful completion on some difficult inputs. Treat this as a low-output operating point.
4. **Fastest reference-CPU model.** Granite 350M finishes simple structured reviews quickest. T5 provides the quickest demonstrated objective correction, including the development smoke case.
5. **Best speed and accuracy balance.** T5/ONNX Runtime INT8 is the useful research comparator for narrow correction. Its license and context-free rewrite behavior limit the applicable operating mode.
6. **Effect of Blue Book metadata.** The completed small-model ablation showed no consistent gain. Granite 350M scored 3/10 plain and 1/10 in each augmented variant, with median time rising from 2.43 seconds plain to 4.14 seconds with the full variant. Cases and origin are recorded in the raw results.
7. **Improvement over the deterministic engine.** The T5 union covered 13 additional authored error locations and increased span-level recall from 32.7% to 57.7%. Twelve proposed repairs preserved meaning in direct inspection. It added 15 false positives. Independent adjudication of additional proposals is needed before author-facing adoption.
8. **Continuous contextual review.** The two-thread concurrent replay met pooled typing limits, while deterministic analysis time and scroll latency rose. The tested review models missed the combined accuracy, safety and latency requirements for live use.
9. **Manual analysis.** Two-thread T5 demonstrates that a short, narrow CPU grammar pass is computationally practical. The tested instruction models returned slow, unsafe, or empty results on the 100- and 250-word probes. Meaning preservation and validation failures block a general-purpose selection tool.
10. **Stage 7B configuration.** Approve no model for production use from this evidence. If a separately approved prototype needs an explanatory provider, use isolated llama.cpp with a 2,048-token context, two CPU threads, a low scheduling priority and exact span validation. Keep the measured response caps of 80 tokens for single-candidate review and 160 for independent sentence probes as experimental defaults. The research-only T5 comparison uses ONNX Runtime CPU with two intra-op threads and a 256-input-token cap. Keep model selection gated on independently verified results.
11. **Human editorial review.** Adjudicate ambiguous relatives, speaker attribution, purposeful changes in tense, dialect, intentional fragments, contextual filter words, qualifiers, and the difference between a probable error and a stylistic preference. Verify unsupported explanations and language-preservation risks even where a proposed span and grammar are plausible. [Review utility](../tools/review_fiction.py) · [Per-case review packages](../artifacts/stage7a/)
