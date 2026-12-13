"""Evaluate a separately versioned review package; never modifies frozen inputs."""
import json,sys,hashlib
from dataclasses import asdict
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blue_book_engine import CheckConfig,Category,check
p=Path('tests/corpus/fiction-review-v2.json')
assert hashlib.sha256(p.read_bytes()).hexdigest()==Path(str(p)+'.sha256').read_text().strip()
package=json.loads(p.read_text());records=[]
for row in package['cases']:
    cfg=CheckConfig(frozenset(Category(x) for x in row['categories']),rule_overrides=row.get('overrides',{}),style_observations=True)
    findings=check(row['text'],cfg)
    records.append(dict(row,findings=[asdict(f) for f in findings]))
metrics={}
for group in sorted({r['evaluation_group'] for r in records}):
    rows=[r for r in records if r['evaluation_group']==group];tp=fp=fn=0;words=0
    for r in rows:
        expected=Counter(r['expected']);actual=Counter(f['rule_id'] for f in r['findings'])
        tp+=sum((expected&actual).values());fp+=sum((actual-expected).values());fn+=sum((expected-actual).values());words+=len(r['text'].split())
    metrics[group]=dict(samples=len(rows),words=words,tp=tp,fp=fp,fn=fn,precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None,fp_per_1000_words=fp*1000/words if words else None)
result=dict(version=2,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),methodology=package['methodology'],metrics=metrics,cases=records,contextual_style_appropriateness='Awaiting independent review',meaning_preservation='Awaiting independent review')
Path('artifacts/stage6b-review-package.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(metrics,indent=2))
