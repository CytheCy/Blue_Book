"""Run matched negative controls for every built-in after the positive switch suite."""
from pathlib import Path
import json
from blue_book_engine import RULES, CheckConfig
from blue_book_engine.fiction import FictionAnalyzer
from blue_book_engine.spelling import SpellingAnalyzer
from blue_book_engine.dictionary import Hunspell
from blue_book_engine.parser import SpacyParser
from blue_book_engine.grammar import GrammarAnalyzer
from blue_book_engine.commas import CommaAnalyzer
from blue_book_engine.punctuation import PunctuationAnalyzer
import test_commas, test_unnecessary_commas, test_grammar, test_punctuation
from test_stage8a import examples

root=Path(__file__).parent
control={
    'spelling.dictionary':'The misspelled word.',
    'commas.series':'She found keys, coins, two lamps and a coat.',
    'commas.appositive':'The harp, Mae’s only treasure, falls.',
    'commas.predicate':'She opened the door, and her brother closed it.',
    'dialogue.tag_punctuation':'“In a minute,” he answers.',
    'dialogue.tag_capitalization':'“Are we lost?” She checks the map.',
    'dialogue.beat_punctuation':'“Listen,” she whispers.',
    'dialogue.beat_capitalization':'“Is that you?” he asks.',
    'dialogue.opening':'“I wonder,” she says, “if he knows.”',
    'dialogue.resumption':'“I wonder,” she says, “if he knows.”',
    'dialogue.tags_after':'“No.” She turns away.',
    'dialogue.tags_before':'“Come in,” he whispers.',
    'dialogue.tags_interrupt':'“I might,” she says. “I might not.”',
    'dialogue.repeated_tags':'“Left,” she says. “Right,” he replies.',
    'dialogue.beats_before':'He opens the hatch. “Go.”',
    'dialogue.speakers':'“Yes,” Mary says. “Yes,” Mary repeats.',
    'style.filter':'The stone feels cold.',
    'style.weasel':'The weather is certain to change.',
    'style.filler':'The bus just arrived.',
    'style.passive':'He has locked the gate.',
    'style.speech_adverb':'“Wait.” She walks slowly.',
    'style.action_adverb':'“Hush,” she whispers softly.',
    'style.ly_adverb':'The lovely old steps creak.',
    'style.stacked_adverbs':'She walks slowly but steadily.',
    'style.intensifier':'The water is cold.',
    'style.redundant_adverb':'They whisper urgently.',
    'style.redundancy':'She will return tomorrow.',
    'style.duplicate':'They had had enough.',
    'style.repetition':'A window opens. Another window closes.',
    'style.phrase_repetition':'A silver key fits. A silver lock clicks.',
    'style.openings':'I know her. I know him.',
    'style.weak':'She climbs the ladder.',
    'style.length':'She opens the door.',
    'style.fragment':'The box on the table rattles.',
    'style.contractions':'“Yes, I am.”',
    'style.avoid_contractions':'A guard found the captain’s boots.',
    'style.tense':'She remembers what happened yesterday.',
    'style.emotion':'He swallowed hard.',
    'style.cliche':'The ice crackles beneath us.',
    'style.wordiness':'She waits to see.',
    'style.exclamations':'“Watch out!”'
}
for category,mod in (('commas',test_commas),('commas',test_unnecessary_commas),
                     ('punctuation',test_punctuation),('grammar',test_grammar)):
    for key,bad,good in mod.CASES:
        control[category+'.'+key]=good

def main():
    positive=examples()
    assert set(control)==set(positive)=={r.identifier for r in RULES}
    p=SpacyParser()
    d=Hunspell()
    fiction=FictionAnalyzer(p)
    providers=dict(spelling=SpellingAnalyzer(d),commas=CommaAnalyzer(p),grammar=GrammarAnalyzer(p),
                   punctuation=PunctuationAnalyzer(p),dialogue=fiction,style=fiction)
    rows={}
    for r in RULES:
        rid=r.identifier
        c=CheckConfig(rule_overrides={rule.identifier:rid==rule.identifier for rule in RULES},
            serial_comma='require',show_optional=True,punctuation_optional=True,grammar_optional=True,
            grammar_probable=True,grammar_suppress_uncertain=False,style_dialogue=True,style_observations=True,
            max_sentence_words=6,narration_tense='present',em_dash_spacing='closed',ellipsis_representation='unicode')
        options={} if r.category.value in ('commas','spelling') else dict(completed=True)
        def count(t):
            return sum(f.rule_id==rid for f in providers[r.category.value].check(t,c,**options))
        a,b=count(positive[rid]),count(control[rid])
        assert a and not b,(rid,a,b,control[rid])
        rows[rid]=dict(positive=positive[rid],positive_count=a,negative=control[rid],negative_count=b)
    d.close()
    (root/'controls.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    print(len(rows),'paired controls passed')

if __name__=='__main__':main()
