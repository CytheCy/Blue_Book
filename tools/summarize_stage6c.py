"""Summarize saved GUI events and report per-configuration acceptance on this host."""
import argparse
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

from benchmark_stage6c import CORPORA, MODES, SIZES


def aggregates(values):
    return dict(count=len(values),minimum=min(values),median=median(values),maximum=max(values))


def scalar_metrics(row):
    for name,value in row.items():
        if name in ('edit_event_ms','config','enabled_rules','repetition','words'):
            continue
        if type(value) in (int,float):
            yield name,value
        elif isinstance(value,dict):
            for key,item in value.items():
                if type(item) in (int,float):
                    yield f'{name}.{key}',item
        elif name=='statistics_computation_ms' and value:
            yield 'statistics_snapshot_median_ms',median(value)
        elif name=='spelling_and_objective_blocks_checked':
            yield 'spelling_blocks_checked',value[0]
            yield 'objective_blocks_checked',value[1]


def main(directory):
    complete=0
    runs=0
    records=[]
    missing=[]
    rows=[]
    for corpus in CORPORA:
        for size in SIZES:
            for mode in MODES:
                raw=[]
                for rep in range(3):
                    path=directory/f'{corpus}-{size}-{mode}-{rep}.json'
                    if path.is_file():
                        row=json.loads(path.read_text())
                        assert (row['corpus'],row['words'],row['mode'],row['repetition'])==(corpus,size,mode,rep)
                        assert len(row['edit_event_ms'])==100
                        raw.append(row)
                    else:
                        missing.append((corpus,size,mode,rep))
                if not raw:continue
                complete+=len(raw)==3
                runs+=len(raw)
                values=defaultdict(list)
                for row in raw:
                    for key,value in scalar_metrics(row):
                        values[key].append(value)
                samples=sorted(t for row in raw for t in row['edit_event_ms'])
                p95,p99=(samples[math.ceil(len(samples)*p)-1] for p in (.95,.99))
                peak=max(values['peak_sampled_tree_mib'])
                idle=max(values['idle_rss_mib'])
                misses=[name for name,value,limit in [('p95',p95,10),('p99',p99,20),('idle',idle,100)] if value>=limit]
                if peak > 512:
                    misses.append('peak')
                status = ', '.join(misses) or ('within targets' if peak < 450 else 'accepted, above preferred peak')
                records.append(dict(corpus=corpus,words=size,mode=mode,runs=len(raw),edit_events=len(samples),
                                    p95=p95,p99=p99,metrics={k:aggregates(v) for k,v in values.items()}))
                if size==100000:
                    rows.append(f'| {corpus} | {mode} | {len(raw)} | {len(samples)} | {p95:.2f} | {p99:.2f} | {idle:.1f} | {peak:.1f} | {status} |')
    (directory/'metric-ranges.json').write_text(json.dumps(records,indent=2)+'\n')
    body=['# Stage 6C benchmark acceptance','',f'{complete}/96 cells have all three repetitions. {runs}/288 fresh processes contributed {runs*100:,} edit events.','',
          '## 100K engineering targets','',
          'Typing uses nearest rank over pooled edit events. Idle and peak use the largest sampled process-tree RSS across runs. Typing requires p95 below 10 ms and p99 below 20 ms. Pre-parser idle RSS must stay below 100 MiB. For ordinary 100,000-word deterministic analysis the preferred peak is below 450 MiB and the acceptance ceiling is 512 MiB inclusive. Future optional AI inference has a separate budget. Rows with fewer than three runs are provisional.','',
          '| Corpus | Mode | Runs | Events | p95 ms | p99 ms | Idle MiB | Peak MiB | Threshold misses |',
          '|---|---|---:|---:|---:|---:|---:|---:|---|',*rows,'','## Missing repetitions','']
    if missing:
        for corpus in CORPORA:
            for size in SIZES:
                by_mode=defaultdict(list)
                for c,s,m,r in missing:
                    if (c,s)==(corpus,size):by_mode[m].append(str(r+1))
                if by_mode:
                    items=', '.join(f'{m} ({"/".join(reps)})' for m,reps in by_mode.items())
                    body.append(f'- {corpus}, {size:,} words — {items}')
    else:body.append('All 96 cells completed three fresh-process repetitions.')
    body.extend(['','The accompanying metric-ranges.json records minimum, median, maximum and available sample count for each numeric measure, including parser initialization, popup, scrolling and category delivery. Missing keys mean unavailable.',''])
    (directory/'acceptance.md').write_text('\n'.join(body))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    main(parser.parse_args().directory)
