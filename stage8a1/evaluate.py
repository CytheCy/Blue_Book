"""Run the unmodified Stage 8A provider harness with either engine on PYTHONPATH."""
from dataclasses import asdict
import json
from pathlib import Path
import sys

from stage8a.run import analyze, dictionary, parser, profiles, providers
from blue_book_engine.tokenization import key

root = Path(__file__).parent
out = root/'replay'
out.mkdir(exist_ok=True)
(out/'frozen').mkdir(exist_ok=True)
version = sys.argv[1]
for name in sys.argv[2:]:
    if name=='archive':
        from tools.stage7a.dataset import load
        from tools.stage7a.score import metrics
        groups=[]
        with (out/'frozen/baseline.jsonl').open('w') as f:
            for case in load('holdout-v1.jsonl'):
                row=dict(id=case['id'],findings=[asdict(x) for x in analyze(case['text'],profiles[case['profile']])])
                print(json.dumps(row,ensure_ascii=False),file=f)
                if case['id'].startswith('original-'):
                    groups.append((case,row,True))
        (out/'archive.json').write_text(json.dumps(metrics(groups),indent=2))
        continue
    fixture=name.startswith('fixture')
    if fixture:
        rows=[{'text':(root.parent/'stage8a/original.txt').read_text()}]
    else:
        source=root if name in ('unseen','confirmation') else root.parent/'stage8a'
        rows=list(map(json.loads,(source/f'{name}.jsonl').open()))
    dest=out/f'{version}-{name}.jsonl'
    with dest.open('x' if name in ('unseen','confirmation') and version!='replay' else 'w') as f:
        for i,row in enumerate(rows):
            text=row['text']
            for profile,cfg in profiles.items():
                if not fixture and profile=='All':continue
                findings=analyze(text,cfg)
                if name=='fixture-configured':
                    entries=frozenset(map(key,'Crem Fem Fems Tray RB Fab-all Humes Fertal Nursery Colony'.split()))
                    findings=providers[0].check(text,cfg,personal=entries)+[x for x in findings if x.rule_id!='spelling.dictionary']
                print(json.dumps([i,profile,[asdict(x) for x in findings]],ensure_ascii=False),file=f)
    print(dest,flush=True)
dictionary.close()
