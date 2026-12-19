"""Cross-check all Stage 7A findings with a single caller-owned parser."""
from dataclasses import asdict
from pathlib import Path
import json
from run import profiles,parser,providers,root,analyze
from tools.stage7a.dataset import load
from blue_book_engine.editorial import vocabulary
from blue_book_engine.fiction_document import FictionDocument

with (root/'archived-replay.jsonl').open('w') as file:
    for row in load('holdout-v1.jsonl'):
        c=profiles[row['profile']]
        t=row['text']
        fs=providers[0].check(t,c,personal=vocabulary(c.custom_rules))
        for p in providers[1:]:
            fs.extend(p.check(t,c))
        fs.extend(FictionDocument(c,parser).update(t))
        print(json.dumps({'id':row['id'],'findings':[asdict(f) for f in fs]},ensure_ascii=False),file=file)
