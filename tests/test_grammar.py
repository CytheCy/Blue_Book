"""Original development fixtures, kept separate from frozen evaluation corpus."""
from dataclasses import replace
import pytest
from blue_book_engine import CheckConfig, Category, check
from blue_book_engine.grammar import GrammarAnalyzer
from blue_book_engine.catalog import GRAMMAR_RULES, GRAMMAR_METADATA

CASES=[
('passed','She ran passed a pier.','She ran past a pier.'),
('whose','Whose wearing my hat?', "Who's wearing my hat?"),
('were','Were going home.', "We're going home."),
('affect','It might effect our equipment.', 'It might effect a change.'),
('lose','We might loose sight of land.', 'We might lose sight of land.'),
('supposed','You are suppose to wait.', 'You are supposed to wait.'),
('agreement','The container of batteries are cold.','The container of batteries is cold.'),
('existential','There was three guards outside.','There were three guards outside.'),
('participle','She had wrote the warning.','She had written the warning.'),
('modal_base','The robot can moves independently.','The robot can move independently.'),
('do_base',"She didn't went outside.","She didn't go outside."),
('progressive','He is walk toward the hatch.','He is walking toward the hatch.'),
('subject_case','Him and Jill enter the room.','He and Jill enter the room.'),
('object_case','The robot follows Jeffrey and I.','The robot follows Jeffrey and me.'),
('reflexive','The robots repair itself.','The robots repair themselves.'),
('who_subject','Whomever needs it may enter.','Whoever needs it may enter.'),
('whom_formal','To who does it belong?','To whom does it belong?'),
('comparison','This is the most fastest robot.','This is the fastest robot.'),
('article','She waits a hour.','She waits an hour.'),
('demonstrative','This machines are broken.','These machines are broken.'),
('could_have','She could of repaired it.','She could have repaired it.'),
('should_have','She should of repaired it.','She should have repaired it.'),
('would_have','She would of repaired it.','She would have repaired it.'),
('parallel','She enjoys reading, writing, and to swim.','She enjoys reading, writing, and swimming.'),
('double_negative',"I don't have no batteries.","I don't have any batteries."),
('fragment','Because the door opens.','The door opens because she enters.'),
('redundant_at','Where is she at?','Where is she?'),
('their','Their going to the tower.',"They're going to the tower."),
('your','Your holding the wrong container.',"You're holding the wrong container."),
('then_than','The box is larger then the other one.','The box is larger than the other one.'),
('to_too','The box is to heavy to move.','The box is too heavy to move.'),
('reflexive_case','Please give the container to myself.','Please give the container to me.'),
('fused','The door opens she enters.','The door opens; she enters.'),
]
@pytest.fixture(scope='module')
def analyzer(): return GrammarAnalyzer()
def cfg(key):
 return CheckConfig(frozenset({Category.GRAMMAR}),{r.identifier:r.identifier=='grammar.'+key for r in GRAMMAR_RULES},grammar_optional=True,grammar_probable=True,grammar_suppress_uncertain=False)

@pytest.mark.parametrize('key,bad,good',CASES,ids=[x[0] for x in CASES])
def test_rule_detection_and_correction(analyzer,key,bad,good):
 fs=analyzer.check(bad,cfg(key),completed=True)
 assert len(fs)==1,(bad,fs)
 f=fs[0];assert f.rule_id=='grammar.'+key
 assert bad[f.start:f.end]==f.original_text
 assert f.source_reference and GRAMMAR_METADATA[f.rule_id]['source_verified']==('2026-12-13' if key in ('passed','whose','were','affect','lose','supposed') else '2026-12-06')
 if f.corrections:
  fixed=f.corrections[0].apply(bad)
  assert fixed==good
  assert not analyzer.check(fixed,cfg(key),completed=True)
 assert not analyzer.check(good,cfg(key),completed=True)
 assert not analyzer.check(bad,replace(cfg(key),rule_overrides={r.identifier:False for r in GRAMMAR_RULES}))
 assert not analyzer.check('“'+bad+'”',cfg(key),completed=True)

SAFE=[
 'Jeffrey opens the door. He remembers the warning Jill gave him yesterday.',
 'The family are ready. The crew is waiting. None are lost.',
 'They are ready. They prepare themself. They prepare themselves.',
 'Jill prepares themselves for the journey.', # no gender inference
 'Zhyrrax and Vho arrived. The glimmocks is here.',
 'The container feels cold. She feels bad. She runs fast. They work hard.',
 'If she were here, I would wait. I wish he were here.',
 'He watched the guard walk. The bed and breakfast is open.',
 'Give the device to whoever needs it. Jeffrey himself repairs it.',
 'I cannot not respond. Not uncommon. Not impossible.',
 'Their going to the tower was unexpected. Your holding the key is helpful.',
 'The engine was faster then. She plans to read, write, and swim.',
 'She waits an hour. He attends a university. She carries a USB device.',
 'A glirnak. An XQZ. The robot saw her duck. The robot helped her.',
 'Not today. Behind the door. Nothing but darkness.',
 '“Him and me ain’t going,” she said. “Your holding the key.”',
 '“She said, ‘not today,’ and left,” he said.',
 'The containers of old batteries are empty. Each of the robots is ready.',
]
@pytest.mark.parametrize('text',SAFE)
def test_fiction_safeguards(analyzer,text): assert not analyzer.check(text)

def test_lazy_and_cancel():
 class Never:
  def parse(self,text): raise AssertionError('disabled or lexical rule parsed')
 a=GrammarAnalyzer(Never())
 assert not a.check('The machines is running.',CheckConfig(frozenset()))
 assert not a.check('The machines is running.',cancelled=lambda:True)
 assert a.check('She waits a hour.',cfg('article'))

def test_metadata_complete():
 assert {r.identifier for r in GRAMMAR_RULES}=={'grammar.'+x[0] for x in CASES}
 for m in GRAMMAR_METADATA.values():
  for key in ('category','group','name','explanation','conditions','exceptions','obligation','default_enabled','default_severity','confidence_requirements','source_title','source_url','source_section','source_verified','implementation_status','limitations'): assert key in m

def test_dialogue_uncertainty(analyzer):
 c=replace(cfg('agreement'),grammar_dialogue=True,grammar_probable=True,grammar_suppress_uncertain=False)
 fs=analyzer.check('“The machines is running.”',c)
 assert fs and fs[0].classification=='probable'
 assert not analyzer.check('The machines is running.',replace(c,grammar_narration=False))

def test_qt_independent_api():
 import subprocess,sys
 subprocess.run([sys.executable,'-c',"from blue_book_engine import *; import sys; f=check('She has went.',CheckConfig(frozenset({Category.GRAMMAR}))); assert f; assert not any(x.startswith('PySide6') for x in sys.modules)"],check=True)

def test_continued_straight_dialogue_does_not_swallow_narration(analyzer):
 text='The machines is running." The robots is waiting.'
 fs=analyzer.check(text,continuation=True)
 assert len(fs)==1 and fs[0].start>text.index('"')
