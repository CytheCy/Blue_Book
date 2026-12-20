"""Pair-level audit. Exact text is a proxy for the annotated reading only."""
from collections import Counter
from dataclasses import asdict
import json
from results import root,out,strict,records,rows_for,unique
from stage8a.run import analyze,profiles,dictionary
from test_stage8a1 import PAIRS

cfg=profiles[strict]

def current(text):
    return list(unique(text,[asdict(x) for x in analyze(text,cfg)]))

def signature(items):
    return Counter((f['rule_id'],f['original_text']) for f,_ in items)

def evaluate(text,rid,target,case,baseline=None):
    findings=current(text)
    matches=[(f,edits) for f,edits in findings if rid==f['rule_id'] and edits and edits[0]==target]
    assert len(matches)==1,(case,rid,text,target,findings)
    rescanned=current(target)
    introduced=list((signature(rescanned)-signature(findings)).elements())
    return dict(case=case,rule=rid,original=text,expected=target,first=matches[0][1][0],
                new_diagnostics=introduced,remaining=[x[0] for x in signature(rescanned)],
                changed_detection=baseline)

checks=[]
for i,(rid,t,bad,good) in enumerate(PAIRS):
    checks.append(evaluate(t,rid,t.replace(bad,good,1),f'development-{i}'))
for case,rid,t,target in (
    ('speaker','dialogue.tag_punctuation','“We may need seven more,” she said. “I will not go.” he said.',
     '“We may need seven more,” she said. “I will not go,” he said.'),
    ('certainty','grammar.modal_base','The pilot might makes only two stops.',
     'The pilot might make only two stops.'),
    ('negation','grammar.agreement','The machine with two motors do not work.',
     'The machine with two motors does not work.'),
    ('unicode','punctuation.its_possessive','😀 It lowers it’s head.',
     '😀 It lowers its head.')):
    checks.append(evaluate(t,rid,target,case))
for name in ('holdout','reserve','final','independent','unseen','confirmation'):
    data=json.loads((out/('accuracy.json' if name=='holdout' else name+'-scores.json')).read_text())
    delta=data['after'][strict]['added_hits']
    rows=rows_for(name)
    for i,rid,left in delta:
        if rid=='grammar.affect':continue
        row=rows[i]
        a,b,fix,_=next(l for l in row['labels'] if l[0]==left and l[3]==rid)
        text=row['text']
        target=text[:a]+fix+text[b:]
        checks.append(evaluate(text,rid,target,f'{name}-{i}-{a}',True))
with (root/'pairs.jsonl').open('w') as f:
    for check in checks:print(json.dumps(check,ensure_ascii=False),file=f)
print(len(checks),'exact first',sum(bool(c['new_diagnostics']) for c in checks),'with new diagnostics')
for c in checks:
    if c['new_diagnostics']:print(c['case'],c['new_diagnostics'],c['expected'])
dictionary.close()
