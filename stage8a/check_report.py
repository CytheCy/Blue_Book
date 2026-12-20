"""Consistency checks for the checked-in Stage 8A evidence. No parser or UI startup."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from blue_book_engine import RULES

root = Path(__file__).parent
def data(name):
    return json.loads((root/name).read_text())

def rows(name):
    return list(map(json.loads,(root/name).read_text().splitlines()))

for directory in (root,root.parent/'tools'/'stage7a'/'data'):
    for checksum in directory.glob('*.sha256'):
        path = checksum.with_suffix('.jsonl') if directory==root else checksum.with_suffix('')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==checksum.read_text().split()[0],path

ids={r.identifier for r in RULES}
assert len(ids)==120 and set(data('controls.json'))==ids
assert all(d['positive_count'] and d['negative_count']==0 for d in data('controls.json').values())
verified=data('verification.json')
assert verified['switches']==len(ids)
assert verified['tested_edits']==sum(verified['by_rule'].values())
print('Paired controls and replay',len(ids),verified['tested_edits'])

for dataset,file in [('holdout','accuracy'),('reserve','reserve-scores'),
                     ('final','final-scores'),('independent','independent-scores')]:
    cases=rows(dataset+'.jsonl')
    labels=sum(len(r['labels']) for r in cases)
    assert len(cases)>=500
    assert all(0<=a<=b<=len(r['text']) and rid in ids for r in cases for a,b,_,rid in r['labels'])
    scores=data(file+'.json')
    for version in ('before','first','after'):
        raw=rows(version+'-'+dataset+'.jsonl')
        assert Counter((i,n) for i,n,_ in raw)==Counter((i,n) for i in range(len(cases)) for n in scores[version])
        for i,n,fs in raw:
            t=cases[i]['text']
            for f in fs:
                assert t[f['start']:f['end']]==f['original_text']
        for n,result in scores[version].items():
            m=result['scores']['all']
            assert m['tp']+m['fn']==labels
            assert m['tp']==len(result['hits'])
            assert ids<=result['scores'].keys()
            for scopes in [('spoken','narration'),{r.category.value for r in RULES}]:
                for key in ('tp','fp','fn'):
                    assert sum(result['scores'][scope][key] for scope in scopes)==m[key]
            if version=='after':assert not result['lost'],(dataset,n,result['lost'])
    print(dataset,len(cases),labels,'no baseline hits lost')

for platform in ('offscreen','wayland'):
    for n,profile in data('gui-'+platform+'.json').items():
        assert profile['engine_only']==[['commas.tag_before',486,487]]
        assert not profile['editor_only']
        assert profile['visible']+1==profile['engine']==data('diagnostic.json')['after'][n]['raw']
        if platform=='offscreen' and n=='General Fiction':
            assert profile['popup'] and profile['after_accept']==profile['visible']-1

assert len(rows('frozen/baseline.jsonl'))==505
assert rows('frozen/baseline.jsonl')==rows('archived-replay.jsonl')
assert not (root/'frozen/tests').is_symlink()
for path in root.glob('*.md'):
    for link in re.findall(r'\]\(([^)]+)\)',path.read_text()):
        if link.startswith('https://'): continue
        assert (root/link.split('#')[0]).exists(), (path.name,link)
print('GUI, paired archive runs and local report links agree')
