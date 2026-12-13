"""Native searchable application dictionary manager."""
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
    QListWidget, QPushButton, QFileDialog, QMessageBox, QLabel)

class DictionaryDialog(QDialog):
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.dictionary = controller.personal
        self.setWindowTitle('Blue_Book — Personal dictionary')
        self.resize(430, 460)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel('Entries match without case; apostrophe variants are equivalent.'))
        self.search = QLineEdit()
        self.search.setPlaceholderText('Search entries…')
        layout.addWidget(self.search)
        self.entries = QListWidget()
        layout.addWidget(self.entries)
        self.word = QLineEdit()
        self.word.setPlaceholderText('New word')
        layout.addWidget(self.word)
        row = QHBoxLayout()
        layout.addLayout(row)
        for label, callback in [('Add', self.add), ('Remove', self.remove), ('Import…', self.import_words), ('Export…', self.export_words), ('Close', self.accept)]:
            button = QPushButton(label)
            button.clicked.connect(callback)
            row.addWidget(button)
        self.search.textChanged.connect(self.refresh)
        self.word.returnPressed.connect(self.add)
        self.refresh()

    def refresh(self):
        self.entries.clear()
        self.entries.addItems(sorted(w for w in self.dictionary.words.values() if self.search.text().casefold() in w.casefold()))

    def operation(self, fn):
        try:
            fn()
        except (OSError, UnicodeError, ValueError) as error:
            QMessageBox.warning(self, 'Personal dictionary', str(error))
            return
        self.refresh()
        self.controller.configure()

    def add(self):
        self.operation(lambda: self.dictionary.add(self.word.text().strip()))

    def remove(self):
        item = self.entries.currentItem()
        if item:
            self.operation(lambda: self.dictionary.remove(item.text()))

    def import_words(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Import UTF-8 word list')
        if path:
            self.operation(lambda: self.dictionary.import_words(path))

    def export_words(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Export UTF-8 word list')
        if path:
            self.operation(lambda: self.dictionary.export_words(path))
