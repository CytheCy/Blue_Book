"""Separate rule CPU time on cached parses from GUI wall time under desktop load."""
import ast
import json
from pathlib import Path
import statistics
import time

from blue_book_engine.commas import CommaAnalyzer
from blue_book_engine.grammar import GrammarAnalyzer
from blue_book_engine.parser import SpacyParser

tree=ast.parse(Path('tools/benchmark_stage6b_gui.py').read_text())
templates=next(ast.literal_eval(n.value) for n in ast.walk(tree)
               if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='templates' for t in n.targets))
texts=[t.format(i=i) for i,t in enumerate(templates)]
p=SpacyParser()
answer={}
for provider in (CommaAnalyzer(p),GrammarAnalyzer(p)):
    for text in texts:provider.check(text)
    start=p.misses
    samples=[]
    for _ in range(5):
        tick=time.process_time_ns()
        for j in range(100):
            for text in texts:provider.check(text)
        samples.append((time.process_time_ns()-tick)/400e6)
    answer[type(provider).__name__]=dict(ms_per_paragraph=samples,median_ms=statistics.median(samples),extra_parse_misses=p.misses-start)
print(json.dumps(answer,indent=1))
