import pytest
from PySide6.QtGui import QTextCursor
from PySide6.QtCore import QSettings
from blue_book.files import LoadedFile
from blue_book_engine import Category, Correction
from blue_book.settings import Settings

def settle(qtbot,w):
    qtbot.waitUntil(lambda: all(not c.active and not c.dirty and not c.timer.isActive()
        for c in (w.checking,w.checking.grammar)),timeout=30000)

def load(qtbot,w,text):
    w.editor.load(LoadedFile(text,()))
    settle(qtbot,w)

def comma(w):
    return [(b,f) for b,f in w.checking.findings() if f.category==Category.COMMAS]

def test_semicolon_replacement_and_pair_cleanup(qtbot, window):
    checking = window.checking
    prefix = "😀 I waited. I tried; I failed. Although I tried, I failed. "
    for clause, rule, extra, fixed in (
        ("Although I tried; I failed.", "commas.intro_clause", ";", "Although I tried, I failed."),
        ("Although I tried,; I failed.", "punctuation.comma_semicolon", ";", "Although I tried, I failed."),
        ("I tried,; I failed.", "punctuation.comma_semicolon", ",", "I tried; I failed."),
    ):
        text = prefix + clause
        load(qtbot, window, text)
        (block, finding), = [(b, f) for b, f in checking.findings()
                             if f.category in (Category.COMMAS, Category.PUNCTUATION)]
        assert finding.rule_id == rule
        cursor = checking.anchor(block, finding)
        assert cursor.selectedText() == extra
        correction, = finding.corrections
        checking.correct(cursor, finding, correction, checking.generation)
        settle(qtbot, window)
        assert window.editor.snapshot() == prefix + fixed
        assert not any(f.category in (Category.COMMAS, Category.PUNCTUATION) for _, f in checking.findings())
        window.editor.undo()
        settle(qtbot, window)
        assert window.editor.snapshot() == text

def test_marker_multiedit_undo_stale_ignore(qtbot,window):
    w=window;c=w.checking
    w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
    load(qtbot,w,"😀 On April 9 2181 the bells rang.")
    b,f=comma(w)[0]
    assert f.start==f.end and f.display_start<f.display_end
    assert not w.editor.document().isModified()
    assert not w.editor.document().isUndoAvailable()
    cursor=c.anchor(b,f);gen=c.generation
    c.correct(cursor,f,f.corrections[0],gen)
    settle(qtbot,w)
    assert w.editor.snapshot()=="😀 On April 9, 2181, the bells rang."
    w.editor.undo();settle(qtbot,w)
    assert w.editor.snapshot()=="😀 On April 9 2181 the bells rang."
    c.correct(cursor,f,f.corrections[0],gen)
    assert w.editor.snapshot()=="😀 On April 9 2181 the bells rang."
    w.editor.redo();settle(qtbot,w)
    assert not comma(w)
    load(qtbot,w,"Yes I agree.")
    b,f=comma(w)[0]
    c.ignore(c.anchor(b,f),f);settle(qtbot,w)
    assert not comma(w)

def test_rules_persist_disable_category(qtbot,window):
    w=window
    w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
    load(qtbot,w,"Yes I agree.")
    box=w.sidebar.comma_rules["commas.response"]
    box.setChecked(False);settle(qtbot,w);assert not comma(w)
    assert not Settings(QSettings(w.settings.store.fileName(),QSettings.IniFormat)).engine_config().rule_overrides["commas.response"]
    w.sidebar.controls[Category.COMMAS].switch.setChecked(False)
    w.sidebar.controls[Category.COMMAS].switch.setChecked(True)
    assert not box.isChecked()
    box.setChecked(True);settle(qtbot,w);assert comma(w)
    w.sidebar.controls[Category.COMMAS].switch.setChecked(False)
    assert not comma(w)
    w.sidebar.controls[Category.COMMAS].switch.setChecked(True)
    settle(qtbot,w);assert comma(w)

def test_removal_and_parser_failure(qtbot,window):
    w=window
    w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
    w.sidebar.comma_rules["commas.subject"].setChecked(True)
    load(qtbot,w,"The robot, stops beside the hatch.")
    b,f=next((b,f) for b,f in comma(w) if f.rule_id=="commas.subject")
    w.checking.correct(w.checking.anchor(b,f),f,f.corrections[0],w.checking.generation)
    settle(qtbot,w)
    assert w.editor.snapshot()=="The robot stops beside the hatch."
    g=w.checking.grammar
    from blue_book_engine.commas import CommaAnalyzer
    from blue_book_engine.parser import SpacyParser
    g.comma_analyzer.parser.close()
    g.comma_analyzer=CommaAnalyzer(SpacyParser("missing_blue_book_model"))
    errors=[];g.error.connect(errors.append)
    load(qtbot,w,"The quiet ship returned.")
    assert errors and "parser unavailable" in errors[0]
    # Spelling still operates after a grammar failure.
    load(qtbot,w,"mispelled")
    assert any(f.category==Category.SPELLING for _,f in w.checking.findings())

def test_overlap_popup_metadata(qtbot,window):
    w=window
    w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
    load(qtbot,w,"Yes I agree.")
    b,f=comma(w)[0]
    menu=w.checking.show_finding(b,f)
    qtbot.waitUntil(lambda:w.checking.popup is None or any(isinstance(a.text(),str) and a.text().startswith("Apply:") for a in menu.actions()),timeout=10000)
    if w.checking.popup is None:
        pytest.skip("KWin rejected programmatic popup without native input serial")
    assert f.source_reference and f.source_reference not in [a.text() for a in menu.actions()]
    assert any(a.text()=="Disable This Rule" for a in menu.actions())
    next(a for a in menu.actions() if a.text()=="Disable This Rule").trigger()
    menu.close();settle(qtbot,w)
    assert not comma(w)

def test_rapid_change_cancellation_and_shutdown(qtbot,window):
    w=window;g=w.checking.grammar
    w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
    w.editor.load(LoadedFile("When the lights fail we light candles.\n"*500,()))
    qtbot.waitUntil(lambda:g.active is not None)
    w.editor.load(LoadedFile("No stars.",()))
    settle(qtbot,w)
    assert not comma(w)
    before=g.blocks_analyzed
    w.editor.moveCursor(QTextCursor.End)
    for _ in range(20):
        w.editor.insertPlainText("x")
        w.editor.textCursor().deletePreviousChar()
    settle(qtbot,w)
    assert g.blocks_analyzed-before==1
    w.sidebar.controls[Category.COMMAS].switch.setChecked(False)
    w.sidebar.controls[Category.PUNCTUATION].switch.setChecked(False)
    w.sidebar.controls[Category.DIALOGUE].switch.setChecked(False)
    w.sidebar.controls[Category.STYLE].switch.setChecked(False)
    jobs=g.jobs_started
    w.editor.insertPlainText(" hello");qtbot.wait(500)
    assert g.jobs_started==jobs
    w.checking.shutdown()
    assert g.pool.activeThreadCount()==0

def test_actual_overlap_and_unicode_decoration(qtbot,window):
    from blue_book_engine import Finding,TextEdit
    from blue_book.gui.checking import BlockData
    from PySide6.QtGui import QTextCharFormat
    w=window
    w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
    load(qtbot,w,"mispelled")
    b,spelling=next(w.checking.findings())
    synthetic=Finding("commas.response",4,4,"Original overlap example.",
        category=Category.COMMAS,rule_name="Insertion",original_text="",
        display_start=3,display_end=5)
    data=b.userData()
    data.findings.append(synthetic)
    data.ranges.append((3,5,synthetic))
    w.checking.highlighter.rehighlightBlock(b)
    assert any(r.format.fontOverline() and
        r.format.underlineStyle()==QTextCharFormat.SpellCheckUnderline for r in b.layout().formats())
    assert len(list(w.checking.findings()))==2
    menu=w.checking.show_finding(b,spelling)
    if w.checking.popup:
        assert any(a.text().startswith("Also:") for a in menu.actions())
        menu.close()

def test_only_lexical_rules_never_initialize_parser(qtbot,window):
    from blue_book_engine.catalog import COMMA_RULES
    from blue_book_engine.commas import PARSED
    w=window
    w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
    for r in COMMA_RULES:
        if r.identifier.split(".")[1] in PARSED:
            w.sidebar.comma_rules[r.identifier].setChecked(False)
    load(qtbot,w,'“We have arrived” she said.')
    assert comma(w)
    assert w.checking.grammar.comma_analyzer.parser.nlp is None
    w.sidebar.comma_options["dialogue"].setChecked(False)
    settle(qtbot,w)
    assert not comma(w)

def test_reported_lighthouse_passage_default_configuration(qtbot,window):
    from pathlib import Path
    text=Path("tests/corpus/lighthouse-regression.txt").read_text()
    load(qtbot,window,text)
    findings=comma(window)
    assert len(findings)>=7
    for excerpt in ("keeper, trudged", "Arthur, adjusted", "storm, was",
                    "heart, skipped", "Arthur, gripped", "violent, moods", "frantic, energy"):
        assert any(excerpt in b.text() and
            b.text().index(excerpt) <= f.start < b.text().index(excerpt)+len(excerpt)
            for b,f in findings), excerpt
    assert not window.editor.document().isModified()

def test_long_thick_comma_underline_preserves_edit_range(qtbot,window):
    from PySide6.QtGui import QColor
    w=window
    w.sidebar.controls[Category.GRAMMAR].switch.setChecked(False)
    load(qtbot,w,"😀 “I understand” she says.")
    b,f=next((b,f) for b,f in comma(w) if f.rule_id=="commas.tag_before")
    assert b.text()[f.display_start:f.display_end]=="understand"
    assert f.start==f.end and w.checking.anchor(b,f).selectedText()==""
    segments=list(w.editor.comma_underline_segments())
    assert segments
    first,last=segments[0]
    assert abs(last.x()-first.x()) > w.editor.fontMetrics().horizontalAdvance("under")
    image=w.editor.viewport().grab().toImage()
    blue=QColor("#70bfff" if w.editor.palette().base().color().lightness()<128 else "#005f9e")
    middle=round((first.x()+last.x())/2)*image.devicePixelRatio()
    y=round(first.y())*image.devicePixelRatio()
    # The real rasterized underline occupies multiple rows, rather than a one-pixel rule.
    rows=0
    for row in range(max(0,int(y)-3),min(image.height(),int(y)+4)):
        color=image.pixelColor(int(middle),row)
        if abs(color.red()-blue.red())<35 and abs(color.green()-blue.green())<35 and abs(color.blue()-blue.blue())<35:
            rows+=1
    assert rows>=2
    assert w.editor.snapshot()=="😀 “I understand” she says."
    assert not w.editor.document().isModified()
    assert not w.editor.document().isUndoAvailable()
    w.checking.correct(w.checking.anchor(b,f),f,f.corrections[0],w.checking.generation)
    settle(qtbot,w)
    assert w.editor.snapshot()=="😀 “I understand,” she says."
    w.editor.undo();settle(qtbot,w)
    assert w.editor.snapshot()=="😀 “I understand” she says."
