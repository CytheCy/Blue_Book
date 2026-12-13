"""Regenerate the measured report sections from completed serial run artifacts."""
import json,re,statistics,platform,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
art=root/'artifacts';report=root/'docs/stage-6b-report.md'
def load(name):return json.loads((art/name).read_text())
def median(rows,field):return statistics.median(r[field] for r in rows)
def stat(values):
    v=sorted(values);return dict(min=v[0],median=statistics.median(v),max=v[-1],p95=v[-1],samples=len(v))
tests={}
for backend in ('offscreen','wayland'):
    text=(art/f'stage6b-tests-{backend}.txt').read_text();m=re.search(r'(\d+) passed(?:, (\d+) skipped)? in ([\d.]+)s',text)
    if not m:raise ValueError('Missing completed test log '+backend)
    tests[backend]=dict(passed=int(m[1]),skipped=int(m[2] or 0),seconds=float(m[3]))
engine=load('performance-stage6b-engine.json');gui=load('performance-stage6b-gui.json');first=load('performance-stage6b-first.json');native=load('performance-stage6b-native.json')
assert len(gui['records'])==36 and len(native['records'])==3 and len(first['records'])==5
summaries=[]
for size in (1000,10000,50000,100000):
    for mode in ('off','grammar','all'):
        rows=[r for r in gui['records'] if r['words']==size and r['mode']==mode]
        metrics={}
        for k in rows[0]:
            values=[r[k] for r in rows if isinstance(r.get(k),(int,float)) and not isinstance(r.get(k),bool)]
            if len(values)==len(rows):metrics[k]=stat(values)
        summaries.append(dict(words=size,mode=mode,metrics=metrics))
(art/'performance-stage6b-gui-summary.json').write_text(json.dumps(dict(methodology='Three-run p95 is the maximum, not a stable tail estimate; per-process typing and scrolling samples are in raw records. Completion settles paragraph workers, not the separate document service.',groups=summaries),indent=2)+'\n')
lines=['## Final serial verification and measurements','',f"Final offscreen: **{tests['offscreen']['passed']} passed in {tests['offscreen']['seconds']:.2f} s**. Native Wayland: **{tests['wayland']['passed']} passed, {tests['wayland']['skipped']} skipped in {tests['wayland']['seconds']:.2f} s**. Logs: `stage6b-tests-offscreen.txt` and `stage6b-tests-wayland.txt` in artifacts. Historical popup skips guard compositor input-serial rejection; no compositor restrictions were bypassed. Programmatic success is not physical-input or accessibility verification.",'','Legacy reruns remain unchanged: Commas TP26/FP1/FN2 (96.30% precision, 92.86% recall); definite Punctuation TP18/FP0/FN2 (100%, 90%); definite Grammar TP398/FP0/FN31 (100%, 92.77%). Broader optional/probable metrics are retained in `*-evaluation-stage6b.json`. Spelling regression tests pass; no independent spelling holdout was added.','','Engine probes ran serially after tests/evaluations with five repetitions per cell. Minimum, median, maximum and p95 are in `performance-stage6b-engine.json`. These are engine calls, not physical latency. Generated unique paragraphs vary station numbers and wording; they are not natural-fiction accuracy evidence.','','| Words | Unique | Cold document median ms | Edit median ms | Statistics median ms |','|---:|:---:|---:|---:|---:|']
for r in engine['document']:lines.append(f"|{r['target_words']}|{r['diverse']}|{r['cold']['median_ms']:.2f}|{r['edit_near_start']['median_ms']:.2f}|{r['statistics']['median_ms']:.2f}|")
lines+=['','Five alternating edits inserted a paragraph three times and removed it twice: exactly three block tokenizations. Unchanged tokens/candidates were retained; offset/group assembly remains linear.','','| 10K entries | Matching | Cold median ms | Warm median ms |','|---|:---:|---:|---:|']
for r in engine['custom']:
    if r['entries']==10000:lines.append(f"|{r['kind']}|{r['matching']}|{r['cold']['median_ms']:.2f}|{r['warm']['median_ms']:.2f}|")
lines+=['','100/1K/5K records, phrases and adversarial substring workloads are in the same artifact. Cold includes constructing the literal index; warm reuses it. Old Stage 6 stress used a much shorter string and an analyzer cache, so it is not an equivalent cold/warm workload.','','## Final GUI benchmark subset','','36 offscreen fresh-process probes ran serially: three repetitions at four sizes for disabled, Grammar-only and all categories. The paragraph fixture matches the original Stage 6 repeated text. Completion settles paragraph workers; the separate document service has engine probes above. This is not the complete requested matrix. Raw data includes startup, parser initialization, idle CPU/RSS, peak process-tree RSS, first findings, incremental checking, automated typing p95/p99, scrolling and popup timings where a finding exists. Missing first findings/popups are absent, never zero. Three-run aggregate p95 is just the maximum, not a reliable tail estimate.','','| Words | Mode | Median local analysis incl. load ms | Median typing p95 ms | Median peak MiB |','|---:|---|---:|---:|---:|']
for size in (1000,10000,50000,100000):
    for mode in ('off','grammar','all'):
        rows=[r for r in gui['records'] if r['words']==size and r['mode']==mode]
        lines.append(f"|{size}|{mode}|{median(rows,'initial_analysis_including_load_ms'):.2f}|{statistics.median(r['typing_during_analysis_ms']['p95'] for r in rows):.2f}|{median(rows,'analysis_peak_rss_mib'):.2f}|")
all100=[r for r in gui['records'] if r['words']==100000 and r['mode']=='all']
lines+=['',f"100K all-enabled median: {median(all100,'initial_analysis_including_load_ms'):.2f} ms, versus historical Stage 6 single-run 11,290.30 ms. Both use the same repeated passage, but the detector/delivery changed and the historical measurement was uncontrolled and overlapped other work. This difference does not isolate a causal regression or establish a speedup. Stage 5 all-default 8,576.53 ms performed fewer checks and is not an equivalent all-Style comparison.",'',f"Five fresh-process short-positive probes measured median first Spelling {statistics.median(r['spelling'] for r in first['records']):.2f} ms, first definite Grammar {statistics.median(r['grammar'] for r in first['records']):.2f} ms and first Style {statistics.median(r['style'] for r in first['records']):.2f} ms from load. Grammar preceded Style in all five runs. The short fixture does not stress expensive optional analysis.",'',f"Three native Wayland processes, checking disabled: internal QApplication/window startup min {min(r['inside_startup_ms'] for r in native['records']):.2f} / median {median(native['records'],'inside_startup_ms'):.2f} / max {max(r['inside_startup_ms'] for r in native['records']):.2f} ms. This is construction time, not compositor presentation or physical response.",'','Reference CPU: Intel Core i5-8350U.','','Reproduce suites/evaluators/engine probes serially: `.venv/bin/python tools/validate_stage6b.py`. GUI subset: `QT_QPA_PLATFORM=offscreen .venv/bin/python tools/benchmark_stage6b_gui.py --modes off grammar all --corpora repeated --repeats 3`. Omit subset arguments for the complete proposed matrix; it has not been fully executed. First-positive probe: `QT_QPA_PLATFORM=offscreen .venv/bin/python tools/benchmark_stage6b_first.py`. Native startup: `QT_QPA_PLATFORM=wayland .venv/bin/python tools/benchmark_stage6b_gui.py --sizes 1000 --modes off --corpora repeated --repeats 3 --output artifacts/performance-stage6b-native.json`. Do not run unrelated tests concurrently with measurements. Regenerate this report with `.venv/bin/python tools/summarize_stage6b.py`.','']
text=report.read_text();text=text.split('## Final serial verification and measured engine performance')[0].split('## Final serial verification and measurements')[0].rstrip()+'\n\n'+'\n'.join(lines)
report.write_text(text)
(art/'stage6b-validation.json').write_text(json.dumps(dict(version=1,complete=False,stage7_started=False,tests=tests,platform=platform.platform(),benchmark_scope='Engine matrix and GUI subset; complete acceptance matrix outstanding',remaining_implementation=['Bounded whole-update occurrence assembly','Comprehensive settings/profile recovery cases','Continuation and fragment coverage','Broader cross-category coordination','Repetition exception preview details'],external_verification=['Independent human annotation','Physical KDE themes/input/accessibility']),indent=2)+'\n')
print(json.dumps(tests,indent=2))
