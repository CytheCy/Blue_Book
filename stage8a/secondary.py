"""Development-only ablation of a second pass after an unambiguous apostrophe edit."""
from pathlib import Path
from time import perf_counter
from statistics import median
import json
from blue_book_engine.parser import SpacyParser
from blue_book_engine.commas import CommaAnalyzer
from blue_book_engine.punctuation import PunctuationAnalyzer
from blue_book_engine.grammar import GrammarAnalyzer

root=Path(__file__).parent
cases=[
    ((root/'original.txt').read_text().split('\n\n')[26], [',','opens','closes']),
    ("It lowered it's head, the lights flickers once.", [',','flickers']),
    ("He stands with it’s arms around him, the guards is silent.", [',','is']),
    ("We stare at the bird, it's wings opens and closes.", [',','opens','closes']),
    ("It spread it's wings and soared.", []),
    ("The pilot runs along it's edge and jumps.", []),
    ("She crawled beneath it’s wheels before we could stop her.", []),
    ("The machine shudders, it's doors open and close.", [',']),
    ("The robot lifted it's arms, and the crowd applauded.", []),
    ("We caught a glimpse of snow on it's surface.", []),
    ("The moth folds it's wings, the lights flicker and go out.", [',']),
    ("A spark shoots from it's left engine.", []),
]
parser=SpacyParser()
p=PunctuationAnalyzer(parser)
g=GrammarAnalyzer(parser)
c=CommaAnalyzer(parser)
parser.parse('The bell rings.')
rows=[]
for original,targets in cases:
    fixes=[f for f in p.check(original) if f.rule_id=='punctuation.its_possessive']
    assert len(fixes)==1,original
    fix=fixes[0]
    changed=fix.corrections[0].apply(original)
    deleted=fix.start+2
    assert changed==original[:deleted]+original[deleted+1:]
    def probe(t,second):
        parser.cache.clear()
        start=perf_counter()
        fs=c.check(t)+g.check(t)
        elapsed=(perf_counter()-start)*1000
        locations=set()
        for f in fs:
            if f.rule_id not in ('commas.splice','grammar.agreement'):continue
            assert f.end<=deleted or f.start>=deleted
            shift=int(second and f.start>=deleted)
            a,b=f.start+shift,f.end+shift
            assert original[a:b]==f.original_text
            locations.add((f.rule_id,a,b))
        return locations,elapsed
    before,t1=probe(original,False)
    after,t2=probe(changed,True)
    labels={('commas.splice' if s==',' else 'grammar.agreement',original.index(s),original.index(s)+len(s)) for s in targets}
    rows.append(dict(text=original,labels=sorted(labels),primary=sorted(before),extra=sorted(after-before),
                     gain=len((after-before)&labels),added_fp=len(after-before-labels),first_ms=t1,extra_ms=t2))
result=dict(pairs=len(rows),added_true=sum(r['gain'] for r in rows),added_false=sum(r['added_fp'] for r in rows),
            primary_median_ms=median(r['first_ms'] for r in rows),extra_median_ms=median(r['extra_ms'] for r in rows),
            rows=rows)
(root/'secondary.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print({k:v for k,v in result.items() if k!='rows'})
