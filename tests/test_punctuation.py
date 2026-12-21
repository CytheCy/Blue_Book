"""Original development examples, independent of evaluation corpus."""
from dataclasses import replace
import pytest
from blue_book_engine import CheckConfig, Category
from blue_book_engine.punctuation import PunctuationAnalyzer
from blue_book_engine.catalog import PUNCTUATION_RULES, PUNCTUATION_METADATA

CASES=[
('hyphen_compound','A four legged drone.','A four-legged drone.'),
('missing_period','The guard opens the heavy door','The guard opens the heavy door.'),
('period_abbreviation','He called Dr.. Vale.','Dr. Vale weighs 3.5 kilograms.'),
('question_period','Who called?.','Who called?'),
('direct_question','Where are you going.','She knows where you are going.'),
('indirect_question','She asks where he is going?','Where is he going?'),
('exclamation_period','Run!.','Run!!'),
('exclamation_comma','“Run!,” she shouted.','“Run!” She opened the gate.'),
('comma_semicolon','Although I tried,; I failed.','Although I tried, I failed.'),
('semicolon_dependent','The lamp fails; because the wire is broken.','We met in Reno, Nevada; and Salem, Oregon.'),
('semicolon_transition','The lamp fails; however the door opens.','The lamp fails; however, the door opens.'),
('colon_object','She needs: batteries, wire, and tools.','She needs three things: batteries, wire, and tools.'),
('its_contraction','Its raining.','Its rain collector failed.'),
('its_possessive',"It lost it's battery.",'It lost its battery.'),
('pronoun_possessive',"The lamp is your's.",'The lamp is yours.'),
('quote_period','“I waited”.','“I waited.”'),
('quote_comma','“Wait”, she said.','“Wait,” she said.'),
('question_comma','“Who?”, she asked.','“Who?” she asked.'),
('quote_unmatched','“I waited.','“I waited.”'),
('delimiter','She waited (by the door].','She waited (by the door).'),
('parenthesis_period','She waited (by the door.)','She waited (by the door).'),
('hyphen_adverb','A highly-advanced machine waits.','A friendly-looking machine waits.'),
('hyphen_age','A five year old child waits.','The child is five years old.'),
('hyphen_number','She counted twenty three lamps.','She counted twenty-three lamps.'),
('dash_spacing','She waits — silently.','She waits—silently.'),
('range_dash','They lived there in 2100-2110.','They lived there in 2100–2110.'),
('ellipsis_count','“Well.. perhaps.”','“Well.... Perhaps.”'),
('ellipsis_form','“Well... perhaps.”','“Well… perhaps.”'),
('spacing','She waits.  He sleeps.','She waits. He sleeps.'),
]

def config(key):
 return CheckConfig(frozenset({Category.PUNCTUATION}),{r.identifier:r.identifier=='punctuation.'+key for r in PUNCTUATION_RULES},punctuation_optional=True,em_dash_spacing='closed',ellipsis_representation='unicode')

@pytest.fixture(scope='module')
def analyzer(): return PunctuationAnalyzer()

@pytest.mark.parametrize('key,bad,good',CASES)
def test_each_rule(analyzer,key,bad,good):
 c=config(key)
 fs=analyzer.check(bad,c,revision=9,completed=True)
 assert len(fs)==1,(key,fs)
 f=fs[0]
 assert f.revision==9 and f.source_reference
 fixed=f.corrections[0].apply(bad)
 assert not analyzer.check(fixed,c,completed=True),(key,fixed)
 assert not analyzer.check(good,c,completed=True)
 meta=PUNCTUATION_METADATA[f.rule_id]
 assert meta['source_verified']==('2026-12-13' if key=='hyphen_compound' else '2026-12-06') and meta['source_section'] and meta['source_url'].startswith('https://www.grammarbook.com/punctuation/')
 assert not analyzer.check(bad,replace(c,enabled_categories=frozenset()),completed=True)
 assert not analyzer.check(bad,replace(c,rule_overrides={f.rule_id:False}),completed=True)

@pytest.mark.parametrize('key,bad,good',CASES)
def test_each_unicode_offset_cancel(analyzer,key,bad,good):
 text='😀 '+bad
 for f in analyzer.check(text,config(key),completed=True):
  assert text[f.start:f.end]==f.original_text
  assert f.corrections[0].apply(text)!=text
 assert not analyzer.check(bad,config(key),cancelled=lambda:True)

@pytest.mark.parametrize('text',[
 'Dr. Morgan met J. K. Vale at 3.5 p.m.', 'The U.S. ship arrived.',
 '“I thought perhaps…”','“You mean...?”','“I thought you were—”',
 '“He told me, ‘Wait here.’”', '“The robot’s new battery is cold.”',
 '“I waited.\n\n“I waited longer.”', '# Chapter One', '- A list item',
 '[A link](https://example.com/a(b))','`func([x])`','/tmp/chapter.txt',
 'The child is one year old.','A family-owned factory.','A zyr-vel device.',
 'The clock read 10:30.', 'The ratio was 3:2.', 'Label: value',
 'Cold. Dark. Silence.', 'Did she say “go now”?', 'You are late (aren’t you?).',
 "It's raining.", 'The men’s rooms are upstairs.', "James' ship waited.",
 'The engines stop; the lamps remain lit.', '“Stop!!!”', 'She waited.… He slept.',
])
def test_fiction_exceptions(analyzer,text):
 assert not analyzer.check(text,CheckConfig(frozenset({Category.PUNCTUATION})))

def test_live_and_lazy():
 class NoParser:
  def parse(self,text): raise AssertionError('lexical rules must not parse')
 a=PunctuationAnalyzer(NoParser())
 assert a.check('Run!.')
 assert a.check('tried,;')[0].corrections[0].apply('tried,;') == 'tried,'
 assert not a.check('She opens the door')
 assert not a.check('“I waited.',config('quote_unmatched'))
 assert not a.check('An open (aside')
 assert not a.check('Its raining.',replace(config('its_contraction'),punctuation_narration=False))
 assert not a.check('“Its raining.”',replace(config('its_contraction'),punctuation_dialogue=False))
 assert {r.identifier.split('.')[1] for r in PUNCTUATION_RULES}=={x[0] for x in CASES}

@pytest.mark.parametrize('pair', [',;', ';,'])
@pytest.mark.parametrize('opening,extra,keep', [
 ('Although I tried', ';', ','),
 ('Although she knew I tried', ';', ','),
 ('When we arrived', ';', ','),
 ('I tried', ',', ';'),
 ('The lamp went out', ',', ';'),
 ('Although I tried, I failed', ',', ';'),
])
def test_adjacent_comma_semicolon(analyzer, pair, opening, extra, keep):
 text = f'😀 We waited. {opening}{pair} I failed.'
 finding, = analyzer.check(text)
 assert finding.rule_id == 'punctuation.comma_semicolon'
 assert finding.original_text == text[finding.start:finding.end] == extra
 correction, = finding.corrections
 assert correction.apply(text) == text.replace(pair, keep)

@pytest.mark.parametrize('pair', [',;', ';,'])
def test_adjacent_comma_semicolon_filters(analyzer, pair):
 assert not analyzer.check('tried'+pair, CheckConfig(punctuation_narration=False))
 assert not analyzer.check(f'“I tried{pair} I failed.”', CheckConfig(punctuation_dialogue=False))
 assert not analyzer.check(f'`tried{pair}`')

def test_mixed_separators_in_one_sentence(analyzer):
 text = 'Although I tried,; I failed,; I went home.'
 first, second = analyzer.check(text)
 assert [first.original_text, second.original_text] == [';', ',']
 fixed = first.corrections[0].apply(second.corrections[0].apply(text))
 assert fixed == 'Although I tried, I failed; I went home.'
 assert not analyzer.check(fixed)

def test_transition_does_not_insert_before_semicolon(analyzer):
 text = 'The lamp fails; however; the door opens. The bolt sticks; however it turns.'
 finding, = analyzer.check(text, config('semicolon_transition'))
 assert finding.corrections[0].apply(text) == text.replace('however it', 'however, it')

@pytest.mark.parametrize('text',[
 'He cut pieces measuring 5" and 6".',
 'The function is x = (a + b].',
 '2 + 3)',
 'There were twenty one-dimensional shadows.',
])
def test_measurement_and_number_modifier_ambiguity(analyzer,text):
 assert not analyzer.check(text,CheckConfig(frozenset({Category.PUNCTUATION})))
