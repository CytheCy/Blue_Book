# Native Wayland performance

Intel Core i5-8350U, 16 GiB, Fedora 45 KDE Wayland, AC, powersave governor. CPython 3.11.18, PySide6 6.12.1, spaCy 3.8.18, en_core_web_sm 3.8.0, psutil 7.2.2, Hunspell 1.7.6 with Fedora en_US 0.20260225. See [baseline hashes](bb-source) and [final hashes](final-source).

Each [extended GUI child](../tools/benchmark_stage6b_gui.py) opens 4,000 paragraphs of 25 words. Repeated uses the same dialogue paragraph. Unique rotates four numbered paragraphs. The statistics dock is open. A fresh process per configuration samples tree RSS and runs 100 synthetic key events. No two GUI benchmarks ran together. Normal desktop load was uncontrolled, including unrelated CPU activity during the resumed sweep. No timing represents physical keyboard-to-display latency.

Stage 6C percentiles use sorted event rank ceil(p × N), so p99 is the second slowest of 100 events. The JSON child summary uses a different convention. Maximum is reported separately. Limits apply to p95 below 10 ms, p99 below 20 ms, idle below 100 MiB and peak at most 512 MiB, preferably below 450. Idle precedes model load. The initial time includes loading text, and dock includes statistics. Incremental starts at dispatch. Edit through dock includes debounce. Missing values indicate that the probe did not observe a finding, popup or suggestion completion.

|Run|Initial s|Dock s|First ms|Incremental ms|Edit through dock ms|Popup ms|With choices ms|p95 ms|p99 ms|Max ms|Idle MiB|Peak MiB|Limits|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
|[base-repeated](perf/base-repeated.json)|11.45|12.28|184.50|3.63|1114.67|5.51|37.21|3.62|5.69|54.21|90.82|294.89|pass|
|[general-repeated](perf/general-repeated.json)|7.89|8.58|155.67|20.30|996.72|3.35|41.37|6.46|7.31|29.73|90.80|289.22|pass|
|[general-unique](perf/general-unique.json)|32.72|34.99|—|30.72|1028.82|4.90|—|5.71|7.00|7.45|90.84|347.04|pass|
|[strict-repeated](perf/strict-repeated.json)|8.50|9.24|153.28|33.19|959.91|5.01|—|5.59|9.89|40.25|90.54|287.77|pass|
|[strict-unique](perf/strict-unique.json)|33.95|36.19|—|18.83|934.69|4.74|—|5.42|6.16|6.86|91.00|347.04|pass|
|[author-repeated](perf/author-repeated.json)|10.76|11.52|174.95|31.50|1026.29|4.56|—|3.77|5.01|50.59|90.80|288.84|pass|
|[author-unique](perf/author-unique.json)|36.86|39.15|1439.69|10.81|957.20|4.49|53.64|2.99|3.85|8.63|90.88|348.32|pass|
|[all-repeated](perf/all-repeated.json)|27.36|28.26|392.21|30.76|1408.84|9.74|—|10.74|17.37|42.85|90.93|294.12|review|
|[all-unique](perf/all-unique.json)|53.62|56.72|2710.69|39.52|1081.77|7.22|—|6.06|6.51|7.17|90.82|418.17|pass|
|[grammar-repeated](perf/grammar-repeated.json)|10.62|11.39|—|23.62|1052.08|—|—|5.86|9.16|12.69|90.82|273.70|pass|
|[grammar-unique](perf/grammar-unique.json)|36.14|40.25|—|20.01|968.81|—|—|4.55|7.09|9.00|90.78|340.82|pass|
|[commas-repeated](perf/commas-repeated.json)|9.68|10.58|2200.16|17.78|1085.95|23.62|—|6.72|9.86|11.66|90.66|281.15|pass|
|[commas-unique](perf/commas-unique.json)|55.94|59.78|—|14.26|1026.01|—|—|5.10|6.72|6.79|90.89|340.55|pass|
|[punctuation-repeated](perf/punctuation-repeated.json)|3.96|4.80|—|5.22|1071.31|—|—|7.45|17.56|21.34|90.62|118.32|pass|
|[punctuation-unique](perf/punctuation-unique.json)|4.28|7.24|—|3.27|1025.06|—|—|5.90|8.08|8.82|90.78|180.43|pass|
|[spelling-repeated](perf/spelling-repeated.json)|4.15|4.96|334.30|2.28|1006.48|6.25|—|5.69|8.68|9.97|90.59|123.01|pass|
|[spelling-unique](perf/spelling-unique.json)|2.44|5.63|—|2.56|1047.42|5.50|49.40|7.54|11.73|14.08|90.86|181.85|pass|

## Cache and incrementality

The parser counters are the worker counters relayed by the process adapter. The desktop also has a parent cache, so these are not the fraction of all requests served locally. The two analyzer counts refer to spelling and objective work after a single edited paragraph.

|Run|Hits|Misses|Extra misses|Retokenized|Analyzed blocks|Jobs after disabling|
|---|---:|---:|---:|---:|---|---:|
|general-repeated|7999|3|1|1|[1, 1]|0|
|general-unique|0|8001|1|1|[1, 1]|0|
|strict-repeated|7999|3|1|1|[1, 1]|0|
|strict-unique|0|8001|1|1|[1, 1]|0|
|author-repeated|11999|3|1|1|[1, 1]|0|
|author-unique|1|8001|1|1|[1, 1]|0|
|all-repeated|11999|3|1|1|[1, 1]|0|
|all-unique|2|14005|2|1|[1, 1]|0|
|grammar-repeated|3999|3|1|1|[0, 1]|0|
|grammar-unique|0|4001|1|1|[0, 1]|0|
|commas-repeated|3999|3|1|1|[0, 1]|0|
|commas-unique|0|8001|1|1|[0, 1]|0|
|punctuation-repeated|0|0|0|1|[0, 1]|0|
|punctuation-unique|0|0|0|1|[0, 1]|0|
|spelling-repeated|—|—|0|1|[1, 0]|0|
|spelling-unique|—|—|0|1|[1, 0]|0|

Across these 16 runs, maximum p95, p99, single event, idle and peak were 10.74, 17.56, 50.59, 91.00, 418.17 respectively.

The first all-repeated process briefly coincided with an archive run and was repeated in isolation. Its [raw result](perf/overlap.json) is excluded from acceptance. A session interruption stopped the first author-unique attempt without a JSON result. [Initial logs](perf/run.log) and [resumed logs](perf/resume.log) include occasional Wayland popup grab warnings. Menu timing measures construction and completion where observable. A compositor grab is not verified by that measurement.

In the first table the General and Strict profile runs and repeated Author run preceded the final review guards. The remaining configurations use the final build. All uses the Stage 6C extended switches. The diagnostic profile has separate optional and speech settings. The original [Stage 8A varied reference](../stage8a/performance.md) was 50.87 s initial and 417.75 MiB peak. A directly measured baseline on the repeated text appears above.

## Investigation and confirmation

In the recorded December sweep, repeated text with all rules exceeded the p95 target at 10.74 ms. Initial analysis in the same run took 27.36 s versus the preceding stage’s 11.26 s. The varied run took 53.62 s, with 14,005 worker misses, like the [earlier run before review](perf/first-varied.json) at 50.70 s and 420.65 MiB. Isolated varied commas took 55.94 s versus 38.39 and 52.62 s previously and grammar 36.14 s versus 30.47 and 32.47 s. Cache miss counts held at 8,001 and 4,001 respectively. The measurements do not isolate system scheduling or CPU frequency.

The [CPU probe](timing_probe.py) separates warm analyzer work from parsing, Qt and waiting. Each value is median CPU milliseconds per paragraph over five batches of 100 passes over the four varied templates, using [original](perf/old-cached.json) and [final](perf/new-cached.json) engines.

- CommaAnalyzer moved from 0.2511 to 0.2523 ms, with 0 and 0 additional parse misses.
- GrammarAnalyzer moved from 0.4553 to 0.4513 ms, with 0 and 0 additional parse misses.

On these four warm templates the median change was below 0.01 ms per paragraph in both analyzers. This comparison does not reproduce a substantial CPU regression in the rules themselves. It excludes parsing, work queues and popup rendering. Larger wall-time variation warrants tracking on other machines.

The [confirmation](recheck.sh) schedules three repeated runs and one varied run. The [profile script](final_profiles.sh) also repeats the five earlier profile measurements on the final engine. The first table remains intact.

|Run|Initial s|Dock s|First ms|Incremental ms|Edit through dock ms|Popup ms|With choices ms|p95 ms|p99 ms|Max ms|Idle MiB|Peak MiB|Limits|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
|[recheck-repeated-1](perf/recheck-repeated-1.json)|11.38|12.22|163.40|3.75|1121.33|6.96|—|4.38|5.65|54.31|90.96|295.24|pass|
|[recheck-repeated-2](perf/recheck-repeated-2.json)|13.49|14.29|203.52|15.64|1118.01|7.15|—|3.65|5.40|53.35|90.63|293.91|pass|
|[recheck-repeated-3](perf/recheck-repeated-3.json)|11.83|12.66|165.55|51.79|1146.79|5.96|46.57|6.20|11.29|52.58|91.15|295.60|pass|
|[recheck-unique-1](perf/recheck-unique-1.json)|50.25|53.31|1316.43|32.95|1084.75|6.30|47.34|6.36|6.85|7.07|91.02|418.08|pass|
|[final-general-repeated](perf/final-general-repeated.json)|7.73|8.48|171.75|30.58|983.44|3.68|41.81|5.10|7.32|28.39|90.86|287.96|pass|
|[final-general-unique](perf/final-general-unique.json)|33.25|35.49|—|18.57|980.89|4.69|—|5.83|7.28|8.10|91.07|347.02|pass|
|[final-strict-repeated](perf/final-strict-repeated.json)|8.74|9.45|157.62|51.32|974.89|4.41|—|5.98|9.97|35.39|90.77|289.14|pass|
|[final-strict-unique](perf/final-strict-unique.json)|33.92|36.23|—|19.57|1044.36|4.23|—|5.85|7.12|10.73|90.83|347.32|pass|
|[final-author-repeated](perf/final-author-repeated.json)|10.33|11.01|178.10|14.66|984.70|5.31|—|6.71|9.38|49.17|90.69|288.53|pass|

All-rules repeated confirmation (300 events) p95 5.90 ms, p99 11.29 ms.

Including the initial run (400 events) p95 6.66 ms, p99 17.37 ms.

Across the 20 final-build runs, 19 passed all thresholds individually. Peak 418.17 MiB, idle 91.15 MiB. Zero jobs while disabled in 20 runs.

The [replacement probe](perf/stability.json) completed 12 profile rotations, each with 256 paragraphs and 8 edits. It verified release of all retired blocks, cache membership, accepted snapshots and replacement with style disabled. The last three edited RSS samples span 0.13 MiB.
