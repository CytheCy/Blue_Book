"""Freeze original set D without importing either checker. All offsets are Unicode."""
from pathlib import Path
import hashlib
import json
import re
root = Path(__file__).parent
codes = dict(C='commas.compound', I='commas.intro_clause', Q='commas.tag_before', G='grammar.agreement',
             P='punctuation.its_possessive', S='commas.splice', T='grammar.then_than',
             D='spelling.dictionary', H='punctuation.hyphen_compound', A='dialogue.tag_punctuation',
             B='dialogue.tag_capitalization', E='dialogue.beat_punctuation', R='style.duplicate',
             K='punctuation.its_contraction')
rows = []
for line in (root/'independent.txt').read_text().splitlines():
    if line.startswith('# '):
        title = line[2:]
        continue
    if not line: continue
    text, cursor, labels = '', 0, []
    for m in re.finditer(r'\[([^|\[\]]+)\]', line):
        original, repair, rule = m[1].split('/')
        assert original != repair
        text += line[cursor:m.start()]
        labels.append([len(text), len(text)+len(original), repair, codes.get(rule,rule)])
        text += original
        cursor = m.end()
    text += line[cursor:]
    assert '[' not in text and ']' not in text
    rows.append(dict(text=text, labels=labels, source='Stage 8A original · '+title,
                     human_review='pending', annotation='agent, original prose and labels'))
assert len(rows)==len({r['text'] for r in rows})==500
old = {json.loads(s)['text'] for name in ('holdout','reserve','final') for s in (root/f'{name}.jsonl').read_text().splitlines()}
assert not old.intersection(r['text'] for r in rows)
out = root/'independent.jsonl'
with out.open('x') as file:
    for row in rows:
        print(json.dumps(row, ensure_ascii=False),file=file)
out.with_suffix('.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  stage8a/'+out.name+'\n')
print(len(rows),sum(not r['labels'] for r in rows),sum(len(r['labels']) for r in rows))
