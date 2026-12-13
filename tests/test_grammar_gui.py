from PySide6.QtCore import QSettings
from PySide6.QtGui import QTextCharFormat
from blue_book_engine import Category, Correction,TextEdit
from blue_book.settings import Settings
from test_comma_gui import settle,load

def marks(w): return [(b,f) for b,f in w.checking.findings() if f.category==Category.GRAMMAR]

def test_grammar_controls_correction_stale_undo(qtbot,window):
 w=window;c=w.checking
 load(qtbot,w,'😀 The machines is running.')
 b,f=marks(w)[0]
 assert f.original_text=='is' and f.display_end-f.display_start==2
 assert any(r.format.underlineStyle()==QTextCharFormat.DashUnderline for r in b.layout().formats())
 assert not w.editor.document().isModified()
 anchor=c.anchor(b,f);generation=c.generation
 c.correct(anchor,f,f.corrections[0],generation);settle(qtbot,w)
 assert w.editor.snapshot()=='😀 The machines are running.' and not marks(w)
 w.editor.undo();settle(qtbot,w);assert marks(w)
 c.correct(anchor,f,f.corrections[0],generation);assert w.editor.snapshot()=='😀 The machines is running.'
 w.editor.redo();settle(qtbot,w);assert not marks(w)
 load(qtbot,w,'The machines is running.')
 b,f=marks(w)[0];c.ignore(c.anchor(b,f),f);settle(qtbot,w);assert not marks(w)
 box=w.sidebar.grammar_rules['grammar.agreement'];box.setChecked(False);settle(qtbot,w)
 load(qtbot,w,'The robots is running.');assert not marks(w)
 w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
 w.sidebar.controls[Category.GRAMMAR].switch.setChecked(True)
 assert not box.isChecked()
 assert not Settings(QSettings(w.settings.store.fileName(),QSettings.IniFormat)).engine_config().rule_overrides['grammar.agreement']
 box.setChecked(True);settle(qtbot,w);assert marks(w)

def test_grammar_options_and_explanation_only(qtbot,window):
 w=window
 load(qtbot,w,'“The machines is running.”');assert not marks(w)
 w.sidebar.grammar_options['dialogue'].setChecked(True)
 w.sidebar.grammar_options['probable'].setChecked(True)
 w.sidebar.grammar_options['suppress_uncertain'].setChecked(False)
 settle(qtbot,w);assert marks(w)[0][1].classification=='probable'
 w.sidebar.grammar_options['narration'].setChecked(False)
 load(qtbot,w,'The machines is running.');assert not marks(w)
 w.sidebar.grammar_options['narration'].setChecked(True)
 w.sidebar.grammar_rules['grammar.parallel'].setChecked(True)
 w.sidebar.grammar_options['optional'].setChecked(True)
 load(qtbot,w,'She enjoys reading, writing, and to swim.')
 b,f=next((b,f) for b,f in marks(w) if f.rule_id=='grammar.parallel')
 assert not f.corrections
 menu=w.checking.show_finding(b,f)
 assert any('Rule 5' in a.text() for a in menu.actions())
 menu.close()
 w.sidebar.tense_combo.setCurrentIndex(w.sidebar.tense_combo.findData('present'))
 assert w.settings.engine_config().narration_tense=='present'
 load(qtbot,w,'Jeffrey opens the door. He remembers the warning Jill gave him yesterday.')
 assert not marks(w)

def test_grammar_multiedit_and_overlap(qtbot,window):
 w=window
 load(qtbot,w,'The door opens she enters.')
 b,f=next((b,f) for b,f in marks(w) if f.rule_id=='grammar.fused')
 assert len(f.corrections)==2 and len(f.corrections[1].edits)==2
 w.checking.correct(w.checking.anchor(b,f),f,f.corrections[1],w.checking.generation)
 settle(qtbot,w);assert w.editor.snapshot()=='The door opens. She enters.'
 w.editor.undo();settle(qtbot,w);assert marks(w)
 # Same-word distinct overlaps remain reachable, with no text mutation by decorations.
 load(qtbot,w,'The machines, is running.')
 assert any(f.category==Category.COMMAS for b,f in w.checking.findings())
 assert marks(w)

def test_all_disabled_no_jobs(qtbot,window):
 w=window
 for category in (Category.COMMAS,Category.PUNCTUATION,Category.GRAMMAR,Category.DIALOGUE,Category.STYLE):
  w.sidebar.controls[category].switch.setChecked(False)
 settle(qtbot,w);jobs=w.checking.grammar.jobs_started
 w.editor.insertPlainText('The machines is running.');qtbot.wait(500)
 assert w.checking.grammar.jobs_started==jobs
