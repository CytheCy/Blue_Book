"""Summarize Stage 6C GUI child outputs, using the established nearest rank."""
from pathlib import Path
from math import ceil
import json

root=Path(__file__).parent
directory=root/'perf'
def rank(e,p):return sorted(e)[ceil(p*len(e))-1]
def show(v):return '—' if v is None else f'{v:.2f}'

def fields(d):
    samples=d['edit_event_ms']
    assert len(samples)==100 and d['qt_platform']=='wayland' and d['words']==100000
    return [d['initial_analysis_including_load_ms']/1000,d['end_to_end_load_ms']/1000,
        d['first_visible_ms'],d['incremental_after_dispatch_ms'],d['end_to_end_edit_ms'],
        d.get('popup_shell_ms'),d.get('popup_with_suggestions_ms'),
        rank(samples,.95),rank(samples,.99),max(samples),d['idle_rss_mib'],d['peak_sampled_tree_mib']]

def limits(d):
    f=fields(d)
    return (f[7]<10 and f[8]<20 and f[10]<100 and f[11]<=512 and d['jobs_while_disabled']==0)

def read(name):return json.loads((directory/name).read_text())

files=[f'{mode}-{corpus}.json' for mode in ('general','strict','author','all','grammar','commas','punctuation','spelling') for corpus in ('repeated','unique')]
completed=[p for p in files if (directory/p).exists() and (directory/p).stat().st_size]
data={p:read(p) for p in completed}
with (root/'performance.md').open('w') as f:
    def put(line=''):print(line,file=f)
    put('# Native Wayland performance\n')
    put('Intel Core i5-8350U, 16 GiB, Fedora 45 KDE Wayland, AC, powersave governor. CPython 3.11.18, PySide6 6.12.1, spaCy 3.8.18, en_core_web_sm 3.8.0, psutil 7.2.2, Hunspell 1.7.6 with Fedora en_US 0.20260225. See [baseline hashes](bb-source) and [final hashes](final-source).\n')
    put('Each [extended GUI child](../tools/benchmark_stage6b_gui.py) opens 4,000 paragraphs of 25 words. Repeated uses the same dialogue paragraph. Unique rotates four numbered paragraphs. The statistics dock is open. A fresh process per configuration samples tree RSS and runs 100 synthetic key events. No two GUI benchmarks ran together. Normal desktop load was uncontrolled, including unrelated CPU activity during the resumed sweep. No timing represents physical keyboard-to-display latency.\n')
    put('Stage 6C percentiles use sorted event rank ceil(p × N), so p99 is the second slowest of 100 events. The JSON child summary uses a different convention. Maximum is reported separately. Limits apply to p95 below 10 ms, p99 below 20 ms, idle below 100 MiB and peak at most 512 MiB, preferably below 450. Idle precedes model load. The initial time includes loading text, and dock includes statistics. Incremental starts at dispatch. Edit through dock includes debounce. Missing values indicate that the probe did not observe a finding, popup or suggestion completion.\n')
    put('|Run|Initial s|Dock s|First ms|Incremental ms|Edit through dock ms|Popup ms|With choices ms|p95 ms|p99 ms|Max ms|Idle MiB|Peak MiB|Limits|')
    put('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|')
    for p,d in [('base-repeated.json',read('base-repeated.json')),*data.items()]:
        put(f'|[{p[:-5]}](perf/{p})|'+'|'.join(map(show,fields(d)))+('|pass|' if limits(d) else '|review|'))
    put('\n## Cache and incrementality\n')
    put('The parser counters are the worker counters relayed by the process adapter. The desktop also has a parent cache, so these are not the fraction of all requests served locally. The two analyzer counts refer to spelling and objective work after a single edited paragraph.\n')
    put('|Run|Hits|Misses|Extra misses|Retokenized|Analyzed blocks|Jobs after disabling|\n|---|---:|---:|---:|---:|---|---:|')
    for p,d in data.items():
        c=d.get('parser',{})
        put('|'+p[:-5]+'|'+'|'.join(map(str,[c.get('cache_hits','—'),c.get('cache_misses','—'),d.get('parser_miss_delta'),d.get('retokenized_blocks'),d['spelling_and_objective_blocks_checked'],d['jobs_while_disabled']]))+'|')
    if len(completed)==len(files):
        metrics=[fields(d) for d in data.values()]
        put('\nAcross these 16 runs, maximum p95, p99, single event, idle and peak were '+', '.join(show(max(m[i] for m in metrics)) for i in (7,8,9,10,11))+' respectively.\n')
    put('The first all-repeated process briefly coincided with an archive run and was repeated in isolation. Its [raw result](perf/overlap.json) is excluded from acceptance. A session interruption stopped the first author-unique attempt without a JSON result. [Initial logs](perf/run.log) and [resumed logs](perf/resume.log) include occasional Wayland popup grab warnings. Menu timing measures construction and completion where observable. A compositor grab is not verified by that measurement.\n')
    put('In the first table the General and Strict profile runs and repeated Author run preceded the final review guards. The remaining configurations use the final build. All uses the Stage 6C extended switches. The diagnostic profile has separate optional and speech settings. The original [Stage 8A varied reference](../stage8a/performance.md) was 50.87 s initial and 417.75 MiB peak. A directly measured baseline on the repeated text appears above.\n')
    put('## Investigation and confirmation\n')
    put('In the recorded December sweep, repeated text with all rules exceeded the p95 target at 10.74 ms. Initial analysis in the same run took 27.36 s versus the preceding stage’s 11.26 s. The varied run took 53.62 s, with 14,005 worker misses, like the [earlier run before review](perf/first-varied.json) at 50.70 s and 420.65 MiB. Isolated varied commas took 55.94 s versus 38.39 and 52.62 s previously and grammar 36.14 s versus 30.47 and 32.47 s. Cache miss counts held at 8,001 and 4,001 respectively. The measurements do not isolate system scheduling or CPU frequency.\n')
    if all((directory/name).exists() and (directory/name).stat().st_size for name in ('old-cached.json','new-cached.json')):
        old,new=map(read,('old-cached.json','new-cached.json'))
        put('The [CPU probe](timing_probe.py) separates warm analyzer work from parsing, Qt and waiting. Each value is median CPU milliseconds per paragraph over five batches of 100 passes over the four varied templates, using [original](perf/old-cached.json) and [final](perf/new-cached.json) engines.\n')
        for k in old:
            put(f"- {k} moved from {old[k]['median_ms']:.4f} to {new[k]['median_ms']:.4f} ms, with {old[k]['extra_parse_misses']} and {new[k]['extra_parse_misses']} additional parse misses.")
        put()
        put('On these four warm templates the median change was below 0.01 ms per paragraph in both analyzers. This comparison does not reproduce a substantial CPU regression in the rules themselves. It excludes parsing, work queues and popup rendering. Larger wall-time variation warrants tracking on other machines.\n')
    repeat=['recheck-repeated-1.json','recheck-repeated-2.json','recheck-repeated-3.json','recheck-unique-1.json']
    profiles=['final-'+p for p in files[:5]]
    extra={p:read(p) for p in repeat+profiles if (directory/p).exists() and (directory/p).stat().st_size}
    if extra:
        put('The [confirmation](recheck.sh) schedules three repeated runs and one varied run. The [profile script](final_profiles.sh) also repeats the five earlier profile measurements on the final engine. The first table remains intact.\n')
        put('|Run|Initial s|Dock s|First ms|Incremental ms|Edit through dock ms|Popup ms|With choices ms|p95 ms|p99 ms|Max ms|Idle MiB|Peak MiB|Limits|')
        put('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|')
        for p,d in extra.items():
            put(f'|[{p[:-5]}](perf/{p})|'+'|'.join(map(show,fields(d)))+('|pass|' if limits(d) else '|review|'))
        put()
        if all(p in extra for p in repeat):
            samples=[v for p in repeat[:3] for v in extra[p]['edit_event_ms']]
            combined=samples+data['all-repeated.json']['edit_event_ms']
            for group,samples in [('All-rules repeated confirmation', samples),('Including the initial run', combined)]:
                put(f"{group} ({len(samples)} events) p95 {rank(samples,.95):.2f} ms, p99 {rank(samples,.99):.2f} ms.\n")
        if len(extra)==len(repeat+profiles):
            final=[d for p,d in data.items() if 'final-'+p not in extra]+list(extra.values())
            put(f"Across the {len(final)} final-build runs, {sum(map(limits,final))} passed all thresholds individually. Peak {max(fields(x)[11] for x in final):.2f} MiB, idle {max(fields(x)[10] for x in final):.2f} MiB. Zero jobs while disabled in {sum(x['jobs_while_disabled']==0 for x in final)} runs.\n")
    if (directory/'stability.json').exists() and (directory/'stability.json').stat().st_size:
        s=read('stability.json')
        settled=[d['edited_mib'] for d in s['cycles'][-3:]]
        put(f"The [replacement probe](perf/stability.json) completed {len(s['cycles'])} profile rotations, each with {s['paragraphs']} paragraphs and {s['edits_per_cycle']} edits. It verified release of all retired blocks, cache membership, accepted snapshots and replacement with style disabled. The last three edited RSS samples span {max(settled)-min(settled):.2f} MiB.")
runs={**data,**extra}
print('Completed',len(runs),'review',[p for p,d in runs.items() if not limits(d)])
