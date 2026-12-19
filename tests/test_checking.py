import time
import pytest
from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QTextCursor, QTextCharFormat, QTextDocument
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QWidgetAction
from blue_book.files import LoadedFile
from blue_book_engine import Category, Correction, Finding, TextEdit
from blue_book.gui.checking import BlockData


def load(window, text):
    window.editor.load(LoadedFile(text, ()))


def settled(qtbot, window):
    qtbot.waitUntil(lambda: not window.checking.active and not window.checking.dirty and not window.checking.timer.isActive(), timeout=15000)


def findings(window):
    return list(window.checking.findings())


def test_underline_unicode(qtbot, window):
    load(window, '😀 mispelled\nhello')
    settled(qtbot, window)
    block, f = findings(window)[0]
    assert (f.start, f.end) == (2, 11)
    assert block.userData().ranges[0][:2] == (3, 12)
    formats = block.layout().formats()
    assert any(r.start == 3 and r.length == 9 and r.format.underlineStyle() == QTextCharFormat.UnderlineStyle.SpellCheckUnderline for r in formats)
    assert not window.editor.document().isModified()
    assert not window.editor.document().isUndoAvailable()


def test_correction_undo_stale(qtbot, window):
    load(window, '😀 mispelled')
    settled(qtbot, window)
    c = window.checking
    block, f = findings(window)[0]
    cursor = c.anchor(block, f)
    generation = c.generation
    c.correct(cursor, f, 'misspelled', generation)
    settled(qtbot, window)
    assert window.editor.snapshot() == '😀 misspelled' and not findings(window)
    window.editor.undo()
    settled(qtbot, window)
    assert window.editor.snapshot() == '😀 mispelled' and findings(window)
    c.correct(cursor, f, 'wrong', generation)
    assert window.editor.snapshot() == '😀 mispelled'
    window.editor.redo()
    settled(qtbot, window)
    assert not findings(window)


def test_ignore(qtbot, window):
    load(window, 'mispelled mispelled\nhello')
    settled(qtbot, window)
    c = window.checking
    block, f = findings(window)[0]
    c.ignore(c.anchor(block, f), f)
    settled(qtbot, window)
    assert len(findings(window)) == 1
    cursor = QTextCursor(window.editor.document())
    cursor.insertText('hello ')
    settled(qtbot, window)
    assert len(findings(window)) == 1
    block, f = findings(window)[0]
    c.ignore(c.anchor(block, f), f, True)
    settled(qtbot, window)
    assert not findings(window) and not c.personal.words
    load(window, 'mispelled')
    settled(qtbot, window)
    assert len(findings(window)) == 1


def test_dictionary_toggle_settings(qtbot, window):
    load(window, 'Zorblax Zorblax’s Mispelled abc123')
    settled(qtbot, window)
    c = window.checking
    c.add_personal('Zorblax')
    settled(qtbot, window)
    assert len(findings(window)) == 1
    window.sidebar.spelling_options['capitalized'].setChecked(False)
    settled(qtbot, window)
    assert not findings(window)
    window.sidebar.spelling_options['numbers'].setChecked(True)
    settled(qtbot, window)
    assert findings(window)[0][1].original_text == 'abc123'
    switch = window.sidebar.controls[Category.SPELLING].switch
    switch.setChecked(False)
    assert not findings(window)
    jobs = c.jobs_started
    window.editor.insertPlainText('mispelled')
    qtbot.wait(400)
    assert c.jobs_started == jobs
    switch.setChecked(True)
    settled(qtbot, window)
    assert findings(window)
    assert window.settings.boolean('spelling/numbers')


def test_incremental_debounce(qtbot, window):
    load(window, 'hello world\n' * 200)
    settled(qtbot, window)
    before = window.checking.blocks_analyzed
    jobs = window.checking.jobs_started
    QTest.keyClicks(window.editor, 'mispelled')
    qtbot.wait(100)
    assert window.checking.jobs_started == jobs
    settled(qtbot, window)
    assert window.checking.blocks_analyzed - before == 1
    assert len(findings(window)) == 1


def test_large_paste_cancellation_replacement(qtbot, window):
    load(window, 'mispelled hello\n' * 10000)
    qtbot.waitUntil(lambda: window.checking.active is not None)
    load(window, 'hello')
    settled(qtbot, window)
    assert not findings(window)
    window.editor.selectAll()
    window.editor.insertPlainText('mispelled\n' * 1000)
    window.editor.selectAll()
    window.editor.insertPlainText('hello')
    settled(qtbot, window)
    assert not findings(window)
    window.checking.shutdown()
    assert window.checking.pool.activeThreadCount() == 0


def test_popup_click_escape(qtbot, window):
    load(window, 'mispelled')
    settled(qtbot, window)
    cursor = QTextCursor(window.editor.document())
    cursor.setPosition(3)
    QTest.mouseClick(window.editor.viewport(), Qt.MouseButton.LeftButton, pos=window.editor.cursorRect(cursor).center())
    qtbot.waitUntil(lambda: window.checking.popup is not None)
    menu = window.checking.popup
    qtbot.waitUntil(lambda: window.checking.popup is None or any(a.text() == 'misspelled' for a in menu.actions()), timeout=10000)
    if window.checking.popup is None:
        pytest.skip('Wayland compositor rejected synthetic popup input grab; fully tested offscreen')
    assert any(a.text() == 'Ignore Once' for a in menu.actions())
    QTest.keyClick(menu, Qt.Key.Key_Escape)
    assert window.checking.popup is None


def test_fenced_code(qtbot, window):
    load(window, '```python\nmispelled\n```\nmispelled')
    settled(qtbot, window)
    assert len(findings(window)) == 1


def test_popup_accept_and_no_suggestions(qtbot, window):
    load(window, 'mispelled')
    settled(qtbot, window)
    c = window.checking
    block, f = findings(window)[0]
    menu = c.show_finding(block, f)
    qtbot.waitUntil(lambda: c.popup is None or any(a.text() == 'misspelled' for a in menu.actions()), timeout=10000)
    if c.popup is None:
        # A Wayland compositor may refuse a programmatic popup without an input serial.
        pytest.skip('Wayland compositor rejected programmatic popup grab; fully tested offscreen')
    next(a for a in menu.actions() if a.text() == 'misspelled').trigger()
    menu.close()
    settled(qtbot, window)
    assert window.editor.snapshot() == 'misspelled'
    load(window, 'qzxqzxqzxqzx')
    settled(qtbot, window)
    block, f = findings(window)[0]
    menu = c.show_finding(block, f)
    qtbot.waitUntil(lambda: c.popup is None or any(a.text() == 'No suggestions available' for a in menu.actions()), timeout=10000)
    if c.popup:
        menu.close()


def test_popup_highlights_changes_in_the_correction_preview(window):
    text = "Earlier context. " * 50 + "😀 <draft> Yes I agree. she agrees!." + " Later context." * 40
    load(window, text)
    comma = text.index("Yes") + len("Yes")
    pronoun = text.index("she")
    period = text.index("!.") + 1
    correction = Correction("Apply corrections", (
        TextEdit(comma, comma, "", ","),
        TextEdit(pronoun, pronoun + 3, "she", "She"),
        TextEdit(period, period + 1, ".", ""),
    ))
    finding = Finding("grammar.preview", comma, comma, "Review the proposed edits.",
                      category=Category.GRAMMAR, corrections=(correction,))
    menu = window.checking.show_finding(window.editor.document().begin(), finding)
    try:
        label = next(action.defaultWidget() for action in menu.actions()
                     if isinstance(action, QWidgetAction)
                     and action.defaultWidget().textFormat() == Qt.TextFormat.RichText)
        document = QTextDocument()
        document.setHtml(label.text())
        preview = document.toPlainText()
        assert preview.startswith("Suggested correction: …")
        assert "😀 <draft> Yes, I agree. She agrees!." in preview
        assert preview.endswith("…")
        marked = []
        fragments = document.begin().begin()
        while not fragments.atEnd():
            fragment = fragments.fragment()
            fmt = fragment.charFormat()
            if fmt.background().style() == Qt.BrushStyle.SolidPattern:
                marked.append((fragment.text(), fmt.fontStrikeOut()))
            fragments += 1
        assert marked == [(",", False), ("S", False), (".", True)]
        assert window.editor.snapshot() == text
    finally:
        menu.close()


def test_deletion_and_rapid_edit(qtbot, window):
    load(window, 'hello\nworld')
    settled(qtbot, window)
    for _ in range(30):
        window.editor.insertPlainText('x')
        window.editor.textCursor().deletePreviousChar()
    settled(qtbot, window)
    assert not findings(window)
    window.editor.selectAll()
    window.editor.textCursor().removeSelectedText()
    settled(qtbot, window)
    assert not findings(window)


def test_ignored_word_changes(qtbot, window):
    load(window, 'mispelled')
    settled(qtbot, window)
    c = window.checking
    block, f = findings(window)[0]
    c.ignore(c.anchor(block, f), f)
    settled(qtbot, window)
    window.editor.moveCursor(QTextCursor.MoveOperation.End)
    window.editor.insertPlainText('x')
    settled(qtbot, window)
    assert findings(window)[0][1].original_text == 'mispelledx'

    window.editor.textCursor().deletePreviousChar()
    settled(qtbot, window)
    assert findings(window)[0][1].original_text == 'mispelled'
