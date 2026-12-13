from blue_book_engine.delimiters import DelimiterState,advance
from blue_book_engine.punctuation import PunctuationAnalyzer
from blue_book_engine import CheckConfig, Category

def test_paragraph_continuation():
 s=advance('“I can’t finish this.')
 assert s.quote=='“'
 assert advance('“Now I can.”',s)==DelimiterState()
 s=advance('"I cannot finish this.')
 assert advance('"Now I can."',s)==DelimiterState()
 assert advance('His device (the [new] one)').brackets==()

def test_cross_paragraph_parenthesis():
 s=advance('The room (')
 assert s.brackets==('(',)
 assert advance('still warm) waited.',s).brackets==()
 assert not PunctuationAnalyzer().check('still warm) waited.',incoming_brackets=s.brackets)

def test_state_is_bounded():
 assert len(advance('('*1000).brackets)==64

def test_exact_contraction_and_preferences():
 a=PunctuationAnalyzer()
 for text,expected in [('Its raining.',"It's raining."),('Its snowing and it’s cold.','It’s snowing and it’s cold.')]:
  f=next(f for f in a.check(text) if f.rule_id=='punctuation.its_contraction')
  assert f.corrections[0].apply(text)==expected
 assert [f.rule_id for f in a.check('Dr.. Vale waits.')] == ['punctuation.period_abbreviation']

def test_punctuation_cache_context_revision_and_bounds():
 from dataclasses import replace
 a=PunctuationAnalyzer()
 assert a.check('Its raining.',revision=1)[0].revision==1
 assert a.check('Its raining.',revision=2)[0].revision==2
 assert a.hits==1
 cfg=CheckConfig(punctuation_narration=False)
 assert not a.check('Its raining.',cfg)
 for i in range(300): a.check(f'The lamps wait {i}.')
 assert len(a.cache)==256
 assert not a.check('Its raining.',cancelled=lambda:True)
