"""Single frozen evaluation; reports misses and correlation limitations honestly."""
import hashlib,json,math,sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blue_book_engine import CheckConfig,Category
from blue_book_engine.grammar import GrammarAnalyzer
from blue_book_engine.catalog import GRAMMAR_RULES,GRAMMAR_METADATA
p=Path('tests/corpus/grammar-holdout-v1.json')
assert hashlib.sha256(p.read_bytes()).hexdigest()==Path(str(p)+'.sha256').read_text().strip()
corpus=json.loads(p.read_text());a=GrammarAnalyzer()
cfg=CheckConfig(frozenset({Category.GRAMMAR}),{r.identifier:True for r in GRAMMAR_RULES},grammar_optional=True,grammar_dialogue=True,grammar_probable=True,grammar_suppress_uncertain=False,grammar_dialogue_reviews=True)
records=[]
for row in corpus['cases']:
 fs=a.check(row['text'],cfg,completed=True)
 records.append(dict(**row,predicted=[dict(rule=f.rule_id,classification=f.classification) for f in fs]))
def metrics(rows,classification=None,allowed=None):
 tp=fp=fn=words=correct_fp=0
 for row in rows:
  expected=Counter(x for x in row['expected'] if (allowed is None or x in allowed) and (classification is None or ('probable' if row['mode']=='dialogue' and row['classification']=='definite' else row['classification'])==classification))
  predicted=Counter(x['rule'] for x in row['predicted'] if (allowed is None or x['rule'] in allowed) and (classification is None or x['classification']==classification))
  tp+=sum((expected&predicted).values());fp+=sum((predicted-expected).values());fn+=sum((expected-predicted).values())
  if not row['expected']: words+=len(row['text'].split());correct_fp+=sum(predicted.values())
 n=tp+fp;precision=tp/n if n else None
 if n:
  z=1.96;d=1+z*z/n;center=(precision+z*z/(2*n))/d;half=z*math.sqrt(precision*(1-precision)/n+z*z/(4*n*n))/d
  interval=[center-half,center+half]
 else: interval=None
 return dict(tp=tp,fp=fp,fn=fn,precision=precision,recall=tp/(tp+fn) if tp+fn else None,precision_wilson_95=interval,correct_words=words,false_positives_per_1000_correct_words=correct_fp*1000/words if words else None,samples=len(rows))
result=dict(version=1,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),methodology=corpus['methodology'],uncertainty='Wilson intervals assume independent observations, which these correlated templates do not satisfy; intervals are descriptive only and too optimistic for natural prose.',all=metrics(records),by_classification={c:metrics(records,c) for c in ('definite','probable','optional')},by_mode={m:metrics([r for r in records if r['mode']==m]) for m in ('narration','dialogue')},by_tense={t:metrics([r for r in records if r['tense']==t]) for t in ('present','past')},by_rule={rid:metrics(records,allowed={rid}) for rid in GRAMMAR_METADATA},by_group={g:metrics(records,allowed={rid for rid,m in GRAMMAR_METADATA.items() if m['group']==g}) for g in {m['group'] for m in GRAMMAR_METADATA.values()}},records=records)
Path('artifacts/grammar-evaluation-v1.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('records','by_rule','by_group')},indent=2))
