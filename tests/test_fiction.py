"""Stage 6 development examples, distinct from evaluation records."""
from dataclasses import replace
import json
import pytest
from blue_book_engine import CheckConfig,Category
from blue_book_engine.catalog import FICTION_RULES
from blue_book_engine.fiction import FictionAnalyzer
from blue_book_engine.editorial import CustomRule,export_rules,preview_import,merge_rules,read_mappings,write_mappings,built_in_profiles,EditorialProfile,DocumentSettings,vocabulary
from blue_book_engine.regions import classify
from blue_book_engine.delimiters import DelimiterState

CASES=[
('dialogue.tag_punctuation','“I understand.” she says.'),
('dialogue.tag_capitalization','“Ready?” She asks.'),
('dialogue.beat_punctuation','“Ready,” she closes the door.'),
('dialogue.beat_capitalization','“Ready?” she opens the door.'),
('dialogue.opening','Jill says, “hello.”'),
('dialogue.resumption','“I thought,” she says, “You were leaving.”'),
('dialogue.tags_after','“Ready,” Jill says.'),
('dialogue.tags_before','Jill says, “Ready.”'),
('dialogue.tags_interrupt','“I thought,” she says, “you were leaving.”'),
('dialogue.repeated_tags','“One,” she says. “Two,” she says. “Three,” she says.'),
('dialogue.beats_before','“Ready,” Jill says.'),
('dialogue.speakers','“Yes,” Jill says. “No,” Jeffrey replies.'),
('style.filter','Jeffrey sees a robot standing beside the door.'),
('style.weasel','Perhaps the signal will return.'),
('style.filler','The robot is very tall.'),
('style.passive','The container is opened by Jeffrey.'),
('style.speech_adverb','“Leave,” she says angrily.'),
('style.action_adverb','She walks slowly.'),
('style.ly_adverb','She walks slowly.'),
('style.stacked_adverbs','She walks very slowly.'),
('style.intensifier','She is really tired.'),
('style.redundant_adverb','They whisper quietly.'),
('style.redundancy','She will return back.'),
('style.duplicate','She opens the the door.'),
('style.repetition','The container opens. A container falls. Another container breaks.'),
('style.phrase_repetition','The metal container opens. The metal container falls.'),
('style.openings','She opens doors. She opens boxes. She opens hatches.'),
('style.weak','Jeffrey begins to walk.'),
('style.length','She opens the door and walks into the silent empty room.'),
('style.fragment','A large metal container beside the door.'),
('style.contractions','They are not leaving.'),
('style.avoid_contractions',"They aren't leaving."),
('style.tense','Jeffrey opens the door and walked inside.'),
('style.emotion','She feels nervous.'),
('style.cliche','The metal is cold as ice.'),
('style.wordiness','She waits in order to see.'),
('style.exclamations','Run!!'),
]
@pytest.fixture(scope='module')
def analyzer():return FictionAnalyzer()
def cfg(rid):
 return CheckConfig(frozenset({Category.DIALOGUE,Category.STYLE}),{r.identifier:r.identifier==rid for r in FICTION_RULES},style_observations=True,style_dialogue=True,max_sentence_words=6,narration_tense='present')
@pytest.mark.parametrize('rid,text',CASES)
def test_each_rule(analyzer,rid,text):
 fs=analyzer.check(text,cfg(rid),completed=True)
 assert any(f.rule_id==rid for f in fs),(rid,fs)
 for f in fs:
  assert text[f.start:f.end]==f.original_text
  if f.corrections:
   fixed=f.corrections[0].apply(text)
   assert fixed!=text
   assert not analyzer.check(fixed,cfg(rid),completed=True)
 assert not analyzer.check(text,replace(cfg(rid),enabled_categories=frozenset()),completed=True)
 assert not analyzer.check('The glirnak waits.',cfg(rid),completed=True)
 assert not analyzer.check(text,cfg(rid),cancelled=lambda:True)

@pytest.mark.parametrize('text',[
 '“Are you ready?” she asks.','“Are you ready?” She reaches for the door.',
 '“Stop!” he shouts.','“I thought you were—”','“Well, I suppose…”',
 '“I thought,” she says, “you were leaving.”','“Ready?” Jill asks.',
 'The word “ready” appears on the screen.', 'He calls the machine “ready”.',
 '“Yes…” she says.', '“Yes...” she says.', '“Him and me ain’t going,” she says.',
 '“She said, ‘not today,’ and left,” he said.',
 '“This is the first paragraph.\n“Here is the last.”',
])
def test_default_fiction_safety(analyzer,text):assert not analyzer.check(text)
@pytest.mark.parametrize('rid,text',[
 ('style.filter','Jill watches the children while their parents work.'),
 ('style.filter','Jeffrey knows the access code.'),('style.filter','The container feels cold.'),
 ('style.filler','She just arrived.'),('style.passive','The door is closed.'),
 ('style.passive','Jill has opened the door.'),('style.passive','Jeffrey is running.'),
 ('style.passive','The container is empty.'),('style.ly_adverb','The friendly lonely robot is lovely.'),
 ('style.duplicate','“Go, go, go!”'),('style.duplicate','He had had enough.'),
 ('style.duplicate','She knows that that machine is broken.'),
 ('style.contractions','“Yes, I am.”'),('style.tense','He remembers the warning Jill gave yesterday.'),
 ('style.tense','If she were here, she would wait.'),
])
def test_exceptions(analyzer,rid,text):assert not analyzer.check(text,cfg(rid),completed=True)

def test_regions_offsets():
 text='😀 Jill says, “She said ‘hello’.” `code` *thought*'
 r=classify(text)
 assert any(x.kind=='nested' for x in r.regions)
 assert r.at(text.index('code')).kind=='nonprose'
 assert r.at(text.index('thought')).kind=='emphasis'
 assert all(0<=x.start<=x.end<=len(text) for x in r.regions)
 assert classify('“Continues.”',DelimiterState('“')).outgoing.quote==''
 assert classify('An unfinished “quote').outgoing.quote=='“'

def test_custom_unicode_and_exceptions():
 r=CustomRule.create('woman',replacement='Fem',inflections=('women',),exceptions=('quotation',))
 a=FictionAnalyzer();c=CheckConfig(custom_rules=(r,))
 fs=a.check('😀 A woman meets women beside a womanly robot.',c)
 assert len(fs)==2 and fs[0].corrections[0].apply('😀 A woman meets women beside a womanly robot.')=='😀 A Fem meets women beside a womanly robot.'
 assert not a.check('The quotation includes woman.',c)
 assert not a.check('“woman,” she says.',c)
 assert not a.check('Woman',replace(c,custom_rules=(replace(r,case_sensitive=True),)))
 assert a.check('“woman,” she says.',replace(c,custom_rules=(replace(r,narration=False,dialogue=True),)))
 assert not a.check('woman',replace(c,custom_rules=(replace(r,enabled=False),)))
 assert vocabulary((r,))==frozenset({'fem'})

def test_portable_rules_profiles(tmp_path):
 r=CustomRule.create('woman',replacement='Fem')
 p=preview_import(export_rules((r,)))
 assert p.new==(r,)
 assert preview_import(export_rules((r,)),(r,)).duplicates==(r,)
 changed=replace(r,replacement='Femina')
 conflict=preview_import(export_rules((changed,)),(r,))
 assert conflict.conflicts==(changed,)
 assert merge_rules((r,),conflict)==(r,)
 assert merge_rules((r,),conflict,'merge')==(changed,)
 assert merge_rules((r,),preview_import(export_rules(())),'replace')==()
 assert preview_import('{"version":1,"rules":[{"bad":true}]}').invalid
 with pytest.raises(ValueError):preview_import('{"version":2,"rules":[]}')
 with pytest.raises(ValueError):read_mappings('word|replacement|extra')
 assert read_mappings(write_mappings({'woman':'Fem','are not':"aren’t"}))=={'woman':'Fem','are not':"aren’t"}
 for profile in built_in_profiles():
  assert EditorialProfile.loads(profile.dumps()).name==profile.name
  assert not profile.duplicate('Copy').built_in
  profile.config()
 store=DocumentSettings(tmp_path/'documents.json');store.set(tmp_path/'novel.txt',{'narration_tense':'present'})
 assert store.get(tmp_path/'novel.txt')['narration_tense']=='present'
 assert not store.get(tmp_path/'moved.txt')

def test_disabled_dictionary_rules_never_parse():
 class Never:
  def parse(self,text):raise AssertionError('Unexpected parsing')
 a=FictionAnalyzer(Never())
 assert a.check('Perhaps she just arrived.',cfg('style.weasel'))
 assert not a.check('Words',CheckConfig(frozenset()))

def test_incremental_document_offsets_and_reuse():
 from blue_book_engine.fiction_document import FictionDocument
 d=FictionDocument(cfg('dialogue.tag_punctuation'))
 text='A silent room.\n“Come.” she whispered.'
 fs=d.update(text);assert len(fs)==1 and fs[0].corrections[0].apply(text)=='A silent room.\n“Come,” she whispered.'
 count=d.index.tokenizations
 d.update(text);assert d.index.tokenizations==count
 d.update('Another room.\n“Come.” she whispered.');assert d.index.tokenizations==count+1
 d.update('A new paragraph.\nAnother room.\n“Come.” she whispered.');assert d.index.tokenizations==count+2
 assert d.statistics()['paragraphs']==3
 assert not d.update(text,cancelled=lambda:True)

@pytest.mark.parametrize('options',[{'filter_words':'not a list'},{'contractions':{'x':None}},{'rule_overrides':{'style.filter':'true'}},{'custom_rules':[{'phrase':'x'}]},{'enabled_categories':['unknown']},{'repetition_count':0}])
def test_invalid_preferences_rejected(options):
 with pytest.raises((ValueError,TypeError)):CheckConfig(**options)

def test_full_profile_categories():
 p=built_in_profiles()[2].duplicate('Copy')
 p=replace(p,options={**p.options,'enabled_categories':['style','dialogue'],'em_dash_spacing':'closed','grammar_dialogue':True})
 loaded=EditorialProfile.loads(p.dumps())
 assert loaded.config().enabled_categories==frozenset({Category.STYLE,Category.DIALOGUE})
 assert loaded.config().em_dash_spacing=='closed'

@pytest.mark.parametrize('text',['“Stop.” She calls a taxi.','“Never.” She answers the phone.','“Wait.” She says nothing.'])
def test_speech_verbs_can_be_independent_actions(analyzer,text):assert not analyzer.check(text)
