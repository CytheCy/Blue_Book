"""Evaluate frozen holdout; reports missed labels and false alarms without deleting cases."""
import sys,json
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blue_book_engine.commas import CommaAnalyzer
from blue_book_engine.catalog import COMMA_RULES
from blue_book_engine import CheckConfig,Category

def evaluate(output="artifacts/comma-evaluation-v1-latest.json"):
 corpus=json.loads(Path("tests/corpus/comma-holdout-v1.json").read_text())
 a=CommaAnalyzer()
 cfg=CheckConfig(frozenset({Category.COMMAS}),{r.identifier:True for r in COMMA_RULES},
   show_optional=True,serial_comma="require")
 records=[]
 for row in corpus["cases"]:
  fs=a.check(row["text"],cfg)
  records.append(dict(**row,predicted=[dict(rule=f.rule_id,classification=f.classification) for f in fs]))
 def metrics(rows,classification=None,rule=None):
  tp=fp=fn=words=0
  for row in rows:
   expected=Counter(x for x in row["expected"] if rule is None or x==rule)
   # Classification-specific recall denominator includes all annotated errors for transparency.
   predicted=Counter(x["rule"] for x in row["predicted"] if
       (classification is None or x["classification"]==classification) and (rule is None or x["rule"]==rule))
   tp+=sum((expected&predicted).values())
   fp+=sum((predicted-expected).values())
   fn+=sum((expected-predicted).values())
   if not row["expected"]: words+=len(row["text"].split())
  correct_fp=sum(1 for row in rows if not row["expected"] for x in row["predicted"] if
       (classification is None or x["classification"]==classification) and (rule is None or x["rule"]==rule))
  return dict(tp=tp,fp=fp,fn=fn,precision=tp/(tp+fp) if tp+fp else None,
    recall=tp/(tp+fn) if tp+fn else None,correct_words=words,
    false_positives_per_1000_correct_words=1000*correct_fp/words if words else None)
 result=dict(corpus_version=corpus["version"],sentences=len(records),words=sum(len(r["text"].split()) for r in records),
   all=metrics(records),by_classification={c:metrics(records,c) for c in ("definite","probable","optional")},
   by_rule={r.identifier:metrics(records,rule=r.identifier) for r in COMMA_RULES},
   by_mode={m:metrics([r for r in records if r["mode"]==m]) for m in ("narration","dialogue")},records=records)
 Path(output).write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({k:v for k,v in result.items() if k!="records"},indent=2))
if __name__=="__main__": evaluate()
