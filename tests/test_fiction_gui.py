import json
from dataclasses import replace
from PySide6.QtCore import QSettings, Qt
from PySide6.QtGui import QColor, QTextCursor
from blue_book_engine import Category,CheckConfig
from blue_book_engine.editorial import built_in_profiles,CustomRule,export_rules
from blue_book_engine.statistics import DocumentIndex,document_statistics
from blue_book.settings import Settings
from blue_book.files import LoadedFile
from blue_book.gui.editorial import EditorialDialog,StatisticsDialog

def settle(qtbot,w):
 qtbot.waitUntil(lambda:all(not c.active and not c.dirty and not c.timer.isActive() for c in (w.checking,w.checking.grammar)),timeout=30000)
def load(qtbot,w,text):w.editor.load(LoadedFile(text,()));settle(qtbot,w)
def marks(w):return [(b,f) for b,f in w.checking.findings() if f.category in (Category.DIALOGUE,Category.STYLE)]

def test_click_keeps_fragment_until_edited(qtbot, window):
    w = window
    w.sidebar.style_rules['style.fragment'].setChecked(True)
    w.sidebar.punctuation_rules['punctuation.missing_period'].setChecked(True)
    w.sidebar.punctuation_options['optional'].setChecked(True)
    text = 'We arrived.\nWe left. My as look like us. We stayed.\n\nWe slept.'
    load(qtbot, w, text)

    def fragments():
        return [(b, f) for b, f in marks(w) if f.rule_id == 'style.fragment']

    [(block, finding)] = fragments()
    assert finding.original_text == 'My as look like us.'
    count = len(list(w.checking.findings()))
    cursor = w.checking.anchor(block, finding)
    point = QTextCursor(cursor)
    point.setPosition(cursor.selectionStart() + 3)
    qtbot.mouseClick(w.editor.viewport(), Qt.LeftButton, pos=w.editor.cursorRect(point).center())
    assert w.editor.textCursor().block() == block
    settle(qtbot, w)
    if w.checking.popup:
        w.checking.popup.close()
    assert fragments() == [(block, finding)]
    assert len(list(w.checking.findings())) == count
    assert list(w.editor.style_underline_segments(preference=True))
    assert not w.editor.document().isModified()

    cursor.insertText('We came back.')
    w.editor.moveCursor(QTextCursor.End)
    settle(qtbot, w)
    assert not fragments()

def test_style_dots_have_visible_thickness(qtbot,window):
 w=window;w.sidebar.style_rules['style.filler'].setChecked(True)
 load(qtbot,w,'The robot is very tall.')
 assert any(f.rule_id=='style.filler' for _,f in w.checking.grammar.findings())
 first,last=next(iter(w.editor.style_underline_segments()))
 image=w.editor.viewport().grab().toImage()
 yellow=QColor('#e8c57c' if w.editor.palette().base().color().lightness()<128 else '#805600')
 scale=image.devicePixelRatio()
 y=round(first.y()*scale)
 def matches(x,row):
  color=image.pixelColor(x,row)
  return all(abs(a-b)<35 for a,b in zip(color.getRgb()[:3],yellow.getRgb()[:3]))
 assert any(sum(matches(x,row) for row in range(max(0,y-4),min(image.height(),y+5)))>=2
            for x in range(max(0,round(first.x()*scale)),min(image.width(),round(last.x()*scale))))

def test_dialogue_style_correction_safety(qtbot,window):
 w=window;load(qtbot,w,'😀 “I understand.” she says.')
 b,f=next((b,f) for b,f in marks(w) if f.rule_id=='dialogue.tag_punctuation')
 generation=w.checking.generation
 w.checking.correct(w.checking.anchor(b,f),f,f.corrections[0],generation);settle(qtbot,w)
 assert w.editor.snapshot()=='😀 “I understand,” she says.'
 w.editor.undo();settle(qtbot,w);assert w.editor.snapshot()=='😀 “I understand.” she says.'
 w.editor.redo();settle(qtbot,w);assert not marks(w)
 w.sidebar.controls[Category.DIALOGUE].switch.setChecked(False)
 load(qtbot,w,'“Ready?” She asks.');assert not marks(w)
 w.sidebar.controls[Category.DIALOGUE].switch.setChecked(True);settle(qtbot,w);assert marks(w)
 w.sidebar.dialogue_rules['dialogue.tag_capitalization'].setChecked(False);settle(qtbot,w);assert not marks(w)
 assert not w.settings.engine_config().rule_overrides['dialogue.tag_capitalization']

def test_custom_gui_and_profiles(qtbot,window):
 w=window;dialog=EditorialDialog(w.settings,w);qtbot.addWidget(dialog)
 dialog.new();assert len(dialog.rules)==1
 r=replace(dialog.rules[0],phrase='woman',replacement='Fem',name='Vocabulary')
 # Use proper serialized JSON for editable definitions.
 dialog.definition.setPlainText(json.dumps(json.loads(export_rules([r]))['rules'][0]));dialog.save()
 assert w.settings.engine_config().custom_rules[0].replacement=='Fem'
 dialog.list.setCurrentRow(0);dialog.duplicate();assert len(dialog.rules)==2
 dialog.list.setCurrentRow(1);dialog.delete();assert len(dialog.rules)==1
 dialog.sample.setPlainText('The woman enters.');dialog.test_sample();assert 'woman' in dialog.result.text()
 w.settings.apply_profile(built_in_profiles()[2]);w.checking.configure()
 load(qtbot,w,'The woman enters. A Fem waits.')
 assert any(f.rule_id=='custom.author.woman' for _,f in marks(w))
 assert not any(f.original_text=='Fem' and f.category==Category.SPELLING for _,f in w.checking.findings())
 assert w.settings.engine_config().narration_tense=='present'
 reloaded=Settings(QSettings(w.settings.store.fileName(),QSettings.IniFormat))
 assert reloaded.engine_config().custom_rules==w.settings.engine_config().custom_rules
 w.settings.apply_profile(built_in_profiles()[0]);w.checking.configure();settle(qtbot,w)
 assert not any(f.rule_id.startswith('custom.') for _,f in marks(w))

def test_statistics_index_updates():
 index=DocumentIndex();index.update('a','The robot waits.');index.update('b','“Ready?” she asks.')
 assert index.snapshot()['words']==6
 count=index.tokenizations;index.update('b','“Ready?” she asks.');assert index.tokenizations==count
 index.update('a','The robot moves.');assert index.word_counts['waits']==0
 index.remove('b');assert index.snapshot()['paragraphs']==1
 assert document_statistics('“Hello,” she says.')['dialogue_percentage_estimate']>0

def test_migration_and_document_settings(tmp_path):
 store=QSettings(str(tmp_path/'settings.ini'),QSettings.IniFormat);s=Settings(store)
 store.setValue('rules/grammar.agreement',False);store.setValue('grammar/narration_tense','past')
 assert not s.engine_config().rule_overrides['grammar.agreement']
 assert s.engine_config().custom_rules==()
 path=tmp_path/'story.txt';s.document_path=path
 store.setValue('documents/'+str(path.resolve()),json.dumps({'narration_tense':'present','max_sentence_words':25}))
 assert s.engine_config().max_sentence_words==25
 s.document_path=tmp_path/'renamed.txt';assert s.engine_config().narration_tense=='past'

def test_import_export_preview_and_conflicts(qtbot,window,tmp_path,monkeypatch):
 from PySide6.QtWidgets import QFileDialog,QInputDialog
 dialog=EditorialDialog(window.settings,window);qtbot.addWidget(dialog)
 original=CustomRule('custom.test.import','woman',replacement='Fem')
 source=tmp_path/'rules.json';source.write_text(export_rules((original,)))
 monkeypatch.setattr(QFileDialog,'getOpenFileName',lambda *a,**k:(str(source),''))
 monkeypatch.setattr(QInputDialog,'getItem',lambda *a,**k:('merge',True))
 dialog.import_rules();assert dialog.rules==[original]
 source.write_text(export_rules((replace(original,replacement='Femina'),)))
 monkeypatch.setattr(QInputDialog,'getItem',lambda *a,**k:('skip',True))
 dialog.import_rules();assert dialog.rules[0].replacement=='Fem'
 source.write_text('{"version":1,"rules":[{"bad":true}]}')
 dialog.import_rules();assert dialog.rules==[original]
 destination=tmp_path/'export.json'
 monkeypatch.setattr(QFileDialog,'getSaveFileName',lambda *a,**k:(str(destination),''))
 dialog.export_rules();assert json.loads(destination.read_text())['rules'][0]['phrase']=='woman'

def test_profile_preserves_all_configuration_fields(tmp_path):
 from blue_book_engine.editorial import EditorialProfile
 settings=Settings(QSettings(str(tmp_path/'settings.ini'),QSettings.IniFormat))
 profile=EditorialProfile('Local',{'style.filter':True},{'enabled_categories':['style'],'grammar_dialogue':True,'em_dash_spacing':'closed','dialogue_policy':'conservative'})
 settings.apply_profile(profile);cfg=settings.engine_config()
 assert cfg.enabled_categories==frozenset({Category.STYLE})
 assert cfg.grammar_dialogue and cfg.em_dash_spacing=='closed' and cfg.dialogue_policy=='conservative'
