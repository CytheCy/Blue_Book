"""GUI adapter: bounded snapshot jobs, cancellation, revision guards, block painting."""
from html import escape
from itertools import islice
from os.path import commonprefix
from threading import Event
from PySide6.QtCore import QUrl, QObject, Signal, Slot, QTimer, QThreadPool, QRunnable, Qt, QEvent
from PySide6.QtGui import (QTextBlockUserData, QSyntaxHighlighter, QTextCharFormat,
                          QColor, QTextCursor, QDesktopServices)
from PySide6.QtWidgets import QMenu, QWidgetAction, QLabel
from blue_book_engine import Category, to_qt_position, Correction
from blue_book_engine.catalog import METADATA
from blue_book_engine.commas import CommaAnalyzer
from blue_book_engine.punctuation import PunctuationAnalyzer
from blue_book_engine.grammar import GrammarAnalyzer
from blue_book_engine.fiction import FictionAnalyzer
from blue_book_engine.spelling import preferred_words, ranked_suggestions
from blue_book_engine.delimiters import DelimiterState, advance
from blue_book_engine.rules import Severity
from blue_book_engine.dictionary import Hunspell
from blue_book_engine.spelling import SpellingAnalyzer, SpellingOptions
from blue_book_engine.tokenization import key


def correction_preview(text, correction, palette):
    """Mark changed characters at their positions in the corrected paragraph."""
    corrected = correction.apply(text)
    changes = []
    offset = 0
    for edit in sorted(correction.edits, key=lambda e: e.start):
        old, new = edit.expected, edit.replacement
        prefix = len(commonprefix((old, new)))
        suffix = len(commonprefix((old[prefix:][::-1], new[prefix:][::-1])))
        start = edit.start + offset + prefix
        end = edit.start + offset + len(new) - suffix
        if start < end:
            changes.append((start, end, ""))
        elif removed := old[prefix:len(old) - suffix]:
            changes.append((start, end, removed))
        offset += len(new) - len(old)

    start, end = 0, len(corrected)
    if end > 700:
        if changes:
            start = max(0, changes[0][0] - 150)
            end = min(end, changes[-1][1] + 300)
        else:
            end = 450
    style = (f'background-color: {palette.highlight().color().name()}; '
             f'color: {palette.highlightedText().color().name()}; font-weight: bold;')
    parts = ['<span style="white-space: pre-wrap;">Suggested correction: ']
    if start:
        parts.append('…')
    position = start
    for left, right, removed in changes:
        parts.append(escape(corrected[position:left]))
        if removed:
            parts.append(f'<span style="{style} text-decoration: line-through;">{escape(removed)}</span>')
        else:
            parts.append(f'<span style="{style}">{escape(corrected[left:right])}</span>')
        position = right
    parts.append(escape(corrected[position:end]))
    if end < len(corrected):
        parts.append('…')
    parts.append('</span>')
    return ''.join(parts)


def coordinate(findings):
    """Group identical proposals by edit ranges and retain their explanations."""
    from dataclasses import replace
    owners={}
    result=[]
    for finding in sorted(findings,key=lambda f:f.category!=Category.DIALOGUE):
        remaining=[]
        for correction in finding.corrections:
            key=tuple(sorted(correction.edits,key=lambda e:(e.start,e.end)))
            if key not in owners:
                owners[key]=len(result)
                remaining.append(correction)
            elif owners[key]<len(result):
                i=owners[key]
                if finding.explanation not in result[i].explanation:
                    result[i]=replace(result[i],explanation=result[i].explanation+' '+finding.explanation)
        if remaining or not finding.corrections:
            result.append(replace(finding,corrections=tuple(remaining)) if remaining else finding)
    return result


def competing_edits(left,right):
    for a in (e for c in left.corrections for e in c.edits):
        for b in (e for c in right.corrections for e in c.edits):
            if (max(a.start,b.start)<min(a.end,b.end)
                    or a.start==a.end and b.start<=a.start<=b.end
                    or b.start==b.end and a.start<=b.start<=a.end):
                return True
    return False


class BlockData(QTextBlockUserData):
    def __init__(self):
        super().__init__()
        self.findings = []
        self.ranges = []
        self.punctuation_state = DelimiterState()

class Decorations(QSyntaxHighlighter):
    """Formats layout only: never changes text, undo history or modified state."""
    def highlightBlock(self, text):
        data = self.currentBlockUserData()
        if isinstance(data, BlockData):
            for start, end, finding in sorted(data.ranges, key=lambda r: r[2].category == Category.SPELLING):
                fmt = QTextCharFormat()
                fmt.setUnderlineColor(QColor({Severity.ERROR: '#d93025', Severity.WARNING: '#b36b00', Severity.SUGGESTION: '#2878b8'}[finding.severity]))
                if finding.category == Category.COMMAS:
                    from PySide6.QtWidgets import QApplication
                    palette = QApplication.palette()
                    fmt.setUnderlineColor(QColor("#70bfff" if palette.base().color().lightness()<128 else "#005f9e"))
                fmt.setUnderlineStyle(QTextCharFormat.UnderlineStyle.SpellCheckUnderline
                    if finding.category == Category.SPELLING else QTextCharFormat.UnderlineStyle.NoUnderline)
                if finding.category == Category.PUNCTUATION:
                    from PySide6.QtWidgets import QApplication
                    dark = QApplication.palette().base().color().lightness() < 128
                    fmt.setUnderlineColor(QColor("#e5acff" if dark else "#793a91"))
                if finding.category == Category.GRAMMAR:
                    from PySide6.QtWidgets import QApplication
                    dark = QApplication.palette().base().color().lightness() < 128
                    fmt.setUnderlineColor(QColor("#8de5bc" if dark else "#006b49"))
                if finding.category in (Category.DIALOGUE, Category.STYLE):
                    from PySide6.QtWidgets import QApplication
                    dark = QApplication.palette().base().color().lightness() < 128
                    fmt.setUnderlineColor(QColor('#e8c57c' if dark else '#805600'))
                    # The editor paints style dots with a wider stroke than Qt's built-in underline.
                    if finding.category == Category.DIALOGUE:
                        fmt.setUnderlineStyle(QTextCharFormat.UnderlineStyle.DashDotDotLine)
                    if finding.category == Category.DIALOGUE and finding.classification == 'preference':
                        fmt.setUnderlineStyle(QTextCharFormat.UnderlineStyle.SingleUnderline)
                if finding.category == Category.SPELLING:
                    overlap = any(other.category != Category.SPELLING and a < end and b > start
                                  for a,b,other in data.ranges)
                    if overlap:
                        fmt.setFontOverline(True)
                        fmt.setToolTip("Spelling and comma findings overlap; click to inspect both.")
                self.setFormat(start, end-start, fmt)

class Signals(QObject):
    done = Signal(object, object)
    partial = Signal(object)

class Job(QRunnable):
    def __init__(self, function):
        super().__init__()
        self.function = function
        self.signals = Signals()
    def run(self):
        try:
            self.signals.done.emit(self.function(), None)
        except Exception as error:
            self.signals.done.emit(None, str(error))

class CheckingController(QObject):
    findingsChanged = Signal()
    ruleDisabled = Signal(str)
    error = Signal(str)
    def __init__(self, editor, settings, personal, parent=None, *, grammar=False, highlighter=None):
        super().__init__(parent)
        self.grammar_mode = grammar
        self.grammar = None
        self.comma_analyzer = None
        self.punctuation_analyzer = None
        self.fiction_analyzer = None
        self.editor, self.settings, self.personal = editor, settings, personal
        self.pool = QThreadPool(self)
        self.pool.setMaxThreadCount(1)
        self.highlighter = highlighter if highlighter is not None else Decorations(editor.document())
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.dispatch)
        self.generation = 0
        self.revision = 0
        self.dirty = {}
        self.active = None
        self.cancel = Event()
        self.dictionary = None
        self.closed = False
        self.enabled = False
        self.ignored_all = {}
        self.ignored_once = []
        self.popup = None
        self.jobs_started = 0
        self.blocks_analyzed = 0
        self.fenced = set()
        editor.document().contentsChange.connect(self.changed)
        editor.documentReplaced.connect(self.replaced)
        self.editing_block = None
        if grammar:
            editor.cursorPositionChanged.connect(self.cursor_moved)
        if not grammar:
            editor.viewport().installEventFilter(self)
        self.configure()
        if not grammar:
            self.grammar = CheckingController(editor, settings, personal, self,
                grammar=True, highlighter=self.highlighter)
            self.grammar.findingsChanged.connect(self.findingsChanged)
            self.grammar.error.connect(self.error)

    def cursor_moved(self):
        # Leaving edited text allows completion checks. Entering a paragraph
        # to inspect a finding does not make its text unfinished again.
        block = self.editing_block
        if block is None or self.editor._loading or block == self.editor.textCursor().block():
            return
        self.editing_block = None
        if not self.enabled or not block.isValid() or not block.next().isValid():
            return
        self.invalidate()
        self.dirty[id(self.data(block))] = block
        self.timer.start(self.settings.debounce_ms)

    def owns(self, finding):
        if self.grammar_mode:
            from blue_book_engine.repetition import IDS
            if finding.rule_id in IDS or finding.rule_id in getattr(self,'document_rule_ids',set()):return False
        return (finding.category != Category.SPELLING) == self.grammar_mode

    def data(self, block):
        data = block.userData()
        if not isinstance(data, BlockData):
            data = BlockData()
            block.setUserData(data)
        return data

    def invalidate(self):
        self.generation += 1
        self.cancel.set()
        self.timer.stop()
        if self.popup:
            self.popup.close()

    def configure(self):
        self.invalidate()
        config = self.config = self.settings.engine_config()
        self.document_rule_ids={r.identifier for r in config.custom_rules if r.rule_type=='repetition'}
        from blue_book_engine.catalog import COMMA_RULES, PUNCTUATION_RULES, GRAMMAR_RULES, FICTION_RULES
        self.enabled = ((any(config.is_enabled(r) for r in (*COMMA_RULES, *PUNCTUATION_RULES, *GRAMMAR_RULES, *FICTION_RULES)) or Category.STYLE in config.enabled_categories and any(r.enabled and r.rule_type=='match' and config.rule_overrides.get(r.identifier,True) for r in config.custom_rules)) if self.grammar_mode else
            Category.SPELLING in config.enabled_categories)
        self.options = SpellingOptions(**{name: self.settings.boolean('spelling/'+name, default)
            for name, default in [('ordinary', True), ('capitalized', True), ('numbers', False), ('hyphenated', True)]})
        self.reset()
        if self.grammar:
            self.grammar.configure()

    def reset(self):
        self.dirty.clear()
        self.fenced.clear()
        fence = None
        block = self.editor.document().begin()
        while block.isValid():
            data = self.data(block)
            decorated = bool(data.ranges)
            data.findings = [f for f in data.findings if (f.category != Category.SPELLING) != self.grammar_mode]
            data.ranges = [r for r in data.ranges if (r[2].category != Category.SPELLING) != self.grammar_mode]
            if decorated:
                self.highlighter.rehighlightBlock(block)
            if self.enabled:
                text = block.text().lstrip()
                marker = text[:3] if text.startswith(('```', '~~~')) else None
                if fence or marker:
                    self.fenced.add(block.blockNumber())
                if marker:
                    fence = None if fence == marker else marker if fence is None else fence
                self.dirty[id(data)] = block
            block = block.next()
        if self.enabled:
            self.timer.start(0)
        self.findingsChanged.emit()

    def replaced(self):
        self.editing_block = None
        self.revision += 1
        self.invalidate()
        self.ignored_once.clear()
        self.ignored_all.clear()
        self.config=self.settings.engine_config()
        self.reset()

    def changed(self, position, removed, added):
        if self.editor._loading or self.closed:
            return
        self.revision += 1
        self.invalidate()
        if not self.enabled:
            return
        doc = self.editor.document()
        block = doc.findBlock(position)
        last = doc.findBlock(min(position+added, doc.characterCount()-1)).blockNumber()
        if self.grammar_mode:
            current = self.editor.textCursor().block()
            if block.blockNumber() <= current.blockNumber() <= last:
                self.editing_block = current
        fence_changed = bool(self.fenced)
        while block.isValid() and block.blockNumber() <= last:
            data = self.data(block)
            decorated = bool(data.ranges)
            data.findings = [f for f in data.findings if (f.category != Category.SPELLING) != self.grammar_mode]
            data.ranges = [r for r in data.ranges if (r[2].category != Category.SPELLING) != self.grammar_mode]
            if decorated:
                self.highlighter.rehighlightBlock(block)
            self.dirty[id(data)] = block
            fence_changed |= '```' in block.text() or '~~~' in block.text()
            block = block.next()
        self.ignored_once = [(c, f) for c, f in self.ignored_once if c.selectedText() == f.original_text]
        if fence_changed:
            self.reset()
        self.timer.start(self.settings.debounce_ms)
        self.findingsChanged.emit()

    def dispatch(self):
        if self.closed or not self.enabled or self.active:
            return
        # Visible/recent paragraphs first, then queued blocks, without manuscript snapshots.
        doc = self.editor.document()
        # Qt can leave handles to deleted blocks reporting isValid(). Check identity.
        for key, block in list(islice(self.dirty.items(), 64)):
            if (not block.isValid() or block != doc.findBlock(block.position())
                    or id(block.userData()) != key):
                self.dirty.pop(key, None)
        selected = []
        chars = 0
        priority = [self.editor.textCursor().block(), self.editor.firstVisibleBlock()]
        for block in priority + list(islice(self.dirty.values(), 64)):
            if not block.isValid() or block != doc.findBlock(block.position()):
                continue
            data = self.data(block)
            if id(data) not in self.dirty or any(b == block for b, _ in selected):
                continue
            selected.append((block, block.text()))
            chars += len(selected[-1][1])
            if len(selected) >= 32 or chars >= 16384:
                break
        if not selected:
            if self.dirty: self.timer.start(0)
            return
        # Boundary transitions are cheap character scans of selected blocks only.
        # Changed output schedules the successor; propagation stops at a fixed point.
        config=self.config
        contexts = {}
        if self.grammar_mode and any(c in config.enabled_categories for c in (Category.PUNCTUATION, Category.GRAMMAR, Category.DIALOGUE, Category.STYLE)):
            ordered = sorted(selected, key=lambda item: item[0].blockNumber())
            index = 0
            while index < len(ordered):
                block, text = ordered[index]
                index += 1
                previous = block.previous()
                incoming = self.data(previous).punctuation_state if previous.isValid() else DelimiterState()
                contexts[block.blockNumber()] = incoming
                data = self.data(block)
                outgoing = advance(text, incoming)
                if outgoing != data.punctuation_state:
                    data.punctuation_state = outgoing
                    following = block.next()
                    if following.isValid():
                        self.dirty[id(self.data(following))] = following
                        if len(selected)<32 and not any(b==following for b,_ in selected):
                            following_text = following.text()
                            if chars+len(following_text)<=16384:
                                selected.append((following,following_text))
                                ordered.append((following,following_text))
                                chars += len(following_text)
        generation, revision = self.generation, self.revision
        options = self.options
        from dataclasses import replace
        from blue_book_engine.repetition import IDS
        config=replace(config,rule_overrides={**config.rule_overrides,**dict.fromkeys(IDS,False)},custom_rules=tuple(r for r in config.custom_rules if r.rule_type!='repetition'))
        personal = frozenset(self.personal.words) | frozenset(self.ignored_all.get("spelling.dictionary", set()))
        fenced = self.fenced.copy()
        items = [(text, block.blockNumber() in fenced) for block, text in selected]
        boundary_states = [contexts.get(block.blockNumber(), DelimiterState()) for block, _ in selected]
        finalized = [block != self.editing_block and block.next().isValid()
            and bool(block.next().text().strip()) and not block.next().text().lstrip().startswith(('“','"'))
            and not self.data(block).punctuation_state.brackets for block,_ in selected]
        # A punctuated paragraph before a blank line is complete for style
        # observations. Keep stricter lookahead for quote and bracket repairs.
        style_finalized = [
            complete or (block != self.editing_block and block.next().isValid()
                         and not block.next().text().strip() and text.rstrip().endswith(('.', '!', '?')))
            for (block, text), complete in zip(selected, finalized)]
        self.cancel = cancelled = Event()
        def analyze():
            if not any(text.strip() and not excluded for text, excluded in items):
                return [[] for _ in items]
            if self.grammar_mode:
                if self.comma_analyzer is None:
                    from blue_book_engine.parser import ProcessParser
                    self.comma_analyzer = CommaAnalyzer(ProcessParser())
                if self.punctuation_analyzer is None or self.punctuation_analyzer.parser is not self.comma_analyzer.parser:
                    self.punctuation_analyzer = PunctuationAnalyzer(self.comma_analyzer.parser)
                punctuation = self.punctuation_analyzer
                grammar = GrammarAnalyzer(self.comma_analyzer.parser)
                if self.fiction_analyzer is None: self.fiction_analyzer = FictionAnalyzer(self.comma_analyzer.parser)
                fiction = self.fiction_analyzer
                dialogue_config=replace(config,enabled_categories=config.enabled_categories-{Category.STYLE})
                style_config=replace(config,enabled_categories=config.enabled_categories-{Category.DIALOGUE})
                results = []

                for (text, excluded), boundary, complete, style_complete in zip(items, boundary_states, finalized, style_finalized):
                    if excluded or cancelled.is_set():
                        results.append([])
                        continue
                    commas = self.comma_analyzer.check(text, config, revision=revision, cancelled=cancelled.is_set,continuation=boundary.quote)
                    marks = punctuation.check(text, config, revision=revision, cancelled=cancelled.is_set,
                        continuation=boundary.quote, incoming_brackets=boundary.brackets, completed=complete)
                    core = grammar.check(text, config, revision=revision, cancelled=cancelled.is_set,
                        continuation=boundary.quote, completed=complete)
                    dialogue=fiction.check(text,dialogue_config,revision=revision,cancelled=cancelled.is_set,incoming=boundary,completed=complete)

                    # Qt receives objective findings before optional style work.
                    job.signals.partial.emit((generation,len(results),text,commas+marks+core+dialogue))
                    extra = dialogue+fiction.check(text,style_config,revision=revision, cancelled=cancelled.is_set,
                        incoming=boundary, completed=style_complete)
                    # Grammar owns a duplicate fragment finding when enabled.
                    extra=[f for f in extra if f.rule_id!='style.fragment' or not any(
                        g.rule_id=='grammar.fragment' and f.start<=g.start<f.end for g in core)]
                    # Exact duplicate corrections have one owner. Distinct overlaps remain visible.
                    results.append(coordinate(commas+marks+core+extra))
                return results
            if Category.SPELLING not in config.enabled_categories:
                return [[] for _ in items]
            if self.dictionary is None:
                self.dictionary = Hunspell()
            analyzer = SpellingAnalyzer(self.dictionary)
            return [([] if excluded else analyzer.check(text, config, options=options,
                personal=personal, revision=revision, cancelled=cancelled.is_set, suggestions=False)) for text, excluded in items]
        job = Job(analyze)
        self.active = (job, selected, generation)
        self.jobs_started += 1
        job.signals.partial.connect(self.partial_finished)
        job.signals.done.connect(self.finished)
        self.pool.start(job)

    @Slot(object)
    def partial_finished(self,result):
        generation,index,text,findings=result
        if self.closed or generation!=self.generation or not self.active:return
        selected=self.active[1]
        if index>=len(selected):return
        block=selected[index][0]
        if not block.isValid() or block.text()!=text:return
        data=self.data(block)
        data.findings=[f for f in data.findings if not self.owns(f)]+[f for f in coordinate(findings) if not self.is_ignored(block,f)]
        offsets=[0]
        for char in text:offsets.append(offsets[-1]+(2 if ord(char)>0xffff else 1))
        data.ranges=[(offsets[f.display_start if f.display_start is not None else f.start],offsets[f.display_end if f.display_end is not None else f.end],f) for f in data.findings]
        self.highlighter.rehighlightBlock(block);self.findingsChanged.emit()

    @Slot(object, object)
    def finished(self, results, error):
        _, selected, generation = self.active
        self.active = None
        if self.closed:
            return
        if error and generation == self.generation:
            self.error.emit(error)
            self.dirty.clear()
            return
        if generation == self.generation:
            for (block, text), findings in zip(selected, results):
                if not block.isValid() or block.text() != text:
                    continue
                data = self.data(block)
                self.dirty.pop(id(data), None)
                self.blocks_analyzed += 1
                data.findings = [f for f in data.findings if not self.owns(f)] + [f for f in findings if not self.is_ignored(block, f)]
                # A punctuation contraction/possessive correction owns the same token's
                # spelling error. Distinct overlapping words/findings remain independent.
                owned = [(f.start,f.end) for f in data.findings if f.rule_id in
                    ('punctuation.its_contraction','punctuation.its_possessive','punctuation.pronoun_possessive')]
                data.findings = [f for f in data.findings if f.category != Category.SPELLING or
                    not any(a==f.start and b==f.end for a,b in owned)]
                # One linear UTF-16 map per block, including astral characters.
                offsets = [0]
                for char in text:
                    offsets.append(offsets[-1] + (2 if ord(char) > 0xffff else 1))
                old_ranges = data.ranges
                data.ranges = [(offsets[f.display_start if f.display_start is not None else f.start],
                    offsets[f.display_end if f.display_end is not None else f.end], f) for f in data.findings]
                if old_ranges or data.ranges:
                    self.highlighter.rehighlightBlock(block)
            self.findingsChanged.emit()
        if self.enabled and self.dirty:
            if not self.timer.isActive():
                self.timer.start(0)

    def is_ignored(self, block, finding):
        if not self.ignored_once:return False
        start = block.position() + to_qt_position(block.text(), finding.start)
        end = block.position() + to_qt_position(block.text(), finding.end)
        return any(c.selectionStart() == start and c.selectionEnd() == end and c.selectedText() == finding.original_text
                   and f.rule_id == finding.rule_id for c, f in self.ignored_once)

    def findings(self):
        block = self.editor.document().begin()
        while block.isValid():
            data = block.userData()
            if isinstance(data, BlockData):
                for f in data.findings:
                    yield block, f
            block = block.next()

    def anchor(self, block, finding):
        cursor = QTextCursor(self.editor.document())
        cursor.setPosition(block.position()+to_qt_position(block.text(), finding.start))
        cursor.setPosition(block.position()+to_qt_position(block.text(), finding.end), QTextCursor.MoveMode.KeepAnchor)
        return cursor

    def valid(self, cursor, finding, generation):
        return cursor.document()==self.editor.document() and (self.enabled or self.grammar and self.grammar.enabled) and generation == self.generation and cursor.selectedText() == finding.original_text

    def correct(self, cursor, finding, replacement, generation):
        if self.valid(cursor, finding, generation):
            if isinstance(replacement, Correction):
                block = cursor.block()
                text = block.text()
                try:
                    replacement.apply(text)  # Validate every edit before mutating.
                except ValueError:
                    return
                base = block.position()
                cursor.beginEditBlock()
                for edit in reversed(sorted(replacement.edits, key=lambda e: e.start)):
                    cursor.setPosition(base + to_qt_position(text, edit.start))
                    cursor.setPosition(base + to_qt_position(text, edit.end), QTextCursor.KeepAnchor)
                    cursor.insertText(edit.replacement)
                cursor.endEditBlock()
            else:
                cursor.beginEditBlock()
                cursor.insertText(replacement)
                cursor.endEditBlock()

    def ignore(self, cursor, finding, all_occurrences=False):
        if finding.category != Category.SPELLING and self.grammar:
            return self.grammar.ignore(cursor, finding, all_occurrences)
        if cursor.selectedText() != finding.original_text:
            return
        if all_occurrences:
            self.ignored_all.setdefault(finding.rule_id, set()).add(key(finding.original_text))
        else:
            self.ignored_once.append((QTextCursor(cursor), finding))
        self.configure()

    def add_personal(self, word):
        try:
            self.personal.add(word)
        except (ValueError, OSError) as error:
            self.error.emit(str(error))
            return
        self.configure()

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.MouseButtonRelease and event.button() == Qt.MouseButton.LeftButton and (self.enabled or self.grammar and self.grammar.enabled):
            position = self.editor.cursorForPosition(event.position().toPoint()).position()
            block = self.editor.document().findBlock(position)
            data = block.userData()
            if isinstance(data, BlockData):
                for start, end, finding in data.ranges:
                    if block.position()+start <= position < block.position()+end:
                        self.show_finding(block, finding)
                        break
        return False

    def show_finding(self, block, finding):
        if self.popup:
            self.popup.close()
        cursor = self.anchor(block, finding)
        generation = self.generation
        menu = self.popup = QMenu(self.editor)
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        rule_metadata = METADATA.get(finding.rule_id, {})
        group = rule_metadata.get('group')
        if finding.rule_id.startswith('custom.'):
            group = next((rule.group for rule in self.config.custom_rules
                          if rule.identifier == finding.rule_id), group)
        heading = ', '.join(part for part in (
            finding.category.value.title(), group,
            finding.rule_name or rule_metadata.get('name')) if part)
        menu.addSection(heading)
        explanation = QWidgetAction(menu)
        label = QLabel(finding.explanation)
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        label.setMaximumWidth(480)
        label.setMargin(8)
        label.setAccessibleName("Rule explanation")
        explanation.setDefaultWidget(label)
        menu.addAction(explanation)
        if finding.category != Category.SPELLING:
            menu.addAction(finding.classification.title()).setEnabled(False)
        if finding.source_reference:
            source_url = rule_metadata.get("source_url")
            if source_url:
                url = QUrl(source_url)
                if url.host() not in {"grammarbook.com", "www.grammarbook.com"}:
                    menu.addAction(finding.source_reference, lambda: QDesktopServices.openUrl(url))
            else:
                menu.addAction(finding.source_reference).setEnabled(False)
        service=getattr(self.editor.window(),'document_analysis',None)
        if finding.related_locations and (not service or not service.is_document(finding) or service.accepted_text==self.editor.snapshot()):
            for a,b in finding.related_locations:
                from blue_book_engine import from_qt_position
                full=self.editor.snapshot();base=from_qt_position(full,block.position());snippet=full[base+a:base+b]
                menu.addAction(f'Related: {snippet} (at {base+a})',lambda checked=False,a=a,b=b:self.navigate_related(block,a,b,generation))
        for correction in finding.corrections:
            try:
                preview = correction_preview(block.text(), correction, menu.palette())
            except ValueError:
                continue
            preview_action = QWidgetAction(menu)
            preview_label = QLabel(preview)
            preview_label.setTextFormat(Qt.TextFormat.RichText)
            preview_label.setWordWrap(True)
            preview_label.setMaximumWidth(480)
            preview_label.setMargin(8)
            preview_action.setDefaultWidget(preview_label)
            menu.addAction(preview_action)
        data = block.userData()
        if isinstance(data, BlockData):
            for other in data.findings:
                if other is not finding and (competing_edits(other,finding) or max(other.display_start if other.display_start is not None else other.start,
                        finding.display_start if finding.display_start is not None else finding.start) < min(
                        other.display_end if other.display_end is not None else other.end,
                        finding.display_end if finding.display_end is not None else finding.end)):
                    menu.addAction(("Alternative: " if competing_edits(other,finding) else "Also: ")+(other.rule_name or other.category.value),
                        lambda checked=False,f=other: QTimer.singleShot(0, lambda: self.show_finding(block,f) if generation==self.generation and block.isValid() and f in self.data(block).findings else None))
        loading = menu.addAction('Loading suggestions…')
        loading.setEnabled(False)
        menu.addSeparator()
        menu.addAction('Ignore Once', lambda: self.ignore(cursor, finding))
        if finding.category == Category.SPELLING:
            menu.addAction('Ignore All', lambda: self.ignore(cursor, finding, True))
            menu.addAction('Add to Personal Dictionary', lambda: self.add_personal(finding.original_text))
        else:
            menu.addAction('Disable This Rule', lambda: self.disable_rule(finding.rule_id))
            if finding.rule_id.startswith('custom.'):
                menu.addAction('Open Custom Rule Manager', lambda: self.editor.window().manage_editorial(finding.rule_id))
        terms = {**self.personal.words, **preferred_words(self.config)} if finding.category == Category.SPELLING else {}
        def suggest():
            words = finding.corrections or finding.suggestions
            if not words and finding.category == Category.SPELLING and self.dictionary:
                words = ranked_suggestions(self.dictionary, finding.original_text, terms)
            return menu, cursor, finding, generation, words
        job = Job(suggest)
        self.suggestion_job = job
        job.signals.done.connect(self.suggestions_ready)
        self.pool.start(job, 1)
        point = self.editor.viewport().mapToGlobal(self.editor.cursorRect(cursor).bottomLeft())
        menu.aboutToHide.connect(lambda: self._popup_closed(menu))
        menu.popup(point)  # Qt constrains native popup menus to the available screen.
        return menu

    @Slot(object, object)
    def suggestions_ready(self, result, error):
        if error or not result:
            return
        menu, cursor, finding, generation, words = result
        if self.popup is not menu or not self.valid(cursor, finding, generation):
            return
        loading = next((a for a in menu.actions() if a.text() == 'Loading suggestions…'), None)
        if not loading:
            return
        if not words:
            loading.setText('No suggestions available')
            return
        for word in words:
            action = menu.addAction(word.label if isinstance(word, Correction) else word, lambda w=word: self.correct(cursor, finding, w, generation))
            menu.removeAction(action)
            menu.insertAction(loading, action)
        menu.removeAction(loading)

    def _popup_closed(self, menu):
        if self.popup is menu:
            self.popup = None

    def navigate_related(self,block,a,b,generation):
        if generation!=self.generation:return
        service=getattr(self.editor.window(),'document_analysis',None)
        from blue_book_engine import from_qt_position
        text=self.editor.snapshot()
        if service and service.accepted_text!=text and any(service.is_document(f) and (a,b) in f.related_locations for f in self.data(block).findings):return
        base=from_qt_position(text,block.position())
        if not 0<=base+a<=base+b<=len(text):return
        cursor=QTextCursor(self.editor.document());cursor.setPosition(to_qt_position(text,base+a));cursor.setPosition(to_qt_position(text,base+b),QTextCursor.MoveMode.KeepAnchor)
        self.editor.setTextCursor(cursor);self.editor.ensureCursorVisible()

    def disable_rule(self, identifier):
        self.settings.store.setValue("rules/"+identifier, False)
        self.configure()
        # Keep the sidebar switch in sync with popup actions.
        self.findingsChanged.emit()
        self.ruleDisabled.emit(identifier)

    def shutdown(self):
        if self.grammar:
            self.grammar.shutdown()
        self.closed = True
        self.invalidate()
        self.pool.clear()
        self.pool.waitForDone()
        if self.dictionary:
            self.dictionary.close()
        if self.comma_analyzer and hasattr(self.comma_analyzer.parser, "close"):
            self.comma_analyzer.parser.close()
