"""Join reviewed notes to frozen locations, parser evidence and final dispositions."""
import json
from collections import Counter
from blue_book_engine import RULES
from blue_book_engine.parser import SpacyParser
from results import old, out, root, strict, rows_for, datasets

if (out/'confirmation-scores.json').exists():
    datasets=(*datasets,'confirmation')
parser=SpacyParser()
rules={r.identifier:r for r in RULES}
notes={}
for line in (root/'misses.psv').read_text().splitlines():
    i,group,why,action,risk=line.split('|')
    notes[int(i)]=dict(group=group,reason=why,risk=risk,recommendation=action)
scores=json.loads((out/'independent-scores.json').read_text())
counts=Counter()
with (root/'misses.jsonl').open('w') as file:
    for i,row in enumerate(rows_for('independent')):
        t=row['text']
        for a,b,fix,rid in row['labels']:
            if [i,rid,a] in scores['before'][strict]['hits']:continue
            hit=[i,rid,a] in scores['after'][strict]['hits']
            disposition='recovered' if hit else 'deferred'
            if i==413:disposition='conditional explanation only'
            if i==227:disposition='raw hit, scorer assigns spelling first'
            if notes[i]['group']=='G':disposition='profile retained'
            counts[hit,notes[i]['group']]+=1
            parsed=parser.parse(t)
            tokens=[[x.text,x.tag,x.dep,x.head] for x in parsed.tokens]
            record=dict(index=i,original=t,start=a,end=b,expected=rules[rid].name,
                        rule=rid,principle=rules[rid].description,repair=fix,
                        corrected=t[:a]+fix+t[b:],tokens=tokens,sentences=parsed.sentences,
                        **notes[i],hit=hit,disposition=disposition)
            print(json.dumps(record,ensure_ascii=False),file=file)
assert sum(counts.values())==len(notes)==91
print(counts)

with (root/'misses.md').open('w') as file:
    cases=list(map(json.loads,(root/'misses.jsonl').read_text().splitlines()))
    groups=dict(A='Existing rule defect',D='Incorrect parse',E='Narrow detection conditions',
                G='Profile gate',H='Competing ownership',I='Ambiguity',J='Context needed')
    print('# Review of the 91 missed locations in D\n',file=file)
    print('Zero-based indices refer to the [unchanged D inputs](../stage8a/independent.jsonl). '
          'The reference shows the single edit in the annotation. Other errors may remain. '
          'It is a proposed reading even where the engine intentionally offers no edit. '
          'The [structured ledger](misses.jsonl) adds offsets, principle, sentence ranges and dependency tokens. '
          'See the [editorial audit](editorial-audit.md) for possible disagreements.\n',file=file)
    print('|Cause|Before|Recovered|Remaining|\n|---|---:|---:|---:|',file=file)
    for code,title in groups.items():
        yes,no=counts[True,code],counts[False,code]
        print(f'|{code} · {title}|{yes+no}|{yes}|{no}|',file=file)
    for hit,heading in [(False,'22 locations still unmatched'),(True,'69 locations recovered')]:
        print(f'\n## {heading}\n',file=file)
        for row in cases:
            if row['hit']!=hit:continue
            print(f"### D{row['index']} · {row['rule']} · {row['disposition']}\n",file=file)
            print(f"> {row['original']}\n>\n> Reference → {row['corrected']}\n",file=file)
            print(f"- **{row['group']} · {groups[row['group']]}** — {row['reason']}",file=file)
            print(f"- **Approach** — {row['recommendation']}",file=file)
            print(f"- **Risk** — {row['risk']}\n",file=file)

def load(name):
    return json.loads((out/('accuracy.json' if name=='holdout' else name+'-scores.json')).read_text())

british=set("""traveller agonising arbour ardour colour coloured colours defence discoloured endeavour endeavoured endeavouring favourite favour favoured fervour grey greyish labour labours marvellous mould neighbouring behaviour humour candour travelling dining-parlour realisation realising recognised revellers saltpetre shrivelled sombre sympathise sympathised tranquillity travelled traveller’s vapour centre cudgelled familiarised honour moulded ploughed realise saviour sceptic spectre unravelling vigour catalogue enquiring neighbourhood parlour recognise smouldering whisky""".split())
dialect=set("""warn’t tha th us’ll afore cap’n parlyment tha’s missis mysel fou graidely further’n predicked you’s cur’osity jine un""".split())
def adjudicate(name,i,rid,word):
    if rid=='spelling.dictionary':
        if name=='unseen' and i==112:
            return 'detection defect','A temporal noun permits a possessive ending.'
        if name=='independent' and i==227:
            return 'annotation disagreement','Duplicated spelling and possession. Desktop keeps the possessive correction.'
        if word.lower() in british:
            return 'configuration mismatch','American lexicon and British or historical form'
        if word.lower() in dialect or word.endswith('in') or '’ll' in word:
            return 'legitimate alternative','Dialect, elision or nonstandard contraction. Preserve voice.'
        if word[:1].isupper() or word in ('von','ulla'):
            return 'configuration mismatch','Likely name, invented form or title absent from active vocabulary'
        return 'detection limitation','Historical, technical or compound form missing from dictionary. Check edition.'
    if name=='unseen' and i in (14,230,244,368,376,415,418,427,431,475):
        return 'detection defect','Review quote, particle, clause or supplement attachment in editorial audit'
    if (name,i) in [('holdout',308),('reserve',95),('reserve',244),('reserve',101),('final',337),('final',78)]:
        return 'detection defect','Review dependency attachment, parenthetical boundary or reporting clause'
    if rid in ('commas.splice','commas.predicate'):
        return 'legitimate alternative','Rhythmic punctuation or shared predicate with a pause'
    if rid in ('commas.compound','commas.intro_clause'):
        return 'editorial convention','Modern boundary guidance can differ from source punctuation'
    return 'unsupported assumption','Review in surrounding context'

with (root/'false-positives.jsonl').open('w') as file:
    for name in datasets:
        data=load(name)
        rows=rows_for(name)
        if name=='unseen':
            data['first']=load('first-unseen')['after']
        for version in data:
            for i,rid,a,b,reason,choice,gold in data[version][strict]['review']:
                if reason!='unmatched':continue
                t=rows[i]['text']
                group,why=adjudicate(name,i,rid,t[a:b])
                rec=dict(set=name,index=i,build=version,rule=rid,original=t,span=[a,b],first=choice,
                         provisional_class=group,reason=why,human_review='pending')
                print(json.dumps(rec,ensure_ascii=False),file=file)

changed=set("""spelling.dictionary grammar.agreement grammar.object_case grammar.fused grammar.then_than grammar.to_too grammar.article grammar.participle grammar.passed grammar.affect grammar.modal_base grammar.do_base grammar.should_have grammar.would_have grammar.could_have commas.tag_before commas.tag_after commas.intro_clause commas.splice commas.compound commas.modifier commas.subject commas.verb_object commas.appositive punctuation.its_possessive""".split())
controls=json.loads((out/'controls.json').read_text())
assert set(controls)==set(rules)
allsets=[load(name)['after'][strict]['scores'] for name in datasets]
with (root/'rules.md').open('w') as file:
    print('# Stage 8A.1 executable rules\n', file=file)
    print('All 120 existing controls retain their IDs. A star indicates a changed detection, ranking or shared helper path. Each rule passed its [paired control](replay/controls.json). See [coverage](coverage.md) for scope and [prior inventory](../stage8a/rules.md) for source and exception details. Counts show TP/FP/FN under Strict. Zeros can reflect an inactive profile preference or absent labels.\n',file=file)
    print('|ID|Default|Name|A|B|C|D|E|'+('F|' if len(datasets)==6 else '')+'\n|'+'---|'*(3+len(datasets)),file=file)
    for rid,r in rules.items():
        cells=['/'.join(str(s[rid][k]) for k in ('tp','fp','fn')) for s in allsets]
        print('|'+ '|'.join([rid+(' ★' if rid in changed else ''),'on' if r.enabled else 'off',r.name,*cells])+'|',file=file)
