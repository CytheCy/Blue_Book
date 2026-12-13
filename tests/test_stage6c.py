"""Original development cases for Stage 6C. Frozen evaluators live separately."""
from dataclasses import replace
import json

import pytest
from PySide6.QtCore import QSettings
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QFileDialog, QDialog

from blue_book.files import LoadedFile
from blue_book.gui.editorial import ConflictInspector, EditorialDialog
from blue_book.settings import Settings
from blue_book_engine import Category, CheckConfig
from blue_book_engine.editorial import CustomRule, DocumentSettings, export_rules
from blue_book_engine.fiction_document import FictionDocument


def repetition():
    return CheckConfig(frozenset({Category.STYLE}),{'style.repetition':True},
                       style_observations=True,repetition_exclude_names=False)


def compare(session,text):
    fresh=FictionDocument(session.config)
    def result(doc):
        return [replace(f,revision=0) for f in doc.update(text)]
    assert result(session)==result(fresh)
    assert session.statistics()==fresh.statistics()


def test_document_edit_equivalence(qtbot,window):
    session=FictionDocument(repetition())
    editor=window.editor
    text='😀 amber amber\namber below the arch.\n“amber amber\n“amber,” she says.\namber.'
    editor.load(LoadedFile(text,()))
    compare(session,text)
    for start,end,insert in [(0,14,''),(6,6,'\n'),(6,7,''),(0,0,'“'),(0,1,''),(-1,-1,' amber')]:
        cursor=editor.textCursor()
        if start<0:cursor.movePosition(QTextCursor.End)
        else:
            cursor.setPosition(start)
            cursor.setPosition(end,QTextCursor.KeepAnchor)
        cursor.insertText(insert)
        compare(session,editor.snapshot())
        editor.undo()
        compare(session,editor.snapshot())
        editor.redo()
        compare(session,editor.snapshot())


def test_thousands_of_disjoint_clusters():
    session=FictionDocument(replace(repetition(),repetition_distance=3))
    text='\n'.join(['amber amber amber.\na b c d e.']*2000)
    assert len(session.update(text))==2000
    compare(session,'😀 prefix.\n'+text)
    assert session.index.regrouped<=1
    compare(session,text.split('\n',1)[1])


def test_conflict_inspector_decisions_and_cancel(window,qtbot,tmp_path,monkeypatch):
    rules=[CustomRule(f'custom.{i}',f'word{i}',replacement='old') for i in range(101)]
    window.settings.save_editorial('editorial/custom',export_rules(rules))
    incoming=[replace(r,replacement='new') for r in rules]
    source=tmp_path/'import.json'
    source.write_text(export_rules(incoming))
    monkeypatch.setattr(QFileDialog,'getOpenFileName',lambda *args:(str(source),''))
    dialog=EditorialDialog(window.settings,window)
    qtbot.addWidget(dialog)
    for accepted in (False,True):
        def decide(inspector):
            inspector.page.setValue(101)
            assert all(v in w.toPlainText() for v,w in zip(('old','new'),inspector.details))
            inspector.choice.setCurrentIndex(1)
            return QDialog.Accepted if accepted else QDialog.Rejected
        monkeypatch.setattr(ConflictInspector,'exec',decide)
        dialog.import_rules()
        assert dialog.rules==rules[:100]+[incoming[-1] if accepted else rules[-1]]


def test_custom_preview_live_trace(window,qtbot):
    rule=CustomRule.create('suddenly',rule_type='repetition',exceptions=('exception',))
    window.settings.save_editorial('editorial/custom',export_rules((rule,)))
    dialog=EditorialDialog(window.settings,window)
    qtbot.addWidget(dialog)
    dialog.sample.setPlainText('Suddenly.\nSuddenly, exception.\nSuddenly!\nSuddenly?')
    dialog.test_sample()
    assert dialog.result.text().count('— counted')==3
    assert '— exempt (exception)' in dialog.result.text()
    assert 'threshold crossed' in dialog.result.text()


@pytest.mark.parametrize('bad', ['[]','{"version":true,"rules":[]}','null','x'*4_000_001,
    '{"version":1,"rules":[{"identifier":"custom.x","phrase":"bad","exceptions":["\\ud800"]}]}'],
    ids=['array','version-type','null','oversize','escaped-surrogate'])
def test_recovery_after_save_and_restart(tmp_path,bad):
    def reopen():return Settings(QSettings(str(tmp_path/'prefs.ini'),QSettings.IniFormat))
    s=reopen()
    s.store.setValue('editorial/custom',bad)
    s.store.setValue('editorial/options','{"max_total_clauses":2,"repetition_distance":false}')
    assert s.engine_config().max_total_clauses==2 and s.recovery_errors
    good=CustomRule.create('amber')
    s.save_editorial('editorial/custom',export_rules((good,)))
    s.store.sync()
    s=reopen()
    assert s.engine_config().custom_rules==(good,)
    assert [s.store.value(k) for k in s.store.allKeys() if k.startswith('recovery/')]==[bad]


def test_interrupted_document_write(tmp_path,monkeypatch):
    store=DocumentSettings(tmp_path/'settings.json')
    store.set('fixture',{'max_total_clauses':2})
    def fail(*args):raise OSError('simulated interrupted rename')
    from pathlib import Path
    monkeypatch.setattr(Path,'replace',fail)
    with pytest.raises(OSError):store.set('fixture',{'max_total_clauses':3})
    assert DocumentSettings(store.path).get('fixture')=={'max_total_clauses':2}


@pytest.mark.parametrize('opener,close',[('“','”'),('"','"')])
def test_continued_dialogue_ends_before_narration(opener,close):
    from blue_book_engine.punctuation import PunctuationAnalyzer
    a=PunctuationAnalyzer()
    cfg=CheckConfig(frozenset({Category.PUNCTUATION}),punctuation_dialogue=False)
    for following,expected in [('Its raining.',1),("It's raining.",0)]:
        text=f'{opener}Its raining.{close} {following}'
        fs=a.check(text,cfg,continuation=opener)
        assert len(fs)==expected
        assert all(f.start>text.index(close,1) for f in fs)


def test_busy_document_replacement_stale_related(qtbot,window):
    from blue_book_engine import to_qt_position
    w=window
    w.settings.store.setValue('editorial/options',json.dumps({'style_observations':True}))
    w.settings.store.setValue('rules/style.repetition',True)
    w.checking.configure()
    original='😀 amber amber.\namber glows.'
    w.editor.load(LoadedFile(original,()))
    def current():
        return next(((b,f) for b,f in w.checking.findings() if f.rule_id=='style.repetition'),None)
    qtbot.waitUntil(lambda:current() is not None)
    block,f=current()
    gen=w.checking.generation
    cursor=w.editor.textCursor()
    cursor.setPosition(0)
    cursor.insertText('Preface.\n')
    w.checking.navigate_related(block,*f.related_locations[-1],gen)
    assert not w.editor.textCursor().hasSelection()
    qtbot.waitUntil(lambda:w.document_analysis.accepted_text==w.editor.snapshot())
    block,f=current()
    w.checking.navigate_related(block,*f.related_locations[-1],w.checking.generation)
    assert w.editor.textCursor().selectionStart()==to_qt_position(w.editor.snapshot(),w.editor.snapshot().rindex('amber'))


@pytest.mark.parametrize('style,spelling',[(True,True),(True,False),(False,True)])
def test_preferred_spelling_category_independence(qtbot,window,style,spelling):
    rule=CustomRule.create('woman',replacement='Xyzzral')
    for c in Category:
        window.settings.set_category(c,c==Category.STYLE and style or c==Category.SPELLING and spelling)
    window.settings.save_editorial('editorial/custom',export_rules((rule,)))
    window.checking.configure()
    window.editor.load(LoadedFile('A woman named Xyzzral.',()))
    from test_fiction_gui import settle
    settle(qtbot,window)
    fs=[f for _,f in window.checking.findings()]
    assert any(f.rule_id==rule.identifier for f in fs)==style
    assert any(f.original_text=='Xyzzral' for f in fs)==(spelling and not style)


@pytest.mark.parametrize('categories',[
    (Category.DIALOGUE,Category.PUNCTUATION,Category.COMMAS),(Category.DIALOGUE,),
    (Category.PUNCTUATION,Category.COMMAS)])
def test_identical_dialogue_edits_have_one_owner(qtbot,window,categories):
    for c in Category:window.settings.set_category(c,c in categories)
    window.checking.configure()
    text='😀 “I understand.” she says.'
    window.editor.load(LoadedFile(text,()))
    from test_fiction_gui import settle
    settle(qtbot,window)
    proposals=[(f,c) for _,f in window.checking.findings() for c in f.corrections
               if c.apply(text)=='😀 “I understand,” she says.']
    assert len(proposals)==1
    assert proposals[0][0].category in categories


@pytest.mark.parametrize('grammar,style',[(True,True),(True,False),(False,True)])
def test_fragment_ownership_by_sentence(qtbot,window,grammar,style):
    for c in Category:
        window.settings.set_category(c,c==Category.GRAMMAR and grammar or c==Category.STYLE and style)
    for rid in ('style.fragment','grammar.fragment'):window.settings.store.setValue('rules/'+rid,True)
    window.settings.store.setValue('grammar/optional',True)
    window.checking.configure()
    window.editor.load(LoadedFile('Because of the storm. A lantern beside the door.\nNothing moves.',()))
    window.editor.moveCursor(QTextCursor.End)
    from test_fiction_gui import settle
    settle(qtbot,window)
    fs=[f for _,f in window.checking.findings() if f.rule_id.endswith('.fragment')]
    assert [f.rule_id for f in fs if f.start==0]==['grammar.fragment' if grammar else 'style.fragment']
    assert any(f.start>0 and f.rule_id=='style.fragment' for f in fs)==style


@pytest.mark.parametrize('duplicate,repeated',[(True,True),(True,False),(False,True)])
def test_distinct_duplicate_edit_and_repetition_observation(qtbot,window,duplicate,repeated):
    for c in Category:window.settings.set_category(c,c==Category.STYLE)
    window.settings.store.setValue('rules/style.duplicate',duplicate)
    window.settings.store.setValue('rules/style.repetition',repeated)
    window.settings.store.setValue('editorial/options','{"style_observations":true}')
    window.checking.configure()
    window.show_statistics()
    text='amber amber amber.'
    window.editor.load(LoadedFile(text,()))
    qtbot.waitUntil(lambda:window.document_analysis.accepted_text==text,timeout=10000)
    fs=[f for _,f in window.checking.findings()]
    assert any(f.rule_id=='style.duplicate' and f.corrections for f in fs)==duplicate
    assert any(f.rule_id=='style.repetition' and f.related_locations and not f.corrections for f in fs)==repeated


def test_superseded_style_work_yields_and_disabling_is_immediate(qtbot,window,monkeypatch):
    from threading import Event
    from blue_book_engine.fiction import FictionAnalyzer
    from test_fiction_gui import settle
    entered=Event()
    release=Event()
    cancelled=Event()
    original=FictionAnalyzer.check
    def gated(analyzer,text,cfg,**kw):
        if text.startswith('Perhaps') and Category.STYLE in cfg.enabled_categories and not entered.is_set():
            entered.set()
            assert release.wait(5)
            if kw['cancelled']():cancelled.set()
        return original(analyzer,text,cfg,**kw)
    monkeypatch.setattr(FictionAnalyzer,'check',gated)
    window.settings.store.setValue('rules/style.weasel',True)
    window.checking.configure()
    window.editor.load(LoadedFile('Perhaps she waited.\nLights.',()))
    qtbot.waitUntil(entered.is_set)
    try:
        window.editor.moveCursor(QTextCursor.End)
        for _ in range(20):window.editor.insertPlainText('x')
        assert len(window.checking.grammar.dirty)<=2
        window.checking.disable_rule('style.weasel')
        window.editor.load(LoadedFile('Perhaps the machines is running.',()))
    finally:release.set()
    settle(qtbot,window)
    assert cancelled.is_set()
    fs=[f for _,f in window.checking.findings()]
    assert not any(f.rule_id=='style.weasel' for f in fs)
    assert any(f.rule_id=='grammar.agreement' for f in fs)


def test_hidden_statistics_skip_snapshot(window,qtbot,monkeypatch):
    stats=window.document_analysis.session.index
    calls=[]
    snapshot=stats.snapshot
    def record(*args):
        calls.append(True)
        return snapshot(*args)
    monkeypatch.setattr(stats,'snapshot',record)
    window.show_statistics()
    qtbot.waitUntil(lambda:bool(calls))
    window.statistics_panel.hide()
    calls.clear()
    window.settings.store.setValue('editorial/options','{"style_observations":true}')
    window.settings.store.setValue('rules/style.repetition',True)
    window.checking.configure()
    text='amber amber amber.'
    window.editor.load(LoadedFile(text,()))
    qtbot.waitUntil(lambda:window.document_analysis.accepted_text==text)
    assert not calls


def test_statistics_only_replacement_releases_repetition_blocks(window, qtbot):
    import weakref

    window.show_statistics()
    window.settings.store.setValue('rules/style.repetition', True)
    window.settings.store.setValue('editorial/options', '{"style_observations":true}')
    window.checking.configure()
    service = window.document_analysis
    text = 'amber amber amber.'
    window.editor.load(LoadedFile(text, ()))
    qtbot.waitUntil(lambda: service.accepted_text == text)
    index = service.session.index
    assert index.candidate_cache
    old = weakref.ref(next(iter(index.blocks.values()))[2])
    window.settings.set_category(Category.STYLE, False)
    window.checking.configure()
    window.editor.load(LoadedFile('Other text.', ()))
    qtbot.waitUntil(lambda: service.accepted_text == 'Other text.')
    assert not index.candidate_cache and old() is None
