"""Produce location, ranking and provenance tables from captured results."""
import json
from pathlib import Path
from results import root,out,strict,datasets,rows_for,records,score,load,old

def report(filename):
    f=(root/filename).open('w')
    return lambda line='':print(line,file=f)

def read(name):
    return json.loads((out/(name+'.json')).read_text())

def pct(x):
    return f'{x:.1%}' if x is not None else '—'

def table():
    put('|Sample|Words|TP|FP|FN|Precision|Recall|F1|FP/1k|Exact first|Different first|No edit|')
    put('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')

def row(label,d):
    values=[d[k] for k in ('words','tp','fp','fn')]+[pct(d[k]) for k in ('precision','recall','f1')]
    values+=[f"{d['fp_per_1000']:.2f}",d['exact'],d['differs'],d['explanation']]
    put('|'+label+'|'+'|'.join(map(str,values))+'|')

def reference(t):
    s=t['text']
    for l,h,repair,_ in reversed(t['labels']):
        s=s[:l]+repair+s[h:]
    return s

def normalized(text):
    return ' '.join(text.split()).casefold()

def collect():
    texts={normalized(x['text']) for x in load(Path('tools/stage7a/data/holdout-v1.jsonl'))}
    for file in Path('tests/corpus').glob('*.json'):
        data=json.loads(file.read_text())
        if isinstance(data,dict):
            for x in data.get('cases',[]):
                if isinstance(x,dict) and x.get('text'):texts.add(normalized(x['text']))
    for dataset in datasets[:-1]:
        for r in rows_for(dataset):texts.update(map(normalized,(r['text'],reference(r))))
    return texts

def subset(name,data,indices):
    rows=rows_for(name)
    answers={}
    for version in ('before','first','after'):
        raw=load(out/'after-unseen.jsonl') if version=='first' else records(name,version)
        # Keep original indices so all records can be cross-referenced.
        answers[version]={p:score(rows,[r for r in raw if r[0] in indices],p) for p in data['before']}
    return answers

put=report('accuracy.md')
put('# Accuracy and correction agreement\n')
put('Strict Copy Editing, one hit per annotated location under the unchanged [Stage 8A matching policy](../stage8a/score.py). All profiles use the same inputs. A different first proposal means its entire edited passage differs from the reference at that location. This includes equivalent alternatives. No edit means a matched explanation. Unmatched proposals are outside those three columns. All word counts use whitespace.\n')
table()
files=['accuracy','reserve-scores','final-scores','independent-scores','unseen-scores']
if (out/'confirmation-scores.json').exists():files.append('confirmation-scores')
series={}
for label,file in zip('ABCDEF',files):
    data=read(file)
    if label=='E':
        data={'before':data['before'],'first':read('first-unseen-scores')['after'],'after':data['after']}
    series[label]=(file,data)
    for version,profiles in data.items():
        row(label+' '+version,profiles[strict]['scores']['all'])
put('\nA–D are development replays. E first is the first run on v1. E after includes safety changes informed by that run. F is a completely separate confirmation sample scored once per engine after those changes. No switches or labels changed between engines.\n')
put('## Passage counts and sources\n')
put('|Set|Passages|Without labels|With multiple labels|Positive locations|Presumed historical|')
put('|---|---:|---:|---:|---:|---:|')
for label,name in zip(series,(*datasets,'confirmation')):
    samples=rows_for(name)
    location_counts=[len(x['labels']) for x in samples]
    historical=sum('gutenberg.org' in x['source'] for x in samples)
    put(f'|{label} · {name}|{len(samples)}|{location_counts.count(0)}|{sum(i>1 for i in location_counts)}|{sum(location_counts)}|{historical}|')
put('\nThe [Stage 8A source notes](../stage8a/README.md) describe A–D. [Provenance and sampling](verification.md) describes E and F. [Annotation review](editorial-audit.md) identifies seven unclosed quotations retained as misses in E and F.\n')
put('## Novelty check\n')
prior=collect()
samples=rows_for('unseen')
repeated=[i for i,r in enumerate(samples) if any(normalized(t) in prior for t in (r['text'],reference(r)))]
put('The first v1 run includes all 500 passages. The additional table excludes matches to either the input or reference after case and whitespace normalization against the earlier Stage 8A sets, Stage 7A archive and text fields in the legacy corpus cases. Repeated source indices are '+', '.join(map(str,repeated))+'. No passages were removed from the primary scores. Source overlap and adaptation of historical prose limit independence.\n')
table()
for key,indices in [('distinct',set(range(len(samples)))-set(repeated)),('original',set(range(150))),('published',set(range(150,500)))]:
    data=subset('unseen',series['E'][1],indices)
    for version,profiles in data.items():row(f'{key} {len(indices)} {version}',profiles[strict]['scores']['all'])
    if key=='distinct':(out/'distinct.json').write_text(json.dumps(dict(excluded=repeated,results=data),ensure_ascii=False))
if 'F' in series:
    for sample in samples:prior.update(map(normalized,(sample['text'],reference(sample))))
    confirmation=rows_for('confirmation')
    overlapping=[i for i,r in enumerate(confirmation) if any(normalized(t) in prior for t in (r['text'],reference(r)))]
    put('\nThere were no normalized input or reference matches between the 120 confirmation passages and the earlier sets.' if not overlapping else '\nConfirmation sample overlaps at '+str(overlapping)+'.')
put('\n## Profile and subgroup results\n')
put('Each linked file includes raw alert counts, per-rule metrics, exact hit keys, changes and review items. “Spoken” uses double-quote spans, including quoted emphasis. Historical describes the underlying text, including synthetic changes. Contemporary means original agent-written scenes. Style preferences, advisory dialogue and duplicate proposals follow Stage 8A exclusions. Treat the sets separately because they differ in genre, length, mutation rates and label coverage.\n')
for label,(file,data) in series.items():
    put(f'### [{label}](replay/{file}.json)\n')
    table()
    for version,profiles in data.items():
        for profile,output in profiles.items():
            row(profile+' '+version,output['scores']['all'])
        for g in ('spelling','grammar','grammar.agreement','commas','punctuation','dialogue','style','narration','spoken','historical','contemporary'):
            d=profiles[strict]['scores'].get(g)
            if d and d['tp']+d['fp']+d['fn']:row('Strict '+g+' '+version,d)
    put()
    d=data['after'][strict]
    a=data['before'][strict]
    def fps(x):return {tuple(y[:4]) for y in x['review'] if y[4]=='unmatched'}
    put(f"Strict recovered {len(d['added_hits'])} locations and lost {len(d['lost_hits'])}. New unmatched locations {len(fps(d)-fps(a))}, removed {len(fps(a)-fps(d))}.\n")
put('The [A–E review ledger](replay/review.jsonl) and [confirmation ledger](replay/confirmation-review.jsonl) give both original and proposed text. The [first results](replay/first-unseen-scores.json) are stored separately. The [diagnostic](replay/diagnostic.json) uses the original 33 definite and eight probable labels with its separate Stage 8A scoring conventions.')
