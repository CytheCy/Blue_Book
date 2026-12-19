"""Fresh sample after development. No engine imports. Keep one version per passage."""
import hashlib
import json
from pathlib import Path
import sys
import random
import re

root=Path(__file__).parent
final='--final' in sys.argv
rng=random.Random(824 if final else 811)
seen=set()
def key(s):
    return re.sub(r'[^a-z]','',s.lower())
for row in map(json.loads,(root/'holdout.jsonl').open()):
    t=row['text']
    for a,b,repl,_ in reversed(row['labels']):
        t=t[:a]+repl+t[b:]
    seen.add(key(t))
texts=[]
old=' '.join(p.read_text() for group in ('tests/corpus/*.json','tools/stage7a/data/*.jsonl') for p in Path().glob(group))
for book in ((36,120,113) if final else (35,1661,84)):
    raw=Path('/tmp/wells' if book==35 else f'/tmp/book{book}').read_text()
    raw=raw.split('*** START OF')[1].split('*** END OF')[0]
    for para in raw.split('\n\n'):
        for t in re.split(r'(?<=[.!?]) +(?=[“A-Z])',' '.join(para.split())):
            if (8<=len(t.split())<=40 and re.fullmatch(r'“?[A-Z][a-zA-Z ,;:’“”!?…—.\x27-]+[.!?]”?',t)
                    and t.count('“')==t.count('”') and t.find('“')<=t.find('”')
                    and not re.search(r'\b(?:Mr|Mrs|Dr|St|Ms)\.$',t)
                    and key(t) not in seen and t not in old):
                texts.append((t,book))
                seen.add(key(t))
rng.shuffle(texts)
rows=[]
def draw(size,pattern,change,rid,spoken=False):
    count=0
    for t,book in texts.copy():
        if ('“' in t)!=spoken:continue
        m=re.search(pattern,t)
        if not m:continue
        a,b=m.span(1)
        repl=change(m[1])
        labels=[[a,a+len(repl),m[1],rid]] if rid else []
        rows.append(dict(text=t[:a]+repl+t[b:],labels=labels,source=f'https://www.gutenberg.org/ebooks/{book}',human_review='pending'))
        texts.remove((t,book))
        count+=1
        if count>=size:break
    print(rid,count)
if final:
    for line in (root/'final.psv').read_text().splitlines():
        text,*annotations=line.split('|')
        labels=[]
        for entry in annotations:
            token,fix,rid=entry.split('/')
            pos=text.index(token)
            labels.append([pos,pos+len(token),fix,rid])
        rows.append(dict(text=text,labels=labels,source='Stage 8A final original, agent',human_review='pending'))
    draw(30,r'(,) (?:and|but) (?:he|she|they|we|I) [a-z]',lambda _:'','commas.compound')
    draw(20,r'^(?:When|If|While|After|Before) [^,]{12,90}(,) (?:he|she|they|we|I) ',lambda _:'','commas.intro_clause')
draw(65 if final else 85,r'\b(?:He|She|It|he|she|it) (was|is|has)\b',{'was':'were','is':'are','has':'have'}.get,'grammar.agreement')
draw(35,r'\b(?:They|We|they|we) (are|were|have)\b',{'are':'is','were':'was','have':'has'}.get,'grammar.agreement')
draw(25,r'\b(?:could|would|should) (have) (?:been|seen|made|found|had|known|told|done|thought|taken|given)\b',lambda _:'of','modal')
draw(25,r'\b(an) (?=[aeiou][a-z]+\b)',lambda _:'a','grammar.article')
draw(30,r'\b(the) [a-z]',lambda w:w+' '+w,'style.duplicate')
draw(25,r'[a-z]( )[a-z]',lambda _:'  ','punctuation.spacing')
draw(30,r'\b(the|which|was|with|their|and|could|would|before)\b',lambda s:s[0]+s[2]+s[1]+s[3:],'spelling.dictionary')
draw(30,r'(,)” (?:he|she) (?:said|asked|replied|whispered|cried)\b',lambda _:'.','dialogue.tag_punctuation',True)
for row in rows:
    if row['labels'] and row['labels'][0][3]=='modal':
        label=row['labels'][0]
        label[3]='grammar.'+row['text'][:label[0]].split()[-1]+'_have'
draw(90,r'^()',lambda _:'','',True)
draw(500-len(rows),r'^()',lambda _:'','')
assert len(rows)==500
rng.shuffle(rows)
out=root/('final.jsonl' if final else 'reserve.jsonl')
with out.open('x') as f:
    for row in rows:print(json.dumps(row,ensure_ascii=False),file=f)
out.with_suffix('.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  stage8a/'+out.name+'\n')
