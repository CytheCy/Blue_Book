from dataclasses import replace
import json
import pytest
from blue_book_engine import CheckConfig,Category
from blue_book_engine.fiction_document import FictionDocument
from blue_book_engine.editorial import CustomRule,CustomMatcher,export_rules,preview_import,EditorialProfile

def config(**kw):
    return CheckConfig(frozenset({Category.STYLE}),rule_overrides={'style.repetition':True},style_observations=True,repetition_exclude_names=False,**kw)

def test_cross_paragraph_offsets_and_incremental_tokens():
    d=FictionDocument(config());text='😀 Lantern lantern.\nThe lantern burns.'
    fs=d.update(text);f=next(f for f in fs if f.rule_id=='style.repetition')
    assert text[f.start:f.end]=='Lantern'
    assert [text[a:b] for a,b in f.related_locations]==['lantern','lantern']
    count=d.index.tokenizations
    fs=d.update('A preface.\n'+text);f=next(f for f in fs if f.rule_id=='style.repetition')
    assert f.start==len('A preface.\n😀 ')
    assert d.index.tokenizations==count+1
    d.update(text);assert d.index.tokenizations==count+1

def test_repetition_options():
    text='Lantern lantern.\nA lantern.'
    assert not FictionDocument(config(repetition_case_sensitive=True)).update(text)
    assert not FictionDocument(config(repetition_terminology=('lantern',))).update(text)
    assert FictionDocument(config(repetition_window='sentences',repetition_distance=1)).update(text)
    assert not FictionDocument(config(repetition_narration=False)).update(text)

def test_custom_repetition_roundtrip_exceptions():
    r=CustomRule.create('suddenly',rule_type='repetition',max_occurrences=2,window_size=500)
    assert preview_import(export_rules([r])).new==(r,)
    text='Suddenly she stopped.\nShe suddenly ran.\nThen suddenly she waited.'
    fs=FictionDocument(CheckConfig(frozenset({Category.STYLE}),custom_rules=(r,))).update(text)
    assert len(fs)==1 and len(fs[0].related_locations)==2
    assert not FictionDocument(CheckConfig(frozenset({Category.STYLE}),custom_rules=(replace(r,exceptions=('she',)),))).update(text)

@pytest.mark.parametrize('kwargs',[{'window_size':0},{'max_occurrences':True},{'window_unit':'bytes'},{'rule_type':'python'},{'name':'\ud800'}])
def test_rule_validation(kwargs):
    with pytest.raises(ValueError):CustomRule.create('word',**kwargs)

def test_substrings_unicode_and_exceptions():
    r=CustomRule.create('STRASSE',whole_word=False)
    matches=list(CustomMatcher((r,)).matches('😀 Straße.'))
    assert [(a,b) for _,a,b in matches]==[(2,8)]
    assert not list(CustomMatcher((replace(r,exceptions=('Straße',)),)).matches('Straße'))

def test_recover_valid_preferences(tmp_path):
    from PySide6.QtCore import QSettings
    from blue_book.settings import Settings
    s=Settings(QSettings(str(tmp_path/'config.ini'),QSettings.IniFormat))
    s.store.setValue('editorial/options',json.dumps({'max_total_clauses':2,'repetition_count':0,'style_dialogue':True}))
    cfg=s.engine_config();assert cfg.max_total_clauses==2 and cfg.repetition_count==3 and cfg.style_dialogue
    assert s.recovery_errors
    s.store.setValue('editorial/options','{broken');assert s.engine_config().max_total_clauses==8

def test_live_statistics_and_gui_repetition(qtbot,window):
    from blue_book.files import LoadedFile
    w=window
    w.settings.store.setValue('editorial/options',json.dumps({'style_observations':True,'repetition_exclude_names':False}))
    w.settings.store.setValue('rules/style.repetition',True);w.checking.configure()
    w.editor.load(LoadedFile('Lantern lantern.\nA lantern.',()))
    qtbot.waitUntil(lambda:any(f.rule_id=='style.repetition' for _,f in w.checking.findings()),timeout=30000)
    b,f=next((b,f) for b,f in w.checking.findings() if f.rule_id=='style.repetition')
    w.checking.navigate_related(b,*f.related_locations[-1],w.checking.generation)
    assert w.editor.textCursor().selectedText()=='lantern'
    w.show_statistics()
    qtbot.waitUntil(lambda:'words' in w.statistics_panel.result.toPlainText(),timeout=30000)
    assert w.document_analysis.stats_visible
    w.statistics_panel.hide();assert not w.document_analysis.stats_visible

def test_complexity_measures_and_unreliable_parser():
    from blue_book_engine.parser import ParsedParagraph,ParsedToken
    from blue_book_engine.fiction import FictionAnalyzer
    # One root + two nested complements. The subject is included in the root clause.
    ts=(ParsedToken('She',0,3,'PRON','nsubj',1,'PRP',''),ParsedToken('knows',4,9,'VERB','ROOT',1,'VBZ',''),ParsedToken('thinks',10,16,'VERB','ccomp',1,'VBZ',''),ParsedToken('leaves',17,23,'VERB','ccomp',2,'VBZ',''),ParsedToken('.',23,24,'PUNCT','punct',1,'.',''))
    class Parser:
        def parse(self,text):return ParsedParagraph(ts,((0,5),))
    cfg=CheckConfig(frozenset({Category.STYLE}),{'style.length':True},style_observations=True,max_total_clauses=2,max_nesting_depth=1)
    fs=FictionAnalyzer(Parser()).check('She knows thinks leaves.',cfg,completed=True)
    f=next(f for f in fs if f.rule_id=='style.length')
    assert '3 total clauses exceeds 2' in f.explanation and '2 levels' in f.explanation and not f.definite
    ts=tuple(replace(t,head=99) for t in ts)
    assert not FictionAnalyzer(Parser()).check('She knows thinks leaves.',cfg,completed=True)

def test_duplicate_ids_and_invalid_profile():
    r=CustomRule.create('test')
    p=preview_import(export_rules((r,r)))
    assert len(p.new)==1 and p.invalid
    with pytest.raises(ValueError):EditorialProfile.loads('{"version":1,"name":"bad","rules":[],"options":{}}')

def test_repetition_cluster_not_duplicate_storm():
    fs=FictionDocument(config()).update('lantern '*100)
    assert len(fs)==1

def test_cancelled_index_resumes_without_orphan_blocks():
    d=FictionDocument(config());d.update('lantern lantern lantern.\nOld line.')
    counter=[0]
    def cancel():
        counter[0]+=1
        return counter[0]>2
    text='New line.\nlantern lantern lantern.\nLast line.'
    d.update(text,cancelled=cancel)
    d.update(text)
    assert set(d.index.blocks)=={i for i,_ in d.blocks}
    assert d.statistics()['words']==len(text.replace('.','').split())

def test_custom_match_category_independence_and_disable(qtbot,window):
    from blue_book.files import LoadedFile
    from blue_book_engine.fiction import FictionAnalyzer
    w=window;r=CustomRule.create('lantern',replacement='lamp')
    for c in Category:w.settings.set_category(c,c==Category.STYLE)
    w.settings.store.setValue('editorial/custom',export_rules((r,)));w.checking.configure()
    w.editor.load(LoadedFile('The lantern shines.',()))
    qtbot.waitUntil(lambda:any(f.rule_id==r.identifier for _,f in w.checking.findings()),timeout=30000)
    w.settings.store.setValue('rules/'+r.identifier,False);w.checking.configure()
    assert not w.checking.grammar.enabled
    assert not any(f.rule_id==r.identifier for _,f in w.checking.findings())
    a=FictionAnalyzer();cfg=CheckConfig(frozenset({Category.STYLE}),{r.identifier:False},custom_rules=(r,))
    assert not a.check('The lantern shines.',cfg)
    assert not a._matcher.literal_index.next[0]

@pytest.mark.parametrize('text',['Turn toward the gate.','Walk across the bridge.','Put the key on the table.','Look beneath the stairs.'])
def test_full_sentence_preference_preserves_imperatives(text):
    from blue_book_engine.fiction import FictionAnalyzer
    cfg=CheckConfig(frozenset({Category.STYLE}),{'style.fragment':True})
    assert not FictionAnalyzer().check(text,cfg,completed=True)

def test_statistics_counts_phrase_and_custom_repetition():
    from blue_book_engine import Finding
    from blue_book_engine.statistics import DocumentIndex
    index=DocumentIndex();index.update(1,'The cold river runs.')
    fs=(Finding('style.phrase_repetition',0,3,'Repeated phrase',category=Category.STYLE),Finding('custom.repeat',4,8,'Repeated word',category=Category.STYLE,related_locations=((9,13),)))
    assert index.snapshot(fs)['repetition_findings']==2
