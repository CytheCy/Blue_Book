"""Controlled serial engine probes. No GUI/physical latency claims.
Run after pytest has stopped: .venv/bin/python tools/benchmark_stage6b.py
"""
import sys,time,json,statistics,platform
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blue_book_engine import CheckConfig,Category
from blue_book_engine.editorial import CustomRule,CustomMatcher
from blue_book_engine.fiction_document import FictionDocument

def summary(xs):
    v=sorted(xs)
    return dict(min_ms=v[0],median_ms=statistics.median(v),max_ms=v[-1],p95_ms=v[min(len(v)-1,int(.95*len(v)))],samples=len(v))
def measure(fn,n=5):
    xs=[]
    for _ in range(n):
        start=time.perf_counter();fn();xs.append((time.perf_counter()-start)*1000)
    return summary(xs)
results={'methodology':'Serial engine-only final-build probes, five repetitions; no concurrent tests. Cold includes constructing matcher; warm reuses it. Host frequency/load uncontrolled. Not comparable to GUI Stage 5/6 matrices.','platform':platform.platform(),'custom':[],'document':[]}
for count in (100,1000,5000,10000):
    for kind in ('whole_word','phrases','substrings','adversarial_substrings'):
        rules=tuple(CustomRule('custom.bench.'+str(i),('prefix shared term'+str(i) if kind=='phrases' else 'a'*30+str(i) if kind=='adversarial_substrings' else 'term'+str(i)),whole_word='substrings' not in kind) for i in range(count))
        matcher=CustomMatcher(rules)
        for matching in (False,True):
            text=(rules[-1].phrase+' ' if matching else 'unrelated prose ')*100
            if kind=='adversarial_substrings':text=('a'*100+'x ')*100+(rules[-1].phrase if matching else '')
            cold=measure(lambda:list(CustomMatcher(rules).matches(text)))
            warm=measure(lambda:list(matcher.matches(text)))
            results['custom'].append(dict(entries=count,kind=kind,matching=matching,cold=cold,warm=warm))
for size in (1000,10000,50000,100000):
    for diverse in (False,True):
        paragraph='The lantern lights the passage. “Come,” she says. The river flows beyond the gate.'
        lines=[]
        while sum(map(lambda s:len(s.split()),lines))<size: # setup excluded from timing
            lines.append(paragraph if not diverse else f'At station {len(lines)}, the keeper records a different tide. “Wait,” she says. The lantern shines beyond pier {len(lines)}.')
        text='\n'.join(lines);cfg=CheckConfig(frozenset({Category.STYLE}),{'style.repetition':True},style_observations=True,repetition_exclude_names=False)
        cold=measure(lambda:FictionDocument(cfg).update(text))
        d=FictionDocument(cfg);d.update(text);tokenizations=d.index.tokenizations
        toggle=[False]
        def edit():
            toggle[0]=not toggle[0];d.update(('A new beginning.\n' if toggle[0] else '')+text)
        edit_times=measure(edit)
        stats=measure(d.statistics)
        results['document'].append(dict(target_words=size,actual_words=len(text.split()),diverse=diverse,cold=cold,edit_near_start=edit_times,retokenized=d.index.tokenizations-tokenizations,statistics=stats))
Path('artifacts/performance-stage6b-engine.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
