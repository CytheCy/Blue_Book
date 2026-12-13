"""Serial resumable GUI matrix, one atomic file per fresh process."""
import argparse
import hashlib
import json
import math
import os
import platform
import socket
import statistics
import subprocess
import sys
import time
from importlib.metadata import version
from itertools import product
from pathlib import Path

import psutil
import PySide6

ROOT = Path(__file__).resolve().parents[1]
MODES = 'off spelling commas punctuation grammar dialogue style objective all general strict author'.split()
SIZES = (1000,10000,50000,100000)
CORPORA = ('repeated','unique')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summary(directory):
    lines=['# Stage 6C GUI measurements','',
           'Three fresh processes per complete cell. Durations are milliseconds. Load columns show medians. Typing percentiles use nearest rank over individual event durations. Peak is the maximum sampled tree RSS in MiB. The varied corpus cycles four 25-word passages with unique station, pier, marker and arch numbers.','',
           '| Corpus | Words | Mode | Runs | Paragraph | End to end | Events | p95 | p99 | Peak |',
           '|---|---:|---|---:|---:|---:|---:|---:|---:|---:|']
    data=[]
    for corpus,size,mode in product(CORPORA,SIZES,MODES):
        rows=[json.loads(path.read_text()) for path in sorted(directory.glob(f'{corpus}-{size}-{mode}-*.json'))]
        if not rows:
            lines.append(f'| {corpus} | {size} | {mode} | 0 | — | — | — | — | — | — |')
            continue
        samples=sorted(t for row in rows for t in row['edit_event_ms'])
        p95,p99=[samples[math.ceil(p*len(samples))-1] for p in (.95,.99)]
        metrics={}
        for key in rows[0]:
            values=[row[key] for row in rows if type(row.get(key)) in (int,float)]
            if values:metrics[key]=dict(min=min(values),median=statistics.median(values),max=max(values))
        peak=metrics['peak_sampled_tree_mib']['max']
        local=metrics['initial_analysis_including_load_ms']['median']
        e2e=metrics['end_to_end_load_ms']['median']
        data.append(dict(corpus=corpus,words=size,mode=mode,runs=len(rows),metrics=metrics,typing=dict(events=len(samples),p95=p95,p99=p99)))
        lines.append(f'| {corpus} | {size} | {mode} | {len(rows)} | {local:.1f} | {e2e:.1f} | {len(samples)} | {p95:.2f} | {p99:.2f} | {peak:.1f} |')
    (directory/'summary.md').write_text('\n'.join(lines)+'\n')
    (directory/'summary.json').write_text(json.dumps(data,indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'artifacts'/'stage6c'/'matrix'/socket.gethostname())
    parser.add_argument('--summary-only',action='store_true')
    args=parser.parse_args()
    directory=args.output
    directory.mkdir(parents=True,exist_ok=True)
    if args.summary_only:
        summary(directory)
        return
    files=[p for d in ('blue_book','blue_book_engine') for p in (ROOT/d).rglob('*') if p.suffix in ('.json','.py')]
    files.extend([Path(__file__).resolve(),ROOT/'tools'/'benchmark_stage6b_gui.py',ROOT/'tools'/'probe_stage6c.py'])
    identity=dict(host=socket.gethostname(),model=Path('/sys/class/dmi/id/product_name').read_text().strip(),os=platform.freedesktop_os_release()['PRETTY_NAME'],platform=platform.platform(),cpu=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
                  ram_bytes=psutil.virtual_memory().total,python=sys.version,qt_platform=os.getenv('QT_QPA_PLATFORM','auto'),
                  versions={'PySide6':PySide6.__version__,**{k:version(k) for k in ('spacy','en-core-web-sm','psutil')}},
                  files={str(p.relative_to(ROOT)):digest(p) for p in sorted(files)})
    provenance=directory/'identity.json'
    if provenance.exists() and json.loads(provenance.read_text())!=identity:
        raise SystemExit('Build or host changed. Choose a fresh output directory.')
    provenance.write_text(json.dumps(identity,indent=2)+'\n')
    for probe,n in [('engine',1),('busy',3),('paste',1)]:
        for rep in range(n):
            path=directory/f'probe-{probe}-{rep}.json'
            if path.exists():continue
            run=subprocess.run([sys.executable,str(ROOT/'tools'/'probe_stage6c.py'),probe],cwd=ROOT,capture_output=True,text=True,timeout=300)
            if run.returncode:
                path.with_suffix('.error').write_text(run.stderr)
                continue
            tmp=path.with_suffix('.tmp')
            tmp.write_text(json.dumps(json.loads(run.stdout),indent=2)+'\n')
            tmp.replace(path)
    for repetition,corpus,size,mode in product(range(3),CORPORA,SIZES,MODES):
        path=directory/f'{corpus}-{size}-{mode}-{repetition}.json'
        if path.exists():continue
        start=time.perf_counter()
        command=[sys.executable,str(ROOT/'tools'/'benchmark_stage6b_gui.py'),'--child',str(size),mode,'--extended']
        proc=subprocess.run(command,cwd=ROOT,text=True,capture_output=True,env=dict(os.environ,BLUE_BOOK_CORPUS=corpus),timeout=1800)
        if proc.returncode:
            path.with_suffix('.error').write_text(proc.stderr)
            print('Failed',path.name,flush=True)
            continue
        row=json.loads(proc.stdout)
        row.update(repetition=repetition,process_wall_ms=(time.perf_counter()-start)*1000)
        tmp=path.with_suffix('.tmp')
        tmp.write_text(json.dumps(row,indent=2)+'\n')
        tmp.replace(path)
        print(path.name,flush=True)
        summary(directory)


if __name__=='__main__':
    main()
