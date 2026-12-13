"""Versioned, separate punctuation evaluation. No corpus filtering or fixture imports."""
import json
import sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blue_book_engine import CheckConfig,Category
from blue_book_engine.punctuation import PunctuationAnalyzer
from blue_book_engine.catalog import PUNCTUATION_RULES,PUNCTUATION_METADATA

def evaluate(output='artifacts/punctuation-evaluation-v1.json'):
 corpus=json.loads(Path('tests/corpus/punctuation-holdout-v1.json').read_text())
 cfg=CheckConfig(frozenset({Category.PUNCTUATION}),{r.identifier:True for r in PUNCTUATION_RULES},punctuation_optional=True,em_dash_spacing='closed',ellipsis_representation='unicode')
 a=PunctuationAnalyzer();records=[]
 for row in corpus['cases']:
  fs=a.check(row['text'],cfg,completed=True)
  records.append(dict(**row,predicted=[dict(rule=f.rule_id,classification=f.classification) for f in fs]))
 def metrics(rows,classification=None,allowed=None):
  tp=fp=fn=words=correct_fp=0
  for r in rows:
   expected=Counter(x for x in r['expected'] if (classification is None or r['classification']==classification) and (allowed is None or x in allowed))
   pred=Counter(x['rule'] for x in r['predicted'] if (classification is None or x['classification']==classification) and (allowed is None or x['rule'] in allowed))
   tp+=sum((expected&pred).values());fp+=sum((pred-expected).values());fn+=sum((expected-pred).values())
   if not r['expected']: words+=len(r['text'].split());correct_fp+=sum(pred.values())
  return dict(tp=tp,fp=fp,fn=fn,precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None,correct_words=words,false_positives_per_1000_correct_words=correct_fp*1000/words if words else None)
 result=dict(version=1,samples=len(records),words=sum(len(r['text'].split()) for r in records),methodology=corpus['methodology'],all=metrics(records),by_classification={c:metrics(records,c) for c in ('definite','optional')},by_mode={m:metrics([r for r in records if r['mode']==m]) for m in ('narration','dialogue')},by_rule={rid:metrics(records,allowed={rid}) for rid in PUNCTUATION_METADATA},by_group={g:metrics(records,allowed={rid for rid,m in PUNCTUATION_METADATA.items() if m['group']==g}) for g in {m['group'] for m in PUNCTUATION_METADATA.values()}},records=records)
 Path(output).write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k not in ('records','by_rule','by_group')},indent=2))
if __name__=='__main__': evaluate(sys.argv[1] if len(sys.argv)>1 else 'artifacts/punctuation-evaluation-v1.json')
