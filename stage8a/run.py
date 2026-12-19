"""Run from project root with PYTHONPATH pointing to the engine under test."""
from dataclasses import asdict, replace
import json
from pathlib import Path
import sys
from blue_book_engine import RULES, CheckConfig, Category
from blue_book_engine.editorial import built_in_profiles
from blue_book_engine.parser import SpacyParser
from blue_book_engine.spelling import SpellingAnalyzer
from blue_book_engine.dictionary import Hunspell
from blue_book_engine.commas import CommaAnalyzer
from blue_book_engine.grammar import GrammarAnalyzer
from blue_book_engine.punctuation import PunctuationAnalyzer
from blue_book_engine.fiction_document import FictionDocument

root=Path(__file__).parent
profiles={p.name:p.config() for p in built_in_profiles()}
profiles['All']=CheckConfig(rule_overrides={r.identifier:True for r in RULES},
    show_optional=True,serial_comma="require",grammar_dialogue=True,grammar_probable=True,
    grammar_suppress_uncertain=False,grammar_optional=True,grammar_dialogue_reviews=True,
    punctuation_optional=True,style_observations=True,style_dialogue=True,narration_tense="present")
parser=SpacyParser()
dictionary=Hunspell()
providers=[SpellingAnalyzer(dictionary),CommaAnalyzer(parser),PunctuationAnalyzer(parser),GrammarAnalyzer(parser)]

def analyze(text,c):
    result=[]
    for p in providers:
        result.extend(p.check(text,c))
    result.extend(FictionDocument(c,parser).update(text))
    for f in result:
        assert f.original_text==text[f.start:f.end], f
        for fix in f.corrections:
            assert fix.apply(text)!=text
    return result

if __name__=='__main__':
    name,kind=sys.argv[1:]
    texts=[(root/'original.txt').read_text()] if kind=='fixture' else [json.loads(l)['text'] for l in (root/f'{kind}.jsonl').read_text().splitlines()]
    destination=root/f'{name}-{kind}.jsonl'
    temporary=destination.with_suffix('.tmp')
    with temporary.open('w') as out:
        for i,t in enumerate(texts):
            for profile,c in profiles.items():
                if profile=='All' and kind!='fixture':continue
                fs=analyze(t,c)
                print(json.dumps([i,profile,[asdict(f) for f in fs]],ensure_ascii=False),file=out)
    temporary.replace(destination)
    dictionary.close()
