"""Cold parser plus uncached original narration, isolated from GUI measurements."""
import sys,json,time,resource
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import psutil
from blue_book_engine.commas import CommaAnalyzer
from blue_book_engine import CheckConfig,Category
p=psutil.Process();a=CommaAnalyzer()
rss=lambda:p.memory_info().rss/1024**2
before=rss();t=time.perf_counter()
a.parser.parse("The ship returned.")
initial=dict(ms=(time.perf_counter()-t)*1000,rss_delta_mib=rss()-before,rss_mib=rss())
rows=[]
for size in (1000,10000,50000,100000):
 a.parser.cache.clear()
 # Unique numeric identifiers prevent paragraph-cache reuse. No model training or tuning.
 texts=[f"When we reached station {i} we found that the doors had been sealed. The courier waited near the stairs while I examined the broken lock."
        for i in range(size//25)]
 total=sum(len(x.split()) for x in texts); t=time.perf_counter()
 count=0
 for text in texts: count+=len(a.check(text,CheckConfig(frozenset({Category.COMMAS}))))
 elapsed=time.perf_counter()-t
 rows.append(dict(requested_words=size,actual_words=total,ms=elapsed*1000,findings=count,
                  rss_mib=rss(),cache_hits=a.parser.hits,cache_misses=a.parser.misses))
Path("artifacts/performance-parser.json").write_text(json.dumps(dict(initialization=initial,measurements=rows,
 peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024),indent=2)+"\n")
print(rows,flush=True)
