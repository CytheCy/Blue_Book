import pytest
from PySide6.QtCore import QSettings
from PySide6.QtGui import QTextCursor
from blue_book_engine import Category
from blue_book.settings import Settings
from blue_book.files import LoadedFile
from test_comma_gui import settle,load

def marks(w): return [(b,f) for b,f in w.checking.findings() if f.category==Category.PUNCTUATION]

def test_activation_persistence_ignore_undo(qtbot,window):
 w=window;c=w.checking
 w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
 load(qtbot,w,'😀 Its raining.')
 b,f=marks(w)[0]
 assert f.original_text=='Its' and not w.editor.document().isModified()
 data=b.userData();assert any(x[2] is f for x in data.ranges)
 cursor=c.anchor(b,f);generation=c.generation
 c.correct(cursor,f,f.corrections[0],generation);settle(qtbot,w)
 assert w.editor.snapshot()=="😀 It's raining."
 w.editor.undo();settle(qtbot,w);assert marks(w)
 c.correct(cursor,f,f.corrections[0],generation)
 assert w.editor.snapshot()=='😀 Its raining.'
 w.editor.redo();settle(qtbot,w);assert not marks(w)
 load(qtbot,w,'Its snowing.')
 b,f=marks(w)[0];c.ignore(c.anchor(b,f),f);settle(qtbot,w);assert not marks(w)
 load(qtbot,w,'Its raining.')
 box=w.sidebar.punctuation_rules['punctuation.its_contraction']
 box.setChecked(False);settle(qtbot,w);assert not marks(w)
 assert not Settings(QSettings(w.settings.store.fileName(),QSettings.IniFormat)).engine_config().rule_overrides[f.rule_id]
 w.sidebar.controls[Category.PUNCTUATION].switch.setChecked(False)
 w.sidebar.controls[Category.PUNCTUATION].switch.setChecked(True)
 assert not box.isChecked()
 box.setChecked(True);settle(qtbot,w);assert marks(w)

def test_popup_overlap_source_disable(qtbot,window):
 w=window
 w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
 load(qtbot,w,'“Wait”, she said.')
 b,f=marks(w)[0]
 menu=w.checking.show_finding(b,f)
 qtbot.waitUntil(lambda:w.checking.popup is None or any(a.text().startswith('Apply:') for a in menu.actions()))
 if w.checking.popup is None: pytest.skip('KWin rejected popup without physical input serial')
 assert f.source_reference and f.source_reference not in [a.text() for a in menu.actions()]
 next(a for a in menu.actions() if a.text()=='Disable This Rule').trigger()
 menu.close();settle(qtbot,w);assert not marks(w)

def test_settings_and_lazy_worker(qtbot,window):
 w=window
 w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
 w.sidebar.controls[Category.SPELLING].switch.setChecked(False)
 w.sidebar.controls[Category.COMMAS].switch.setChecked(False)
 load(qtbot,w,'Its raining.')
 assert marks(w)
 assert w.checking.grammar.comma_analyzer.parser.executor is None
 w.sidebar.punctuation_options['narration'].setChecked(False);settle(qtbot,w);assert not marks(w)
 w.sidebar.punctuation_options['dialogue'].setChecked(True)
 load(qtbot,w,'“Its snowing.”');assert marks(w)
 w.sidebar.punctuation_options['dialogue'].setChecked(False);settle(qtbot,w);assert not marks(w)
 w.sidebar.controls[Category.PUNCTUATION].switch.setChecked(False)
 w.sidebar.controls[Category.DIALOGUE].switch.setChecked(False)
 w.sidebar.controls[Category.STYLE].switch.setChecked(False)
 jobs=w.checking.grammar.jobs_started
 w.editor.insertPlainText('more');qtbot.wait(450)
 assert w.checking.grammar.jobs_started==jobs

def test_boundary_state_propagation_and_paste(qtbot,window):
 w=window
 w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
 w.sidebar.controls[Category.COMMAS].switch.setChecked(False)
 w.sidebar.controls[Category.SPELLING].switch.setChecked(False)
 load(qtbot,w,'“I waited.\n“I waited longer.”\nThe door (\nstill warm) opened.')
 assert not marks(w)
 from blue_book_engine.delimiters import DelimiterState
 assert not w.editor.document().findBlockByNumber(1).userData().punctuation_state.quote
 assert w.editor.document().findBlockByNumber(2).userData().punctuation_state.brackets==('(',)
 assert w.editor.document().findBlockByNumber(3).userData().punctuation_state==DelimiterState()
 before=w.checking.grammar.blocks_analyzed
 w.editor.moveCursor(QTextCursor.Start);w.editor.insertPlainText('x')
 settle(qtbot,w)
 assert w.checking.grammar.blocks_analyzed-before<=2
 w.editor.load(LoadedFile('“A voice.\n'*1000+'“The end.”',()))
 settle(qtbot,w)
 assert not marks(w)
 w.editor.document().setModified(False)

def test_missing_marker_multiedit_and_conventions(qtbot,window):
 w=window
 w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
 w.sidebar.punctuation_rules['punctuation.semicolon_transition'].setChecked(True)
 w.sidebar.punctuation_options['optional'].setChecked(True)
 load(qtbot,w,'😀 The motor stops; however the lights remain on.')
 b,f=next((b,f) for b,f in marks(w) if f.rule_id=='punctuation.semicolon_transition')
 assert f.start==f.end and f.display_start<f.display_end
 w.checking.correct(w.checking.anchor(b,f),f,f.corrections[0],w.checking.generation)
 settle(qtbot,w)
 assert 'however, the' in w.editor.snapshot()
 w.editor.undo();settle(qtbot,w);assert 'however the' in w.editor.snapshot()
 from PySide6.QtWidgets import QComboBox
 combo=next(c for c in w.sidebar.controls[Category.PUNCTUATION].findChildren(QComboBox) if c.findData('spaced')>=0)
 combo.setCurrentIndex(combo.findData('spaced'))
 w.sidebar.punctuation_rules['punctuation.dash_spacing'].setChecked(True)
 load(qtbot,w,'She waits—silently.')
 assert any(f.rule_id=='punctuation.dash_spacing' for b,f in marks(w))
 assert Settings(QSettings(w.settings.store.fileName(),QSettings.IniFormat)).engine_config().em_dash_spacing=='spaced'

def test_finalized_quote_and_statement(qtbot,window):
 w=window
 w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
 w.sidebar.punctuation_rules['punctuation.quote_unmatched'].setChecked(True)
 w.sidebar.punctuation_rules['punctuation.missing_period'].setChecked(True)
 w.sidebar.punctuation_options['optional'].setChecked(True)
 w.editor.load(LoadedFile('“I waited.\nThe guard opens the heavy door\nThe lamps burn.',()))
 w.editor.moveCursor(QTextCursor.End);settle(qtbot,w)
 assert any(f.rule_id=='punctuation.quote_unmatched' for b,f in marks(w))
 # A continued quotation keeps later paragraphs in dialogue; use separate finalized narration.
 w.editor.load(LoadedFile('The guard opens the heavy door\nThe lamps burn.',()))
 w.editor.moveCursor(QTextCursor.End);settle(qtbot,w)
 assert any(f.rule_id=='punctuation.missing_period' for b,f in marks(w))
 w.editor.moveCursor(QTextCursor.Start);settle(qtbot,w)
 assert any(f.rule_id=='punctuation.missing_period' for b,f in marks(w))
 w.editor.insertPlainText('Today ');settle(qtbot,w)
 assert not any(f.rule_id=='punctuation.missing_period' for b,f in marks(w))
 w.editor.moveCursor(QTextCursor.End);settle(qtbot,w)
 assert any(f.rule_id=='punctuation.missing_period' for b,f in marks(w))

def test_spelling_coordination(qtbot,window):
 w=window
 w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
 load(qtbot,w,"The room is your's.")
 assert any(f.rule_id=='punctuation.pronoun_possessive' for b,f in marks(w))
 assert not any(f.category==Category.SPELLING and f.original_text=="your's" for b,f in w.checking.findings())
 w.sidebar.controls[Category.PUNCTUATION].switch.setChecked(False)
 settle(qtbot,w)
 assert any(f.category==Category.SPELLING and f.original_text=="your's" for b,f in w.checking.findings())

def test_bulk_rule_controls_preserve_category_choices(qtbot,window):
 from blue_book_engine.catalog import PUNCTUATION_RULES
 w=window
 w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
 w.sidebar._punctuation_all(w.settings,False)
 assert not any(box.isChecked() for box in w.sidebar.punctuation_rules.values())
 w.sidebar._punctuation_all(w.settings,True)
 assert all(box.isChecked() for box in w.sidebar.punctuation_rules.values())
 assert all(group.isChecked() for group in w.sidebar.punctuation_groups.values())
 assert all(box.isChecked() for box in w.sidebar.punctuation_options.values())
 w.sidebar._punctuation_all(w.settings,None)
 assert all(w.sidebar.punctuation_rules[r.identifier].isChecked()==r.enabled for r in PUNCTUATION_RULES)
 assert all(w.settings.engine_config().rule_overrides[r.identifier]==r.enabled for r in PUNCTUATION_RULES)
 settle(qtbot,w)

def test_downstream_quote_propagation_is_batched(qtbot,window):
 w=window
 w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
 w.sidebar.controls[Category.COMMAS].switch.setChecked(False)
 w.sidebar.controls[Category.SPELLING].switch.setChecked(False)
 load(qtbot,w,'“An open passage.\n'+'The guard waits.\n'*128+'The guard sleeps.')
 before=w.checking.grammar.jobs_started
 w.editor.moveCursor(QTextCursor.Start)
 cursor=w.editor.textCursor();cursor.deleteChar()
 settle(qtbot,w)
 assert w.checking.grammar.jobs_started-before<=6
 assert not w.editor.document().lastBlock().userData().punctuation_state.quote
