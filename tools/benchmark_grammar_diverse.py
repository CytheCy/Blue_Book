"""Engine-only diverse prose probe; complements repeated-paragraph GUI matrix.
Numeric identifiers make each paragraph unique, without inventing noun number.
No cache warmup. CPU parsing runs synchronously here, never on a GUI thread.
"""
import json,time,sys,platform
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blue_book_engine.grammar import GrammarAnalyzer
from blue_book_engine import CheckConfig,Category
rows=[]
for size in (1000,10000,50000,100000):
 a=GrammarAnalyzer();c=CheckConfig(frozenset({Category.GRAMMAR}))
 paragraphs=[f'The guard waits beside gate {i}, remembering the message she received yesterday while the robots carry the batteries into the quiet tower near the river.' for i in range(size//25)]
 start=time.perf_counter();count=0
 for paragraph in paragraphs: count+=len(a.check(paragraph,c))
 rows.append(dict(requested_words=size,actual_words=sum(len(x.split()) for x in paragraphs),paragraphs=len(paragraphs),elapsed_ms=(time.perf_counter()-start)*1000,findings=count,initialization_ms=a.parser.initialization_ms,hits=a.parser.hits,misses=a.parser.misses))
Path('artifacts/performance-stage5-diverse.json').write_text(json.dumps(dict(platform=platform.platform(),methodology=__doc__,measurements=rows),indent=2)+'\n')
print(json.dumps(rows,indent=2))
