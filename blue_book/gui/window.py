from blue_book_engine import Category
from pathlib import Path
from PySide6.QtCore import Qt, QThreadPool, Signal, Slot, QStandardPaths
from PySide6.QtGui import QAction, QKeySequence, QFont
from PySide6.QtWidgets import (QMainWindow, QDockWidget, QScrollArea, QFileDialog,
                               QMessageBox, QLabel, QInputDialog)
from blue_book.files import LoadedFile, read_file, write_file
from blue_book.settings import Settings
from .editor import Editor
from .sidebar import Sidebar
from .workers import FileJob
from .checking import CheckingController
from .personal import DictionaryDialog
from blue_book_engine.personal import PersonalDictionary


class MainWindow(QMainWindow):
    fileOperationFinished = Signal(bool)

    def __init__(self, settings=None):
        super().__init__()
        self.settings = settings if settings is not None else Settings()
        self.path = None
        self.settings.document_path = None
        self.busy = False
        self._job = None
        self.pool = QThreadPool(self)
        self.pool.setMaxThreadCount(1)
        self.editor = Editor()
        self.setCentralWidget(self.editor)
        font = QFont(self.editor.font())
        font.setPointSize(self.settings.font_size)
        self.editor.setFont(font)
        self.sidebar = Sidebar(self.settings)
        self.dock = QDockWidget("Grammar categories", self)
        self.dock.setObjectName("grammarSidebar")
        self.dock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea)
        self.dock.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetClosable)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumWidth(210)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setWidget(self.sidebar)
        self.dock.setWidget(scroll)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dock)
        self.dock.setVisible(self.settings.boolean("window/sidebar"))
        self.words_label, self.position_label, self.categories_label = QLabel(), QLabel(), QLabel()
        self.position_label.setMargin(6)
        self.categories_label.setMargin(6)
        self.statusBar().addWidget(self.words_label, 1)
        self.statusBar().addPermanentWidget(self.position_label)
        self.statusBar().addPermanentWidget(self.categories_label)
        self.editor.wordCountChanged.connect(self._words)
        self.editor.cursorPositionChanged.connect(self._position)
        self.editor.document().modificationChanged.connect(self._title)
        self.sidebar.configurationChanged.connect(self._categories)
        dictionary_path = self.settings.store.value('spelling/personal_path', '')
        if not dictionary_path:
            dictionary_path = str(Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.GenericDataLocation)) / 'Blue_Book' / 'personal-dictionary.json')
        self.checking = CheckingController(self.editor, self.settings, PersonalDictionary(dictionary_path), self)
        self.checking.ruleDisabled.connect(self._rule_disabled)
        self.checking.error.connect(lambda message: self.statusBar().showMessage(message, 15000))
        if self.checking.personal.error:
            self.statusBar().showMessage(self.checking.personal.error, 15000)
        self.sidebar.configurationChanged.connect(self.checking.configure)
        self.sidebar.dictionaryRequested.connect(self.manage_dictionary)
        self.sidebar.editorialRequested.connect(self.manage_editorial)
        from .document_analysis import DocumentAnalysis
        self.document_analysis=DocumentAnalysis(self)
        self.statistics_panel=None
        self._menus()
        self.resize(1050, 740)
        geometry = self.settings.store.value("window/geometry")
        if geometry:
            self.restoreGeometry(geometry)
        self._words(0)
        self._position()
        self._categories()
        self._title()
        self.editor.setFocus()
        if getattr(self.settings,"recovery_errors",[]):self.statusBar().showMessage("Recovered settings: "+"; ".join(self.settings.recovery_errors),20000)

    def _rule_disabled(self,rid):
        mapping={"spelling.dictionary":self.sidebar.spelling_rule,**self.sidebar.comma_rules,**self.sidebar.punctuation_rules,**self.sidebar.grammar_rules,**self.sidebar.dialogue_rules,**self.sidebar.style_rules}
        if rid in mapping: mapping[rid].setChecked(False)

    def show_statistics(self):
        from .document_analysis import StatisticsPanel
        if self.statistics_panel is None:
            self.statistics_panel=StatisticsPanel(self)
            self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea,self.statistics_panel)
        self.statistics_panel.show();self.statistics_panel.raise_()

    def document_preferences(self):
        from PySide6.QtWidgets import QInputDialog
        import json
        if self.path is None:
            self.statusBar().showMessage('Save the manuscript before storing document preferences.',10000)
            return
        key='documents/'+str(self.path.resolve())
        text,ok=QInputDialog.getMultiLineText(self,'Local document preferences','JSON engine options; stored in application settings by full path:',self.settings.store.value(key,'{}'))
        if ok:
            try:
                from blue_book_engine import CheckConfig
                options=json.loads(text)
                if not isinstance(options,dict):raise ValueError('Expected an object')
                CheckConfig(**options)
                self.settings.store.setValue(key,json.dumps(options))
                self.checking.configure()
            except (ValueError,TypeError) as error:self.statusBar().showMessage(str(error),10000)

    def manage_editorial(self,rule_id=None):
        from .editorial import EditorialDialog
        dialog=EditorialDialog(self.settings,self)
        if isinstance(rule_id,str):
            for i,r in enumerate(dialog.visible):
                if r.identifier==rule_id:dialog.list.setCurrentRow(i);break
        dialog.exec()
        self.sidebar=Sidebar(self.settings)
        self.dock.widget().setWidget(self.sidebar)
        self.sidebar.configurationChanged.connect(self._categories)
        self.sidebar.configurationChanged.connect(self.checking.configure)
        self.sidebar.dictionaryRequested.connect(self.manage_dictionary)
        self.sidebar.editorialRequested.connect(self.manage_editorial)
        self.checking.configure()
        self._categories()

    def manage_dictionary(self):
        DictionaryDialog(self.checking, self).exec()

    def _action(self, menu, name, callback, shortcut=None, checkable=False):
        action = QAction(name, self)
        if shortcut:
            action.setShortcut(shortcut)
        action.setCheckable(checkable)
        action.triggered.connect(callback)
        menu.addAction(action)
        return action

    def _menus(self):
        file_menu = self.menuBar().addMenu("&File")
        self.new_action = self._action(file_menu, "&New", self.new_document, QKeySequence.StandardKey.New)
        self.open_action = self._action(file_menu, "&Open…", self.choose_open, QKeySequence.StandardKey.Open)
        self.save_action = self._action(file_menu, "&Save", lambda: self.save_document(), QKeySequence.StandardKey.Save)
        self.save_as_action = self._action(file_menu, "Save &As…", lambda: self.save_document(save_as=True), QKeySequence.StandardKey.SaveAs)
        file_menu.addSeparator()
        self._action(file_menu, "&Quit", self.close, QKeySequence.StandardKey.Quit)
        editorial = self.menuBar().addMenu("Editorial")
        self._action(editorial,"Rules and profiles…",self.manage_editorial)
        self._action(editorial,"Document statistics…",self.show_statistics)
        self._action(editorial,"Document preferences…",self.document_preferences)
        edit = self.menuBar().addMenu("&Edit")
        undo = self._action(edit, "&Undo", self.editor.undo, QKeySequence.StandardKey.Undo)
        redo = self._action(edit, "&Redo", self.editor.redo, QKeySequence.StandardKey.Redo)
        undo.setEnabled(False)
        redo.setEnabled(False)
        self.editor.undoAvailable.connect(undo.setEnabled)
        self.editor.redoAvailable.connect(redo.setEnabled)
        edit.addSeparator()
        cut = self._action(edit, "Cu&t", self.editor.cut, QKeySequence.StandardKey.Cut)
        copy = self._action(edit, "&Copy", self.editor.copy, QKeySequence.StandardKey.Copy)
        cut.setEnabled(False)
        copy.setEnabled(False)
        self.editor.copyAvailable.connect(cut.setEnabled)
        self.editor.copyAvailable.connect(copy.setEnabled)
        self._action(edit, "&Paste", self.editor.paste, QKeySequence.StandardKey.Paste)
        self._action(edit, "Select &All", self.editor.selectAll, QKeySequence.StandardKey.SelectAll)
        view = self.menuBar().addMenu("&View")
        view.addAction(self.dock.toggleViewAction())
        self.wrap_action = self._action(view, "&Word wrap", self._wrap, checkable=True)
        self.wrap_action.setChecked(self.settings.boolean("editor/wrap"))
        self._wrap(self.wrap_action.isChecked())
        self._action(view, "&Font size…", self.choose_font)
        self._action(view, "Increase font size", lambda: self.set_font_size(self.editor.font().pointSize() + 1), QKeySequence.StandardKey.ZoomIn)
        self._action(view, "Decrease font size", lambda: self.set_font_size(self.editor.font().pointSize() - 1), QKeySequence.StandardKey.ZoomOut)

    def _wrap(self, enabled):
        self.editor.setLineWrapMode(Editor.LineWrapMode.WidgetWidth if enabled else Editor.LineWrapMode.NoWrap)
        self.settings.store.setValue("editor/wrap", enabled)

    def choose_font(self):
        size, accepted = QInputDialog.getInt(self, "Blue_Book — Font size", "Size (points):", self.editor.font().pointSize(), 8, 48)
        if accepted:
            self.set_font_size(size)

    def set_font_size(self, size):
        font = QFont(self.editor.font())
        font.setPointSize(max(8, min(48, size)))
        self.editor.setFont(font)
        self.settings.store.setValue("editor/font_size", font.pointSize())

    def _words(self, count):
        self.words_label.setText(f"{count:,} words")

    def _position(self):
        cursor = self.editor.textCursor()
        # Column is a Unicode code-point count (tabs count as one character).
        block_prefix = cursor.block().text().encode("utf-16-le")[:cursor.positionInBlock()*2]
        column = len(block_prefix.decode("utf-16-le")) + 1
        self.position_label.setText(f"Line {cursor.blockNumber() + 1}, column {column}")

    def _categories(self):
        count = len(self.settings.engine_config().enabled_categories)
        self.categories_label.setText(f"{count}/6 categories enabled")

    def _title(self, *_):
        self.setWindowTitle(f"{self.path.name if self.path else 'Untitled'}[*] — Blue_Book")
        self.setWindowModified(self.editor.document().isModified())

    def _confirm_discard(self, continuation):
        if self.busy:
            return
        if not self.editor.document().isModified():
            continuation()
            return
        answer = QMessageBox.warning(self, "Blue_Book — Unsaved changes", "Save changes before continuing?",
            QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save)
        if answer == QMessageBox.StandardButton.Discard:
            continuation()
        elif answer == QMessageBox.StandardButton.Save:
            self.save_document(after=continuation)

    def new_document(self):
        self._confirm_discard(self._new)

    def _new(self):
        self.path = None
        self.settings.document_path = None
        self.editor.load(LoadedFile("", ()))
        self._title()

    def choose_open(self):
        if self.busy:
            return
        name, _ = QFileDialog.getOpenFileName(self, "Blue_Book — Open", "", "Text and Markdown (*.txt *.md *.markdown);;All files (*)")
        if name:
            self.open_path(Path(name))

    def open_path(self, path):
        self._confirm_discard(lambda: self._start_job(read_file, (Path(path),), lambda loaded: self._loaded(Path(path), loaded)))

    def _loaded(self, path, loaded):
        self.path = path
        self.settings.document_path = path
        self.editor.load(loaded)
        self._title()

    def save_document(self, *, save_as=False, after=None):
        if self.busy:
            return
        path = self.path
        if save_as or path is None:
            name, _ = QFileDialog.getSaveFileName(self, "Blue_Book — Save As", str(path or "Untitled.txt"), "Text (*.txt);;Markdown (*.md *.markdown);;All files (*)")
            if not name:
                return
            path = Path(name)
        snapshot = self.editor.snapshot()
        args = (path, snapshot, tuple(self.editor.endings), self.editor.default_ending, self.editor.bom)
        self._start_job(write_file, args, lambda _: self._saved(path, after))

    def _saved(self, path, after):
        self.path = path
        self.settings.document_path = path
        self.editor.document().setModified(False)
        self._title()
        if after:
            after()

    def _start_job(self, function, args, success):
        self.busy = True
        self.editor.setReadOnly(True)
        for action in (self.new_action, self.open_action, self.save_action, self.save_as_action):
            action.setEnabled(False)
        self.statusBar().showMessage("Working…")
        job = FileJob(function, *args)
        self._job = job
        self._job_success = success
        job.signals.done.connect(self._file_finished)
        self.pool.start(job)

    @Slot(object, object)
    def _file_finished(self, result, error):
        self.busy = False
        self.editor.setReadOnly(False)
        for action in (self.new_action, self.open_action, self.save_action, self.save_as_action):
            action.setEnabled(True)
        self.statusBar().clearMessage()
        self._job = None
        success = self._job_success
        self._job_success = None
        if error:
            QMessageBox.critical(self, "Blue_Book — File error", str(error))
        else:
            success(result)
        self.fileOperationFinished.emit(error is None)

    def persist(self):
        store = self.settings.store
        store.setValue("schema_version", 1)
        store.setValue("window/geometry", self.saveGeometry())
        store.setValue("window/sidebar", not self.dock.isHidden())
        store.setValue("editor/font_size", self.editor.font().pointSize())
        store.sync()

    def closeEvent(self, event):
        if self.busy:
            event.ignore()
        elif self.editor.document().isModified():
            event.ignore()
            self._confirm_discard(self._close_cleanly)
        else:
            self.document_analysis.shutdown()
            self.checking.shutdown()
            self.persist()
            event.accept()

    def _close_cleanly(self):
        self.editor.document().setModified(False)
        self.close()
