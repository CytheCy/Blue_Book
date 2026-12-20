import random
import pytest
from PySide6.QtCore import QSettings, Qt, QThread, QPoint
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QMessageBox, QFileDialog, QApplication, QPushButton, QCheckBox, QGroupBox
from blue_book.files import LoadedFile
from blue_book.gui.editor import word_count
from blue_book.gui.window import MainWindow
from blue_book.settings import Settings
from blue_book_engine import Category


def test_startup(window):
    assert window.isVisible()
    assert "Blue_Book" in window.windowTitle()
    assert window.editor.total_words == 0
    assert "6/6" in window.categories_label.text()


def test_enable_all_checks_every_box(window):
    for category, control in window.sidebar.controls.items():
        buttons = [button for button in control.findChildren(QPushButton)
                   if button.text() == "Enable all implemented rules"]
        assert len(buttons) == 1
        buttons[0].click()
        assert all(box.isChecked() for box in control.findChildren(QCheckBox)), category
        assert all(group.isChecked() for group in control.findChildren(QGroupBox)), category


@pytest.mark.parametrize("payload", [b"one\r\ntwo\r\n", b"a\r\nb\nc\rd", "😀\u00a0café\u2028line\u2029last".encode(), b"\xef\xbb\xbftext\r\n"])
def test_gui_roundtrip(window, qtbot, tmp_path, payload):
    path = tmp_path / "fiction.md"
    path.write_bytes(payload)
    with qtbot.waitSignal(window.fileOperationFinished, timeout=10000):
        window.open_path(path)
    assert not window.editor.document().isModified()
    with qtbot.waitSignal(window.fileOperationFinished, timeout=10000):
        window.save_document()
    assert path.read_bytes() == payload


def test_unsaved(window, monkeypatch):
    window.editor.insertPlainText("unsaved")
    assert window.isWindowModified()
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: QMessageBox.StandardButton.Cancel)
    window.new_document()
    assert window.editor.snapshot() == "unsaved"
    window.close()
    assert window.isVisible()
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: QMessageBox.StandardButton.Discard)
    window.new_document()
    assert window.editor.snapshot() == ""
    assert not window.isWindowModified()


def test_save_before_new(window, qtbot, tmp_path, monkeypatch):
    path = tmp_path / "saved.txt"
    window.editor.insertPlainText("Keep this")
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: QMessageBox.StandardButton.Save)
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args: (str(path), ""))
    with qtbot.waitSignal(window.fileOperationFinished):
        window.new_document()
    assert path.read_text() == "Keep this"
    assert window.editor.snapshot() == ""


def test_failed_save_preserves_document(window, qtbot, tmp_path, monkeypatch):
    window.path = tmp_path / "missing" / "no.txt"
    window.editor.insertPlainText("Keep this")
    errors = []
    monkeypatch.setattr(QMessageBox, "critical", lambda *args: errors.append(args))
    with qtbot.waitSignal(window.fileOperationFinished) as result:
        window.save_document()
    assert result.args == [False]
    assert errors
    assert window.editor.document().isModified()
    assert window.editor.snapshot() == "Keep this"
    assert not window.editor.isReadOnly()


def test_category_independence_and_expansion(window, qtbot):
    for category, control in window.sidebar.controls.items():
        qtbot.mouseClick(control.switch, Qt.MouseButton.LeftButton, pos=QPoint(8, control.switch.height() // 2))
        assert not window.settings.category_enabled(category)
        assert sum(c.switch.isChecked() for c in window.sidebar.controls.values()) == 5
        qtbot.mouseClick(control.expand, Qt.MouseButton.LeftButton)
        assert control.placeholder.isVisible()
        qtbot.mouseClick(control.expand, Qt.MouseButton.LeftButton)
        assert not control.placeholder.isVisible()
        qtbot.mouseClick(control.switch, Qt.MouseButton.LeftButton, pos=QPoint(8, control.switch.height() // 2))
    window.sidebar.controls[Category.COMMAS].switch.setChecked(False)
    assert window.settings.category_enabled(Category.SPELLING)


def test_persistence(window, qtbot):
    window.sidebar.controls[Category.DIALOGUE].switch.setChecked(False)
    window.wrap_action.setChecked(False)
    window._wrap(False)
    window.set_font_size(17)
    window.dock.hide()
    window.resize(720, 600)
    window.persist()
    store = QSettings(window.settings.store.fileName(), QSettings.Format.IniFormat)
    other = MainWindow(Settings(store))
    qtbot.addWidget(other)
    other.show()
    assert other.editor.font().pointSize() == 17
    assert not other.wrap_action.isChecked()
    assert not other.sidebar.controls[Category.DIALOGUE].switch.isChecked()
    assert other.dock.isHidden()
    assert other.width() == 720
    assert store.contains("window/geometry")


def test_grammar_group_selection_survives_restart(window, qtbot):
    groups = list(window.sidebar.grammar_groups.items())
    assert len(groups) >= 2
    enabled_name, enabled_group = groups[0]
    disabled_name, disabled_group = groups[1]
    enabled_group.setChecked(True)
    assert not disabled_group.isChecked()

    settings_path = window.settings.store.fileName()
    window.close()
    reopened = MainWindow(Settings(QSettings(settings_path, QSettings.Format.IniFormat)))
    qtbot.addWidget(reopened)
    reopened.show()

    assert reopened.sidebar.grammar_groups[enabled_name].isChecked()
    assert not reopened.sidebar.grammar_groups[disabled_name].isChecked()
    assert reopened.sidebar.controls[Category.GRAMMAR].switch.isChecked()


@pytest.mark.parametrize("text, expected", [("", 0), ("Hello, world!", 2), ("Don't re-write Mary’s tale.", 4), ("😀 — …", 0), ("漢字 café\nthree\t4", 4)])
def test_words(text, expected):
    assert word_count(text) == expected


def test_incremental_counts_random_edits(window):
    rng = random.Random(17)
    editor = window.editor
    editor.load(LoadedFile("First line\nSecond line\n", ("\r\n", "\n"), "\r\n"))
    for _ in range(300):
        cursor = editor.textCursor()
        n = editor.document().characterCount() - 1
        start, end = sorted((rng.randint(0, n), rng.randint(0, n)))
        cursor.setPosition(start)
        cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
        cursor.insertText(rng.choice(["word", "\n", " a b ", "", "\n\n", "é"]))
        assert editor.total_words == word_count(editor.snapshot())
        assert len(editor.endings) == editor.document().blockCount() - 1
        assert len(editor.counts) == editor.document().blockCount()
    editor.undo()
    assert editor.total_words == word_count(editor.snapshot())
    editor.redo()
    assert editor.total_words == word_count(editor.snapshot())


def test_unicode_column(window):
    window.editor.insertPlainText("😀a")
    assert "column 3" in window.position_label.text()


def test_large_document(window, qtbot, tmp_path):
    path = tmp_path / "large.txt"
    path.write_text(("one two three four five six seven eight nine ten.\n" * 10000), encoding="utf-8")
    with qtbot.waitSignal(window.fileOperationFinished, timeout=20000):
        window.open_path(path)
    assert window.editor.total_words == 100000
    qtbot.keyClicks(window.editor, "New words ")
    assert window.editor.total_words == 100002
    window.editor.undo()
    assert window.editor.total_words == 100000


def test_file_callbacks_on_gui_thread(window, qtbot, tmp_path):
    observed = []
    path = tmp_path / "thread.txt"
    path.write_text("text")
    with qtbot.waitSignal(window.fileOperationFinished):
        window._start_job(lambda: (QThread.currentThread() != QApplication.instance().thread()), (),
                          lambda worker: observed.append((worker, QThread.currentThread() == QApplication.instance().thread())))
    assert observed == [(True, True)]


def test_mixed_endings_survive_undo_redo(window):
    editor = window.editor
    editor.load(LoadedFile("a\nb\nc", ("\r\n", "\r")))
    cursor = editor.textCursor()
    cursor.setPosition(1)
    cursor.deleteChar()
    assert editor.endings == ["\r"]
    editor.undo()
    assert editor.endings == ["\r\n", "\r"]
    editor.redo()
    assert editor.endings == ["\r"]
    editor.undo()
    cursor = editor.textCursor()
    cursor.setPosition(0)
    cursor.insertText("\n")
    assert len(editor.endings) == 3
    editor.undo()
    assert editor.endings == ["\r\n", "\r"]


def test_shortcuts_and_save_as(window, qtbot, tmp_path, monkeypatch):
    path = tmp_path / "as.md"
    window.editor.setFocus()
    qtbot.keyClicks(window.editor, "Some text")
    qtbot.keyClick(window.editor, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    assert window.editor.snapshot() == ""
    qtbot.keyClick(window.editor, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
    assert window.editor.snapshot() == "Some text"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args: (str(path), ""))
    with qtbot.waitSignal(window.fileOperationFinished):
        window.save_document(save_as=True)
    assert path.read_text() == "Some text"
    assert window.path == path


def test_cancelled_save_as_keeps_unsaved_work(window, monkeypatch):
    window.editor.insertPlainText("Keep me")
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: QMessageBox.StandardButton.Save)
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args: ("", ""))
    window.new_document()
    assert window.editor.snapshot() == "Keep me"
    assert window.editor.document().isModified()


def test_failed_open_keeps_buffer(window, qtbot, tmp_path, monkeypatch):
    window.editor.insertPlainText("Keep me")
    errors = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: QMessageBox.StandardButton.Discard)
    monkeypatch.setattr(QMessageBox, "critical", lambda *args: errors.append(args))
    with qtbot.waitSignal(window.fileOperationFinished) as result:
        window.open_path(tmp_path / "missing.txt")
    assert result.args == [False]
    assert errors
    assert window.editor.snapshot() == "Keep me"
    assert window.editor.document().isModified()
