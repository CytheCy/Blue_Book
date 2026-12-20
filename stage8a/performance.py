"""Summarize fresh Qt processes using the Stage 6C nearest-rank convention."""
from math import ceil
from pathlib import Path
import json

root=Path(__file__).parent
def read(path):return json.loads((root/path).read_text())
def rank(values,p):return sorted(values)[ceil(p*len(values))-1]
def fmt(value):
    if value is None:return '—'
    return f'{value:.2f}'
out=[]
def put(row):out.append(row+'\n')
put('# 100,000-word native editing measurements\n')
put('Fedora KDE Wayland, HP EliteBook 830 G5, Core i5-8350U, 16 GB. Each sample is a fresh process with the statistics dock visible, 4,000 paragraphs, and 100 Qt key events. The varied workload uses four numbered templates. This is automated dispatch and event processing, without a physical input latency measurement.\n')
put('The first sweep ran during refinement. A replay covered the full-rules workload, profiles and commas, and the last acceptance run targeted full rules and grammar after the safety changes. Some processes overlapped test and evaluation work. Host load was uncontrolled. Some cells have fewer than three repetitions. Raw logs include each configuration snapshot. The full-rules benchmark uses the historical Stage 6C switches, which differ from the diagnostic All configuration.\n')
put('## Per-process results\n')
put('Times in ms except full analysis and end-to-end load in seconds. Incremental measures time after dispatch. The first visible finding and popup are absent when no eligible finding is available. Idle and peak use sampled process-tree RSS in MiB. A shell timing cannot establish that the compositor granted a popup grab.\n')
put('|Run|Worker s|End s|First|Incremental|Edit with dock|Popup|p95|p99|Max|Idle|Peak|Jobs disabled|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
def process_line(key,r):
    samples=r['edit_event_ms']
    fields=[r['initial_analysis_including_load_ms']/1000,r['end_to_end_load_ms']/1000,
            r['first_visible_ms'],r['incremental_after_dispatch_ms'],r['end_to_end_edit_ms'],
            r.get('popup_shell_ms'),rank(samples,.95),rank(samples,.99),max(samples),r['idle_rss_mib'],r['peak_sampled_tree_mib']]
    return f'|[{key}]({key})|'+'|'.join(map(fmt,fields))+f"|{r['jobs_while_disabled']}|"

allrows={}
for folder in ('perf','replay','acceptance'):
    for path in sorted((root/folder).glob('*-*.json')):
        if not path.stat().st_size:continue
        r=read(path)
        assert r['words']==100000 and r['qt_platform']=='wayland'
        key=path.relative_to(root)
        allrows.setdefault(path.stem,[]).append(r)
        put(process_line(key,r))
put('\n## Pooled results\n')
put('Stage 6C uses rank ceil(p × N). The child tool also reports a zero-based index floor(p × N), which selects the maximum at p99 with 100 events. The table retains the maximum separately. Individual outliers above 20 ms are possible. Pooling includes earlier Stage 8A samples and is descriptive.\n')
put('|Configuration|Events|p95|p99|Max|Peak|Idle|Limits|\n|---|---:|---:|---:|---:|---:|---:|---|')
values=[]
for name,rows in sorted(allrows.items()):
    samples=[v for r in rows for v in r['edit_event_ms']]
    a,b=rank(samples,.95),rank(samples,.99)
    peak=max(r['peak_sampled_tree_mib'] for r in rows)
    idle=max(r['idle_rss_mib'] for r in rows)
    values.append((a,b,max(samples),peak,idle))
    verdict='pass' if a<10 and b<20 and peak<=512 and idle<100 else 'review'
    put(f'|{name}|{len(samples)}|'+'|'.join(map(fmt,values[-1]))+f'|{verdict}|')
put('\nHighest column values (p95, p99, maximum, peak, idle) are '+', '.join(fmt(max(col)) for col in zip(*values))+'.\n')
put('## Serial verification\n')
put('The all-repeated result above exceeded the p95 budget while other suites and benchmarks were running. The following batches are separate, retaining that result. The first batch ran after those jobs ended. The second batch checks dialogue and live style changes. The third follows the last clause and morphology repairs. Each run dispatches 100 edits. The pooled row combines only repetitions of the same configuration within that batch. A maximum is a single event, including any stalls.\n')
for folder,heading in [('serial','December 13 retest'),('confirm','December 18 dialogue and style verification'),('postfix','December 18 after regression repairs')]:
    put(f'### {heading}\n')
    put('|Run|Worker s|End s|First|Incremental|Edit with dock|Popup|p95|p99|Max|Idle|Peak|Jobs disabled|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    batches={}
    for path in sorted((root/folder).glob('*.json')):
        if not path.stat().st_size:continue
        row=read(path)
        assert row['words']==100000 and row['qt_platform']=='wayland'
        key=path.relative_to(root)
        batches.setdefault(path.stem.rsplit('-',1)[0],[]).append(row)
        put(process_line(key,row))
    for name,rows in batches.items():
        samples=[s for r in rows for s in r['edit_event_ms']]
        peak=max(r['peak_sampled_tree_mib'] for r in rows)
        idle=max(r['idle_rss_mib'] for r in rows)
        a,b=rank(samples,.95),rank(samples,.99)
        status='pass' if a<10 and b<20 and peak<=512 and idle<100 else 'review'
        put(f'\n**{name}** ({len(samples)} edits) {status}. Typing p95 {a:.2f} ms, p99 {b:.2f} ms. Peak {peak:.2f} MiB, idle {idle:.2f} MiB.\n')
put('## Worker and lifecycle checks\n')
stability=read('stability.json')
busy=read('perf/busy.json')
paste=read('perf/paste.json')
cycles=[c['edited_mib'] for c in stability['cycles']]
put(f'The [stability test](stability.json) replaced 256 paragraphs and made eight edits in each of {len(cycles)} cycles across all three profiles. Settled post-edit RSS moved from {cycles[0]} to {cycles[-1]} MiB. The last three readings were {cycles[-3:]}. Retired block weak references cleared. This bounds the observation to those cycles.\n')
put(f'The [busy worker test](perf/busy.json) reported edit-to-visible times of '+', '.join(f'{k} {v:.1f} ms' for k,v in busy['edit_to_visible_ms'].items())+f". Obsolete style work yielded ({busy['obsolete_style_yielded']}). Close while busy took {busy['close_ms']:.1f} ms.\n")
put(f"The [large paste](perf/paste.json) with {paste['custom_rules']} custom rules took {paste['paste_ms']:.1f} ms to paste and {paste['settled_ms']:.1f} ms to settle. [Engine probes](perf/engine.json) record incremental retokenization and regrouping for repeated and varied workloads.\n")
(root/'performance.md').write_text(''.join(out))
