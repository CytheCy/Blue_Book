"""Per-subgroup execution costs on original complex narration, warm shared parser."""
import json,sys,time,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blue_book_engine import CheckConfig,Category
from blue_book_engine.grammar import GrammarAnalyzer
from blue_book_engine.catalog import GRAMMAR_RULES
from blue_book_engine.parser import SpacyParser
p=SpacyParser();a=GrammarAnalyzer(p)
text='The container of batteries are empty. She has went outside, remembering the warning he gave yesterday. The door opens she enters. This machines are broken. She enjoys reading, writing, and to swim.'
t=time.perf_counter();p.parse(text);initial=(time.perf_counter()-t)*1000
results={}
for group in sorted({r.subcategory for r in GRAMMAR_RULES}):
 c=CheckConfig(frozenset({Category.GRAMMAR}),{r.identifier:r.subcategory==group for r in GRAMMAR_RULES},grammar_optional=True)
 samples=[]
 for _ in range(100):
  t=time.perf_counter();a.check(text,c,completed=True);samples.append((time.perf_counter()-t)*1000)
 results[group]=dict(median_ms=statistics.median(samples),max_ms=max(samples),samples=len(samples))
Path('artifacts/performance-stage5-groups.json').write_text(json.dumps(dict(cold_parse_including_init_ms=initial,parser_initialization_ms=p.initialization_ms,parser_hits=p.hits,parser_misses=p.misses,groups=results),indent=2)+'\n')
