"""Deterministically sample public-domain US fiction. Requires local UTF-8 Gutenberg downloads."""
from pathlib import Path
import re,random,json,hashlib
root=Path(__file__).parent
out=root/'holdout.jsonl'
rng=random.Random(801)
rows=[]
old=' '.join(p.read_text() for group in ('tests/corpus/*.json','tools/stage7a/data/*.jsonl') for p in Path().glob(group))
def add(t,edits,source):
    labels=[]
    for token,replacement,rule in edits:
        a=t.index(token)
        labels.append([a,a+len(token),replacement,rule])
    rows.append(dict(text=t,labels=labels,source=source,human_review='pending'))
for book in (35,1661,84):
    raw=Path('/tmp/wells' if book==35 else f'/tmp/book{book}').read_text()
    raw=raw.split('*** START OF')[1].split('*** END OF')[0]
    candidates=[]
    for p in raw.split('\n\n'):
        for s in re.split(r'(?<=[.!?]) +',' '.join(p.split())):
            if re.fullmatch('[A-Z][a-zA-Z ,;:’—-]+[.!?]',s) and 8<=len(s.split())<=34 and s not in old and s not in candidates:
                candidates.append(s)
    rng.shuffle(candidates)
    for i,s in enumerate(candidates[:160]):
        edits=[]
        if i<60:
            words=s.split()
            idx=rng.randrange(1,len(words)-1)
            word=words[idx]
            if word.isalpha() and i%3==0:
                words[idx]=word+' '+word
                edits=[(words[idx],word,'style.duplicate')]
            elif i%3==1:
                words[idx]+='qzx'
                edits=[(words[idx],word,'spelling.dictionary')]
            else:
                words[idx]+=' '
                edits=[('  ',' ','punctuation.spacing')]
            s=' '.join(words)
        add(s,edits,f'https://www.gutenberg.org/ebooks/{book}'+(' seeded' if edits else ' presumed acceptable'))
for line in (root/'new.psv').read_text().splitlines():
    t,*edits=line.split('|')
    add(t,[e.split('/') for e in edits],'Stage 8A original, agent')
assert len(rows)>=500
with out.open('x') as f:
    for row in rows:print(json.dumps(row,ensure_ascii=False),file=f)
out.with_suffix('.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  stage8a/holdout.jsonl\n')
