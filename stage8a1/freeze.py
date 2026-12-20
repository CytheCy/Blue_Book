"""Build evaluation v1 without importing the checker. Refuse to replace a freeze."""
import hashlib
import sys
import json
from pathlib import Path
import random
import re

root = Path(__file__).parent
rng = random.Random(8101)
codes = dict(C='commas.compound', I='commas.intro_clause', Q='commas.tag_before',
             G='grammar.agreement', P='punctuation.its_possessive', S='commas.splice',
             T='grammar.then_than', D='spelling.dictionary', A='dialogue.tag_punctuation',
             K='punctuation.its_contraction')
rows = []
seen = {json.loads(line)['text'] for file in ('independent','holdout','reserve','final')
        for line in Path(f'stage8a/{file}.jsonl').open()}

def record(text, labels, source, annotation):
    assert text not in seen
    seen.add(text)
    rows.append(dict(text=text,labels=labels,source=source,human_review='pending',annotation=annotation))

confirmation = '--confirmation' in sys.argv
if confirmation:
    seen.update(json.loads(l)['text'] for l in (root/'unseen.jsonl').open())
    seen.update(json.loads(l)['text'] for l in Path('tools/stage7a/data/holdout-v1.jsonl').open())
for line in (root/('confirmation.txt' if confirmation else 'scenes.txt')).read_text().splitlines():
    if line.startswith('# '):
        title = line[2:]
        continue
    text, cursor, labels = '', 0, []
    for m in re.finditer(r'\[([^\[\]]+)\]', line):
        original, repair, rule = m[1].split('/')
        assert original != repair
        text += line[cursor:m.start()]
        labels.append([len(text), len(text)+len(original), repair, codes.get(rule,rule)])
        text += original
        cursor = m.end()
    text += line[cursor:]
    assert '[' not in text and ']' not in text
    record(text,labels,'Original v1 · '+title,'agent authored')
print(len(rows))
if confirmation:
    assert len(rows)==120
    with (root/'confirmation.jsonl').open('x') as file:
        for row in rows:print(json.dumps(row,ensure_ascii=False),file=file)
    sys.exit()
assert len(rows)==150
mutations=[
    (r'\b(?:he|she|it) (was)\b','were','G'),
    (r'\b(?:we|they|you) (were)\b','was','G'),
    (r'\b(?:he|she|it) (is)\b','are','G'),
    (r'\b(than)\b','then','T'),
    (r'\b(?:should|could|would) (have) \w+ed\b','of',None),
    (r'\b(a) [bcdfgjklmnpqrstvwy][a-z]+\b','an','grammar.article'),
    (r'\b(its) [a-z]+\b',"it's",'P'),
    (r'\b(there)\b','thre','D'),
    (r'(,) and (?:he|she|they|it|I|we)\b','','C'),
    (r'^(?:If|When|While|After|As) [^,;.!?]{8,72}(,) (?:he|she|they|I|we|the)\b','','I')]
for book,n in [(98,120),(1342,120),(55,110)]:
    raw=Path(f'/tmp/novel{book}').read_text(encoding='utf-8-sig')
    body=raw.split('*** END OF')[0]
    body=body[body.index('It is a truth universally'):] if book==1342 else body[len(body)//10:]
    pool=[]
    for para in body.split('\n\n'):
        text=' '.join(para.split())
        if (text not in seen and 7<=len(text.split())<=58 and text[-1] in '.”!?’'
            and text.count('“')==text.count('”') and not re.search('[*_#\\[\\]]',text)):
            pool.append(text)
    rng.shuffle(pool)
    source=f'https://www.gutenberg.org/ebooks/{book}'
    for pattern,change,code in mutations:
        taken=0
        for t in pool:
            m=re.search(pattern,t)
            if not m or t in seen:continue
            left,right=m.span(1)
            text=t[:left]+change+t[right:]
            if text in seen:continue
            rule=codes.get(code,code) if code else 'grammar.'+m[0].split()[0]+'_have'
            record(text,[[left,left+len(change),m[1],rule]],source,'automatic mutation')
            seen.add(t)
            taken+=1
            if taken==5:break
    for t in pool:
        if sum(r['source']==source for r in rows)>=n:break
        if t not in seen:record(t,[],source,'presumed clean')
assert len(rows)==500
out=root/'unseen.jsonl'
with out.open('x') as file:
    for row in rows:print(json.dumps(row,ensure_ascii=False),file=file)
print(len(rows),sum(len(r['labels']) for r in rows))
