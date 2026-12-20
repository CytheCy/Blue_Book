"""Cross-check report evidence without modifying the engine or any frozen labels."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from results import old,root,out,load,strict,rows_for

def read(file):return json.loads(file.read_text())

for file in [*root.glob('*.sha256'),*old.glob('*.sha256'),root/'final-source']:
    for line in file.read_text().splitlines():
        digest,path=line.split(maxsplit=1)
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest,path
for path in (old/'frozen/records').glob('*.json'):
    assert read(path)==read(out/'frozen/records'/path.name),path.name
controls=read(out/'controls.json')
assert len(controls)==120 and all(x['positive_count'] and not x['negative_count'] for x in controls.values())
assert sum(1 for line in (root/'rules.md').read_text().splitlines() if line.startswith('|') and '.' in line)==120
verification=read(out/'verification.json')
assert (verification['switches'],verification['restart_processes'],verification['tested_edits'])==(120,3,3279)
assert len(load(root/'misses.jsonl'))==91
assert len(load(root/'pairs.jsonl'))==287
for c in load(root/'pairs.jsonl'):assert c['expected']==c['first']
assert Counter(x['group'] for x in load(root/'misses.jsonl') if not x['hit'])=={
    'I':4,'J':4,'D':10,'G':3,'H':1}
for name,expected in [('unseen',[11,32,119,142]),('confirmation',[4,36,94])]:
    unbalanced=[]
    for i,row in enumerate(rows_for(name)):
        text=row['text']
        end=len(text)
        for l,r,repair,rid in reversed(row['labels']):
            assert 0<=l<=r<=end
            text=text[:l]+repair+text[r:]
            end=l
        if text.count('“')!=text.count('”') or text.count('"')%2:
            unbalanced.append(i)
    assert unbalanced==expected
    for version in read(out/f'{name}-scores.json').values():
        assert all(i not in expected for i,_,_ in version[strict]['hits'])
for name in ('accuracy','reserve-scores','final-scores','independent-scores','unseen-scores','first-unseen-scores','confirmation-scores'):
    obj=read(out/f'{name}.json')
    for profile,r in obj['after'].items():
        stats=r['scores']['all']
        assert stats['exact']+stats['explanation']+stats['differs']==stats['tp']
        assert len(r['hits'])==stats['tp']
        assert not r['lost_hits'],(name,profile,r['lost_hits'])
    def unmatched(version):
        return {tuple(row[:4]):row[5] for row in obj[version][strict]['review'] if row[4]=='unmatched'}
    prior,latest=map(unmatched,('before','after'))
    for key in prior.keys() & latest.keys():
        assert (prior[key] or '').replace('’',"'")==(latest[key] or '').replace('’',"'")
    if name=='independent-scores':
        assert len(obj['after'][strict]['added_hits'])==sum(r['hit'] for r in load(root/'misses.jsonl'))==69
for k,d in read(out/'diagnostic.json').items():
    for name,report in d.items():
        assert len(report['fp'])==int(k=='fixture') and not report['wrong']
        assert report['hits']['error']=={'All':33,'Strict Copy Editing':29}.get(name,28)
for data in ('base','native','ranked'):
    test=read(root/f'{data}-test.json')[0]
    assert test['errors']['n']==150 and test['valid']['flags']==test['context']['flags']==0
assert read(root/'ranked-test.json')[0]['errors']['top']==[134,145,147]
for file in root.glob('*.md'):
    for uri in re.findall(r'\]\(([^)]+)\)',file.read_text()):
        if uri.startswith('https://'):continue
        assert (root/uri.split('#')[0]).exists(),(file,uri)
for platform,count in [('offscreen',650),('wayland',646)]:
    assert f'{count} passed' in (root/f'{platform}.log').read_text()
print('Source and frozen checksums, six legacy records, controls, links, test logs, paired edits and location totals checked.')
