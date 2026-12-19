# 100,000-word native editing measurements

Fedora KDE Wayland, HP EliteBook 830 G5, Core i5-8350U, 16 GB. Each sample is a fresh process with the statistics dock visible, 4,000 paragraphs, and 100 Qt key events. The varied workload uses four numbered templates. This is automated dispatch and event processing, without a physical input latency measurement.

The first sweep ran during refinement. A replay covered the full-rules workload, profiles and commas, and the last acceptance run targeted full rules and grammar after the safety changes. Some processes overlapped test and evaluation work. Host load was uncontrolled. Treat these as engineering checks rather than a serial three-repetition certification. Raw logs include each configuration snapshot. The full-rules benchmark uses the historical Stage 6C switches, which differ from the diagnostic All configuration.

## Per-process results

Times in ms except full analysis and end-to-end load in seconds. Incremental measures time after dispatch. The first visible finding and popup are absent when no eligible finding is available. Idle and peak use sampled process-tree RSS in MiB. A shell timing cannot establish that the compositor granted a popup grab.

|Run|Worker s|End s|First|Incremental|Edit with dock|Popup|p95|p99|Max|Idle|Peak|Jobs disabled|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|[perf/all-repeated.json](perf/all-repeated.json)|14.72|15.58|210.43|3.98|1109.04|4.71|1.35|2.22|53.60|89.74|282.59|0|
|[perf/all-unique.json](perf/all-unique.json)|56.95|60.79|1495.74|15.53|1114.35|4.56|1.65|2.26|4.28|89.84|418.80|0|
|[perf/author-repeated.json](perf/author-repeated.json)|17.03|17.74|193.61|22.05|1008.98|4.05|4.52|13.26|21.19|89.81|286.31|0|
|[perf/author-unique.json](perf/author-unique.json)|56.74|59.64|1955.56|8.60|987.83|4.69|6.43|6.80|14.41|89.87|347.24|0|
|[perf/commas-repeated.json](perf/commas-repeated.json)|5.25|5.98|1264.40|21.83|1000.08|12.60|4.55|5.98|9.28|89.69|280.12|0|
|[perf/commas-unique.json](perf/commas-unique.json)|38.39|40.78|—|6.20|976.83|—|2.84|3.84|4.91|89.69|338.06|0|
|[perf/dialogue-repeated.json](perf/dialogue-repeated.json)|4.86|5.59|—|2.63|1032.95|—|5.71|6.72|6.90|89.60|112.48|0|
|[perf/dialogue-unique.json](perf/dialogue-unique.json)|4.01|7.05|—|1.86|932.46|—|1.84|2.29|2.83|89.63|170.64|0|
|[perf/general-repeated.json](perf/general-repeated.json)|8.53|9.26|162.31|13.38|998.52|3.18|2.88|4.43|15.01|89.76|287.54|0|
|[perf/general-unique.json](perf/general-unique.json)|39.56|42.67|—|14.80|960.59|3.91|6.29|7.98|8.63|89.66|346.14|0|
|[perf/grammar-repeated.json](perf/grammar-repeated.json)|9.66|10.46|—|10.68|975.26|—|5.44|7.52|27.48|89.61|271.34|0|
|[perf/grammar-unique.json](perf/grammar-unique.json)|30.47|34.09|—|20.92|1035.53|—|5.06|8.04|11.46|89.68|338.64|0|
|[perf/punctuation-repeated.json](perf/punctuation-repeated.json)|3.37|4.10|—|1.56|999.46|—|3.64|4.83|5.22|89.49|116.87|0|
|[perf/punctuation-unique.json](perf/punctuation-unique.json)|4.88|8.43|—|2.03|977.99|—|5.45|9.55|15.51|89.65|179.18|0|
|[perf/spelling-repeated.json](perf/spelling-repeated.json)|4.82|5.57|387.09|2.08|982.87|6.85|4.57|7.85|12.97|89.66|122.11|0|
|[perf/spelling-unique.json](perf/spelling-unique.json)|1.84|4.97|—|2.54|944.19|5.05|3.67|5.56|6.93|89.76|181.58|0|
|[perf/strict-repeated.json](perf/strict-repeated.json)|11.59|12.35|218.21|12.80|974.48|7.80|3.59|4.74|32.79|89.76|287.59|0|
|[perf/strict-unique.json](perf/strict-unique.json)|53.69|57.03|—|26.13|975.37|3.54|4.59|7.24|7.63|89.68|346.07|0|
|[perf/style-repeated.json](perf/style-repeated.json)|11.95|12.90|1918.26|13.58|1102.20|11.88|1.72|2.19|2.31|89.62|271.63|0|
|[perf/style-unique.json](perf/style-unique.json)|48.26|53.37|2345.17|10.01|1069.78|21.04|2.78|4.00|4.79|89.48|413.77|0|
|[replay/all-repeated.json](replay/all-repeated.json)|21.61|22.56|355.97|17.34|1111.78|12.36|4.53|6.07|47.74|89.82|293.12|0|
|[replay/all-unique.json](replay/all-unique.json)|81.13|84.99|2565.15|25.85|1180.63|6.72|6.41|7.08|7.55|89.83|414.05|0|
|[replay/author-repeated.json](replay/author-repeated.json)|32.20|33.18|409.33|50.87|1195.30|8.06|10.00|13.85|15.94|89.64|286.72|0|
|[replay/general-repeated.json](replay/general-repeated.json)|15.34|16.16|346.47|19.02|1052.98|12.29|2.88|5.71|10.95|89.62|277.83|0|
|[replay/general-unique.json](replay/general-unique.json)|48.54|51.28|—|10.29|1039.48|7.66|5.00|7.12|11.53|89.76|346.22|0|
|[replay/strict-repeated.json](replay/strict-repeated.json)|14.96|15.68|192.03|24.14|1083.04|7.41|7.35|16.34|61.39|89.75|286.55|0|
|[replay/strict-unique.json](replay/strict-unique.json)|47.86|50.72|—|44.42|1034.87|7.07|3.63|5.88|8.04|89.60|345.30|0|
|[acceptance/all-repeated.json](acceptance/all-repeated.json)|37.73|38.96|596.69|66.94|1592.51|9.84|13.23|17.15|17.26|89.66|293.41|0|

## Pooled results

Stage 6C uses rank ceil(p × N). The child tool also reports a zero-based index floor(p × N), which selects the maximum at p99 with 100 events. The table retains the maximum separately. Individual outliers above 20 ms are possible. Pooling includes earlier Stage 8A samples and is descriptive.

|Configuration|Events|p95|p99|Max|Peak|Idle|Limits|
|---|---:|---:|---:|---:|---:|---:|---|
|all-repeated|300|10.48|17.15|53.60|293.41|89.82|review|
|all-unique|200|4.54|6.61|7.55|418.80|89.84|pass|
|author-repeated|200|8.97|13.85|21.19|286.72|89.81|pass|
|author-unique|100|6.43|6.80|14.41|347.24|89.87|pass|
|commas-repeated|100|4.55|5.98|9.28|280.12|89.69|pass|
|commas-unique|100|2.84|3.84|4.91|338.06|89.69|pass|
|dialogue-repeated|100|5.71|6.72|6.90|112.48|89.60|pass|
|dialogue-unique|100|1.84|2.29|2.83|170.64|89.63|pass|
|general-repeated|200|2.88|5.71|15.01|287.54|89.76|pass|
|general-unique|200|5.70|7.98|11.53|346.22|89.76|pass|
|grammar-repeated|100|5.44|7.52|27.48|271.34|89.61|pass|
|grammar-unique|100|5.06|8.04|11.46|338.64|89.68|pass|
|punctuation-repeated|100|3.64|4.83|5.22|116.87|89.49|pass|
|punctuation-unique|100|5.45|9.55|15.51|179.18|89.65|pass|
|spelling-repeated|100|4.57|7.85|12.97|122.11|89.66|pass|
|spelling-unique|100|3.67|5.56|6.93|181.58|89.76|pass|
|strict-repeated|200|6.00|16.34|61.39|287.59|89.76|pass|
|strict-unique|200|3.68|7.24|8.04|346.07|89.68|pass|
|style-repeated|100|1.72|2.19|2.31|271.63|89.62|pass|
|style-unique|100|2.78|4.00|4.79|413.77|89.48|pass|

Highest column values (p95, p99, maximum, peak, idle) are 10.48, 17.15, 61.39, 418.80, 89.87.

## Worker and lifecycle checks

The [stability test](stability.json) replaced 256 paragraphs and made eight edits in each of 12 cycles across all three profiles. Settled post-edit RSS moved from 314.55 to 320.92 MiB. The last three readings were [320.79, 320.83, 320.92]. Retired block weak references cleared. This bounds the observation to those cycles.

The [busy worker test](perf/busy.json) reported edit-to-visible times of spelling 290.7 ms, grammar 400.4 ms, style 415.4 ms. Obsolete style work yielded (True). Close while busy took 341.4 ms.

The [large paste](perf/paste.json) with 5000 custom rules took 32.3 ms to paste and 1875.6 ms to settle. [Engine probes](perf/engine.json) record incremental retokenization and regrouping for repeated and varied workloads.

