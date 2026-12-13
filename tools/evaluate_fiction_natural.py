"""Natural-fiction false-alarm audit, not an independently adjudicated gold corpus."""
import hashlib,json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blue_book_engine import CheckConfig,Category
from blue_book_engine.fiction_document import FictionDocument
source=Path('tests/corpus/pride-and-prejudice-gutenberg-1342.txt')
p=Path('tests/corpus/fiction-natural-holdout-v1.json')
if '--create' in sys.argv:
 if p.exists():raise SystemExit('Refusing to overwrite frozen natural holdout')
 text=source.read_text(encoding='utf-8-sig');text=text[text.index('It is a truth universally acknowledged'):]
 paragraphs=[];count=0
 for block in re.split(r'\n\s*\n',text):
  block=' '.join(block.splitlines()).strip()
  if not block:continue
  paragraphs.append(dict(text=block,expected=[],annotation='Presumed acceptable published prose; no per-finding human adjudication'))
  count+=len(block.split())
  if count>=25000:break
 p.write_text(json.dumps(dict(version=1,source_url='https://www.gutenberg.org/cache/epub/1342/pg1342.txt',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),license='Project Gutenberg edition: public domain in the USA; complete source/license retained alongside this corpus.',methodology='First 25,000+ words beginning at the novel opening, complete paragraphs, hard line wraps joined. Historical British fiction; presumed-correct negative labels assigned programmatically, not independently reviewed. False-alarm candidates require editorial adjudication. No positive labels; recall cannot be measured.',cases=paragraphs),ensure_ascii=False,indent=2)+'\n')
 Path(str(p)+'.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'\n')
assert hashlib.sha256(p.read_bytes()).hexdigest()==Path(str(p)+'.sha256').read_text().strip()
corpus=json.loads(p.read_text());text='\n'.join(r['text'] for r in corpus['cases']);d=FictionDocument(CheckConfig(frozenset({Category.DIALOGUE})));fs=d.update(text)
from collections import Counter
result=dict(methodology=corpus['methodology'],words=len(text.split()),paragraphs=len(corpus['cases']),presumed_false_alarm_candidates=len(fs),candidates_per_1000_words=len(fs)*1000/len(text.split()),recall=None,precision=None,by_rule=dict(Counter(f.rule_id for f in fs)),statistics=d.statistics(),candidates=[dict(rule=f.rule_id,start=f.start,end=f.end,context=text[max(0,f.start-80):f.end+100]) for f in fs])
Path('artifacts/fiction-natural-evaluation-v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False,indent=2))
