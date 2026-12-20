"""Plain-text surface with paragraph-local counts and line-ending bookkeeping."""
import re
from PySide6.QtCore import Signal, Qt, QPointF
from PySide6.QtGui import QFontDatabase, QPainter, QPen, QColor
from PySide6.QtWidgets import QPlainTextEdit
from blue_book.files import LoadedFile
from blue_book_engine import Category

# Unicode letters/digits, with internal apostrophes/hyphens; underscores separate words.
WORDS = re.compile(r"[^\W_]+(?:[’'\-][^\W_]+)*", re.UNICODE)


def word_count(text):
    return sum(1 for _ in WORDS.finditer(text))


class Editor(QPlainTextEdit):
    wordCountChanged = Signal(int)
    documentReplaced = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.GeneralFont))
        self.setPlaceholderText("Write your story…")
        self.setTabChangesFocus(False)
        self.counts = [0]
        self.total_words = 0
        self.endings = []
        self.default_ending = "\n"
        self.bom = False
        self._loading = False
        self._ending_history = {}
        self._undo_steps = 0
        self._new_command = False
        self.document().undoCommandAdded.connect(self._command_added)
        self.document().contentsChange.connect(self._changed)

    COMMA_UNDERLINE_WIDTH = 2.5
    PUNCTUATION_UNDERLINE_WIDTH = 2.5
    GRAMMAR_UNDERLINE_WIDTH = 2.5
    STYLE_UNDERLINE_WIDTH = 2.5

    def _underline_segments(self, category, preference=None):
        """Visible underline geometry from live Qt layouts (UTF-16 ranges)."""
        block = self.firstVisibleBlock()
        offset = self.contentOffset()
        while block.isValid():
            top = self.blockBoundingGeometry(block).translated(offset).top()
            if top > self.viewport().height():
                break
            data = block.userData()
            ranges = [r for r in getattr(data, "ranges", ())
                      if r[2].category == category and
                      (preference is None or (r[2].classification == 'preference') == preference)]
            if block.isVisible() and ranges:
                layout = block.layout()
                for index in range(layout.lineCount()):
                    line = layout.lineAt(index)
                    y = top + line.y() + line.ascent() + max(2.0, min(4.0, line.descent()-1))
                    if y < 0 or y > self.viewport().height():
                        continue
                    for start, end, _ in ranges:
                        first = max(start, line.textStart())
                        last = min(end, line.textStart()+line.textLength())
                        if first >= last:
                            continue
                        left = offset.x() + line.cursorToX(first)[0]
                        right = offset.x() + line.cursorToX(last)[0]
                        yield QPointF(left,y), QPointF(right,y)
            block = block.next()

    def comma_underline_segments(self):
        return self._underline_segments(Category.COMMAS)

    def punctuation_underline_segments(self):
        return self._underline_segments(Category.PUNCTUATION)

    def grammar_underline_segments(self):
        return self._underline_segments(Category.GRAMMAR)

    def style_underline_segments(self, preference=False):
        return self._underline_segments(Category.STYLE, preference)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self.viewport())
        painter.setClipRect(event.rect())
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = QColor("#70bfff" if self.palette().base().color().lightness()<128 else "#005f9e")
        pen = QPen(color, self.COMMA_UNDERLINE_WIDTH, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        for first, last in self.comma_underline_segments():
            painter.drawLine(first,last)
        dark = self.palette().base().color().lightness() < 128
        color = QColor('#e5acff' if dark else '#793a91')
        painter.setPen(QPen(color, self.PUNCTUATION_UNDERLINE_WIDTH,
                            Qt.PenStyle.DashDotLine, Qt.PenCapStyle.RoundCap))
        for first, last in self.punctuation_underline_segments():
            painter.drawLine(first,last)
        color = QColor('#8de5bc' if dark else '#006b49')
        painter.setPen(QPen(color, self.GRAMMAR_UNDERLINE_WIDTH,
                            Qt.PenStyle.DashLine, Qt.PenCapStyle.RoundCap))
        for first, last in self.grammar_underline_segments():
            painter.drawLine(first,last)
        color = QColor('#e8c57c' if dark else '#805600')
        painter.setPen(QPen(color, self.STYLE_UNDERLINE_WIDTH, Qt.PenStyle.DotLine, Qt.PenCapStyle.RoundCap))
        for first, last in self.style_underline_segments():
            painter.drawLine(first,last)
        painter.setPen(QPen(color, self.STYLE_UNDERLINE_WIDTH, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        for first, last in self.style_underline_segments(preference=True):
            painter.drawLine(first,last)
        painter.end()

    def load(self, loaded: LoadedFile):
        self._loading = True
        try:
            self.setPlainText(loaded.text)
            self.endings = list(loaded.endings)
            self.default_ending, self.bom = loaded.default_ending, loaded.bom
            self.counts = []
            block = self.document().begin()
            while block.isValid():
                self.counts.append(word_count(block.text()))
                block = block.next()
            self.total_words = sum(self.counts)
            self.document().setModified(False)
            self._ending_history.clear()
            self._undo_steps = 0
            self._new_command = False
        finally:
            self._loading = False
        self.wordCountChanged.emit(self.total_words)
        self.documentReplaced.emit()

    def snapshot(self):
        # toPlainText changes NBSP into ordinary space. Raw text preserves it.
        return self.document().toRawText().replace("\u2029", "\n")

    def _command_added(self):
        self._new_command = True

    def _changed(self, position, removed, added):
        if self._loading:
            return
        document = self.document()
        start = document.findBlock(position).blockNumber()
        end = document.findBlock(min(position + added, document.characterCount() - 1)).blockNumber()
        delta = document.blockCount() - len(self.counts)
        old_end = end - delta
        fresh = []
        block = document.findBlockByNumber(start)
        for _ in range(end - start + 1):
            fresh.append(word_count(block.text()))
            block = block.next()
        self.total_words += sum(fresh) - sum(self.counts[start:old_end + 1])
        self.counts[start:old_end + 1] = fresh
        steps = document.availableUndoSteps()
        if self._new_command:
            # A fresh branch invalidates metadata belonging to discarded redo.
            self._ending_history = {k: v for k, v in self._ending_history.items() if k <= self._undo_steps}
        if steps < self._undo_steps:
            for key in sorted(self._ending_history, reverse=True):
                if steps < key <= self._undo_steps:
                    for index, before, after in reversed(self._ending_history[key]):
                        self.endings[index:index + len(after)] = before
        elif steps > self._undo_steps and not self._new_command and steps in self._ending_history:
            for key in sorted(self._ending_history):
                if self._undo_steps < key <= steps:
                    for index, before, after in self._ending_history[key]:
                        self.endings[index:index + len(before)] = after
        else:
            previous = self.endings[start:old_end]
            following = previous[:end-start] + [self.default_ending] * max(0, end-start-len(previous))
            self.endings[start:old_end] = following
            if previous != following:
                self._ending_history.setdefault(steps, []).append((start, previous, following))
        self._undo_steps = steps
        self._new_command = False
        self.wordCountChanged.emit(self.total_words)
