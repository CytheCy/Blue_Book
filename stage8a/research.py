"""Score archived text only. No inference or experimental runtime."""
import json
from collections import Counter
from pathlib import Path
from tools.stage7a.score import combined, relevant, load, metrics
root=Path(__file__).parent
def read(path):
    return {x['id']:x for x in map(json.loads,Path(path).open())}

old=read('artifacts/stage7a/baseline.jsonl')
new=read(root/'frozen/baseline.jsonl')
ai=read('artifacts/stage7a/quality-t5-int8-t4.jsonl')
cases={c['id']:c for c in load('holdout-v1.jsonl')}
assert old.keys()==new.keys()==cases.keys()
notes={
'003':'Agreement · proximity | Unknown coordinate nouns and verb. Use the nearer known number after nor. Avoid ambiguous collective members.',
'005':'Agreement · inversion | Postverbal subject parsed as object. Require fronted location, positional verb and counted plural. Avoid singular units. T5 changes location into exclusion.',
'098':'Agreement · plural | Unknown count noun. Extend the bounded number lexicon. Avoid plural-looking proper names.',
'024':'Word choice · influence | No verb sense rule. Flag modal + effect before an existing system for review only. Creating a result is valid.',
'027':'Word choice · direction | No motion frame. Require finite motion and a following determiner. Preserve passive readings and independent events.',
'029':'Possession | Transitive frame omitted folding. Extend it for known parts. Avoid it is plus predicate noun.',
'030':'Comparison | Comparative absent from allowlist. Require comparison target. Preserve temporal then.',
'034':'Clause boundary · fused | No pronoun boundary. The parser reads a particle as a preposition. A directional object can be valid. Defer pending stronger independent-clause evidence.',
'035':'Clause boundary · ellipsis | No predicate recovery. Ellipsis can be intentional and the missing predicate is uncertain. Defer. The possible completion is be.',
'040':'Comma · compound predicate | Missing removal path. Check two short transitive predicates sharing one subject. Allow contrast, series and deliberate pauses.',
'041':'Comma · splice | Optional rule previously off. Require two local statements and exclude conjunctions and attribution. Offer a semicolon without supplying a logical relation.',
'043':'Comma · opener | Optional rule off and csubj parse. Require participial subtree followed by explicit main subject. Avoid gerund subjects.',
'053':'Comma · apposition | Relative clauses only. Require opening delimiter, named possessive, identifying modifier and a following finite verb. Avoid restrictive titles.'}
def hits(c,fs):
    return [f['rule_id'] for f in fs if relevant(c,f,True)]
def ids(fs):
    return ', '.join(f['rule_id'] for f in fs) or '—'
with (root/'research.md').open('w') as out:
    def line(s): print(s,file=out)
    line('# Stage 7A archive review\n\nSource files are baseline.jsonl and quality-t5-int8-t4.jsonl under artifacts/stage7a and the unchanged tools/stage7a/data holdout. Expected edits use the original anchor and first approved repair. Each row was a baseline objective miss. An em dash under result means defer.\n')
    line('|Principle|ID|Original|Earlier findings|Expected|T5|Result|Cause, recommended scope and exceptions|\n|---|---|---|---|---|---|---|---|')
    count=0
    for n,note in notes.items():
        k='original-'+n
        c=cases[k]
        lo,hi=c['location']
        expect=c['text'][:lo]+c['fixes'][0]+c['text'][hi:]
        found=hits(c,new[k]['findings'])
        assert not hits(c,old[k]['findings']) and any(relevant(c,f) for f in ai[k]['findings'])
        count+=bool(found)
        principle,reason=note.split(' | ')
        line(f"|{principle}|{n}|{c['text']}|{ids(old[k]['findings'])}|{expect}|{ai[k]['raw']}|{', '.join(found) or '—'}|{reason}|")
    line(f'\nRecovered {count}/13 annotated locations. Detection does not imply automatic repair.\n\n## Additional false positives\n\nPreserve relative-clause scope, optional pauses, separate sentences and paragraphs, scene nouns, timing and invented names. Repeated profile variants count separately. The last column includes unchanged existing findings.\n')
    line('|ID|Original|T5 proposal|Current findings|\n|---|---|---|---|')
    rejected=[]
    for k,a in ai.items():
        if k not in cases or not k.startswith('original-'):continue
        c=cases[k]
        for f in combined(c['text'],a,old[k])['findings'][len(old[k]['findings']):]:
            if not relevant(c,f):
                rejected.append(k)
                line(f"|{k}|{c['text'].replace(chr(10),'<br>')}|{a['raw']}|{ids(new[k]['findings'])}|")
    assert len(rejected)==15
    line('\n## Changed diagnostics on all 505 passages\n\nComparison uses identifiers and exact diagnostic ranges. Prose-only explanation updates are excluded.\n')
    for k,c in cases.items():
        def sig(rows):
            return Counter((f['rule_id'],f['start'],f['end']) for f in rows[k]['findings'])
        gain=sig(new)-sig(old)
        loss=sig(old)-sig(new)
        if gain or loss:
            kind='intended recovery' if hits(c,new[k]['findings']) and not hits(c,old[k]['findings']) else 'review'
            if kind=='review':
                if k.startswith('regression-comma'):
                    kind='intended default coverage of inherited comma label'
                elif k.startswith('regression-grammar'):
                    kind='convention disagreement, short clauses amid agreement errors'
                elif k.startswith('published-') and loss:
                    kind='removed alert in presumed acceptable prose, no positive label lost'
                elif k.startswith('published-'):
                    kind='new presumed false positive, historical usage needs review'
            line(f"\n- {k} ({kind}) added {list(gain)}, removed {list(loss)}")
    for label,run in [('Before',old),('After',new)]:
        group=[(c,run[k],True) for k,c in cases.items() if k.startswith('original-')]
        stats=metrics(group)
        (root/(label.lower()+'-stage7.json')).write_text(json.dumps(stats,indent=2)+'\n')
