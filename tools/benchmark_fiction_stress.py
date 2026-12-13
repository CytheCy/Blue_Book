"""Bounded Stage 6 engine stress measurements, separate from GUI matrix."""
import json,time,sys,platform,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blue_book_engine import CheckConfig,Category
from blue_book_engine.editorial import CustomRule,built_in_profiles
from blue_book_engine.fiction import FictionAnalyzer
from blue_book_engine.fiction_document import FictionDocument
from blue_book_engine.statistics import document_statistics

def timed(fn):
 t=time.perf_counter();result=fn();return dict(ms=(time.perf_counter()-t)*1000,result=result)
rules=tuple(CustomRule('custom.stress.'+str(i),'term'+str(i),replacement='Fiction'+str(i)) for i in range(5000))
a=FictionAnalyzer();c=CheckConfig(frozenset({Category.STYLE}),custom_rules=rules)
text='The term4999 glows. The term3000 fades.'
results={'custom_5000_cold':timed(lambda:len(a.check(text,c))),'custom_5000_warm':timed(lambda:len(a.check(text,c)))}
passage='The lantern lights the passage. “Come,” she says. The river flows beyond the gate.\n'
text=passage*7000
session=FictionDocument(CheckConfig(frozenset({Category.DIALOGUE})))
results['initial_index']=timed(lambda:len(session.update(text)))
count=session.index.tokenizations
results['edit_near_start']=timed(lambda:len(session.update('A new line.\n'+text)))
results['retokenized_blocks']=session.index.tokenizations-count
results['statistics']=timed(lambda:session.statistics())
results['profile_switch_30']=timed(lambda:[session.configure(p.config()) for _ in range(10) for p in built_in_profiles()])
Path('artifacts/performance-stage6-stress.json').write_text(json.dumps(dict(platform=platform.platform(),results=results),indent=2)+'\n')
print(json.dumps(results,indent=2))
