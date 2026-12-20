from PySide6.QtCore import Qt, Signal, QSignalBlocker
from PySide6.QtGui import QIcon, QPixmap, QPainter, QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QToolButton, QCheckBox, QLabel, QPushButton, QSpinBox, QComboBox, QGroupBox
from blue_book_engine import Category

ICONS = ("✓", ",", "!?", "Aa", "“”", "✎")


def category_icon(widget, glyph):
    """Small semantic glyphs rendered in the native palette and font."""
    pixmap = QPixmap(24, 24)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    painter.setPen(widget.palette().windowText().color())
    font = QFont(widget.font())
    font.setPointSize(12)
    font.setBold(True)
    painter.setFont(font)
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, glyph)
    painter.end()
    return QIcon(pixmap)


class CategoryControl(QWidget):
    toggled = Signal(bool)

    def __init__(self, category, enabled, icon, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(2, 2, 2, 2)
        row = QHBoxLayout()
        self.expand = QToolButton()
        self.expand.setCheckable(True)
        self.expand.setArrowType(Qt.ArrowType.RightArrow)
        self.expand.setAccessibleName(f"Expand {category.value.title()} rules")
        self.switch = QCheckBox(category.value.title())
        self.switch.setChecked(enabled)
        self.switch.setAccessibleName(f"Enable {category.value.title()}")
        self.switch.setToolTip("Enable this category independently. Rules arrive in a later stage.")
        emblem = QLabel()
        emblem.setPixmap(category_icon(self, icon).pixmap(20, 20))
        row.addWidget(self.expand)
        row.addWidget(emblem)
        row.addWidget(self.switch, 1)
        layout.addLayout(row)
        self.placeholder = QLabel("Individual rules coming later")
        self.placeholder.setWordWrap(True)
        self.placeholder.setIndent(20)
        self.placeholder.setEnabled(False)
        self.placeholder.hide()
        layout.addWidget(self.placeholder)
        self.expand.toggled.connect(self._expand)
        self.switch.toggled.connect(self.toggled)

    def _expand(self, expanded):
        self.expand.setArrowType(Qt.ArrowType.DownArrow if expanded else Qt.ArrowType.RightArrow)
        self.placeholder.setVisible(expanded)


class Sidebar(QWidget):
    configurationChanged = Signal()
    dictionaryRequested = Signal()
    editorialRequested = Signal()

    @staticmethod
    def _restore_group(settings, category, subcategory, group, body):
        key = f"sidebar/groups/{category.value}/{subcategory}"
        expanded = settings.boolean(key, False)
        group.setChecked(expanded)
        body.setVisible(expanded)
        group.toggled.connect(body.setVisible)
        group.toggled.connect(lambda value: settings.store.setValue(key, value))

    def __init__(self, settings, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(190)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        self.controls = {}
        for category, icon in zip(Category, ICONS):
            control = CategoryControl(category, settings.category_enabled(category), icon)
            control.toggled.connect(lambda value, c=category: self._toggle(settings, c, value))
            self.controls[category] = control
            layout.addWidget(control)
            if category == Category.SPELLING:
                control.switch.setToolTip("Check spelling locally with American English Hunspell.")
                panel = QWidget()
                controls = QVBoxLayout(panel)
                self.spelling_options = {}
                self.spelling_rule = QCheckBox("Dictionary spelling")
                self.spelling_rule.setChecked(settings.boolean("rules/spelling.dictionary", True))
                self.spelling_rule.toggled.connect(lambda value: self._comma_option(settings, "rules/spelling.dictionary", value))
                controls.addWidget(self.spelling_rule)
                for name, label, default in [('ordinary', 'Check ordinary words', True),
                        ('capitalized', 'Check capitalized words', True),
                        ('numbers', 'Check words containing\nnumbers', False),
                        ('hyphenated', 'Check hyphenated words', True)]:
                    checkbox = QCheckBox(label)
                    checkbox.setChecked(settings.boolean('spelling/'+name, default))
                    checkbox.toggled.connect(lambda value, n=name: self._option(settings, n, value))
                    self.spelling_options[name] = checkbox
                    controls.addWidget(checkbox)
                button = QPushButton('Enable all implemented rules')
                button.clicked.connect(self._spelling_all)
                controls.addWidget(button)
                controls.addWidget(QLabel('Delay after typing (ms)'))
                delay = QSpinBox()
                delay.setRange(50, 5000)
                delay.setValue(settings.debounce_ms)
                delay.valueChanged.connect(lambda value: self._option(settings, 'debounce_ms', value))
                controls.addWidget(delay)
                button = QPushButton('Personal dictionary…')
                button.clicked.connect(self.dictionaryRequested)
                controls.addWidget(button)
                panel.hide()
                control.layout().addWidget(panel)
                control.expand.toggled.connect(panel.setVisible)
                control.placeholder.setText('Local American English spelling')

            if category == Category.COMMAS:
                from blue_book_engine.catalog import COMMA_RULES
                control.switch.setToolTip("Conservative local comma analysis.")
                panel = QWidget()
                options = QVBoxLayout(panel)
                self.comma_rules = {}
                group = None
                for rule in COMMA_RULES:
                    if group != rule.subcategory:
                        group = rule.subcategory
                        options.addWidget(QLabel(group))
                    box = QCheckBox(rule.name)
                    box.setToolTip(rule.description)
                    box.setAccessibleDescription(rule.description)
                    box.setChecked(settings.boolean("rules/"+rule.identifier, rule.enabled))
                    box.toggled.connect(lambda value, rid=rule.identifier: self._comma_option(settings, "rules/"+rid, value))
                    self.comma_rules[rule.identifier] = box
                    options.addWidget(box)
                for label, value in [("Enable all implemented rules", True), ("Disable all rules", False),
                                     ("Restore recommended defaults", None)]:
                    button = QPushButton(label)
                    button.clicked.connect(lambda checked=False, v=value: self._comma_all(v))
                    options.addWidget(button)
                self.comma_options = {}
                for name,label,default in [("optional","Show optional suggestions",False),
                    ("narration","Check narration",True),("dialogue","Check dialogue",True),
                    ("suppress_low","Suppress low-confidence findings",True)]:
                    box = QCheckBox(label)
                    box.setChecked(settings.boolean("commas/"+name,default))
                    box.toggled.connect(lambda value,n=name: self._comma_option(settings,"commas/"+n,value))
                    self.comma_options[name] = box
                    options.addWidget(box)
                options.addWidget(QLabel("Serial comma convention"))
                combo = self.serial_combo = QComboBox()
                for label,value in [("Accept either","either"),("Require serial comma","require"),
                                    ("Prefer omission","omit")]:
                    combo.addItem(label,value)
                combo.setCurrentIndex(max(0,combo.findData(settings.store.value("commas/serial","either"))))
                combo.currentIndexChanged.connect(lambda _: self._comma_option(settings,"commas/serial",combo.currentData()))
                options.addWidget(combo)
                panel.hide()
                control.layout().addWidget(panel)
                control.expand.toggled.connect(panel.setVisible)
                control.placeholder.setText("Restricted patterns; ambiguous constructions may be skipped.")

            if category == Category.PUNCTUATION:
                from blue_book_engine.catalog import PUNCTUATION_RULES
                control.switch.setToolTip("Conservative offline punctuation analysis")
                control.placeholder.setText("Expand a subgroup to configure its implemented patterns.")
                panel = QWidget()
                options = QVBoxLayout(panel)
                self.punctuation_rules = {}
                self.punctuation_groups = {}
                groups = {}
                for rule in PUNCTUATION_RULES:
                    if rule.subcategory not in groups:
                        group = QGroupBox(rule.subcategory)
                        group.setCheckable(True)
                        body = QWidget()
                        body_layout = QVBoxLayout(body)
                        QVBoxLayout(group).addWidget(body)
                        self._restore_group(settings, category, rule.subcategory, group, body)
                        options.addWidget(group)
                        groups[rule.subcategory] = body_layout
                        self.punctuation_groups[rule.subcategory] = group
                    box = QCheckBox(rule.name)
                    box.setToolTip(rule.description)
                    box.setAccessibleDescription(rule.description)
                    box.setChecked(settings.boolean("rules/"+rule.identifier, rule.enabled))
                    box.toggled.connect(lambda value, rid=rule.identifier: self._comma_option(settings,"rules/"+rid,value))
                    groups[rule.subcategory].addWidget(box)
                    self.punctuation_rules[rule.identifier] = box
                for label,value in [("Enable all implemented rules",True),("Disable all rules",False),("Restore recommended defaults",None)]:
                    button = QPushButton(label)
                    button.clicked.connect(lambda checked=False,v=value: self._punctuation_all(settings,v))
                    options.addWidget(button)
                self.punctuation_options = {}
                for name,label,default in [("optional","Show optional suggestions",False),("narration","Check narration",True),("dialogue","Check dialogue",True)]:
                    box = QCheckBox(label)
                    box.setChecked(settings.boolean("punctuation/"+name,default))
                    box.toggled.connect(lambda v,n=name: self._comma_option(settings,"punctuation/"+n,v))
                    options.addWidget(box)
                    self.punctuation_options[name] = box
                for name,label,choices in [("em_dash_spacing","Em dash spacing",[("Accept either","either"),("Closed","closed"),("Spaced","spaced")]),("ellipsis_representation","Ellipsis representation",[("Accept either","either"),("Unicode ellipsis","unicode"),("Three dots","dots")])]:
                    options.addWidget(QLabel(label))
                    combo = QComboBox()
                    for title,value in choices: combo.addItem(title,value)
                    combo.setCurrentIndex(max(0,combo.findData(settings.store.value("punctuation/"+name,"either"))))
                    combo.currentIndexChanged.connect(lambda _,c=combo,n=name: self._comma_option(settings,"punctuation/"+n,c.currentData()))
                    options.addWidget(combo)
                panel.hide()
                control.layout().addWidget(panel)
                control.expand.toggled.connect(panel.setVisible)

            if category == Category.GRAMMAR:
                from blue_book_engine.catalog import GRAMMAR_RULES
                control.switch.setToolTip("Conservative offline core grammar analysis")
                control.placeholder.setText("Restricted patterns; uncertain fiction is accepted.")
                panel = QWidget()
                options = QVBoxLayout(panel)
                self.grammar_rules = {}
                self.grammar_groups = {}
                groups = {}
                for rule in GRAMMAR_RULES:
                    if rule.subcategory not in groups:
                        group = QGroupBox(rule.subcategory)
                        group.setCheckable(True)
                        body = QWidget()
                        body_layout = QVBoxLayout(body)
                        QVBoxLayout(group).addWidget(body)
                        self._restore_group(settings, category, rule.subcategory, group, body)
                        options.addWidget(group)
                        groups[rule.subcategory] = body_layout
                        self.grammar_groups[rule.subcategory] = group
                    box = QCheckBox(rule.name)
                    box.setToolTip(rule.description)
                    box.setAccessibleDescription(rule.description)
                    box.setChecked(settings.boolean("rules/"+rule.identifier, rule.enabled))
                    box.toggled.connect(lambda value,rid=rule.identifier: self._comma_option(settings,"rules/"+rid,value))
                    groups[rule.subcategory].addWidget(box)
                    self.grammar_rules[rule.identifier] = box
                for label,value in [("Enable all implemented rules",True),("Disable all rules",False),("Restore recommended defaults",None)]:
                    button = QPushButton(label)
                    button.clicked.connect(lambda checked=False,v=value: self._grammar_all(settings,v))
                    options.addWidget(button)
                self.grammar_options = {}
                for name,label,default in [("optional","Show optional suggestions",False),("narration","Check narration",True),("dialogue","Check dialogue",False),("probable","Show probable errors",False),("suppress_uncertain","Suppress uncertain findings",True),("dialogue_reviews","Review dialogue fragments / negation",False)]:
                    box = QCheckBox(label)
                    box.setChecked(settings.boolean("grammar/"+name,default))
                    box.toggled.connect(lambda v,n=name: self._comma_option(settings,"grammar/"+n,v))
                    options.addWidget(box)
                    self.grammar_options[name] = box
                options.addWidget(QLabel("Document narration preference"))
                combo = self.tense_combo = QComboBox()
                for label,value in [("No specified preference","unspecified"),("Present tense","present"),("Past tense","past")]:
                    combo.addItem(label,value)
                combo.setCurrentIndex(max(0,combo.findData(settings.store.value("grammar/narration_tense","unspecified"))))
                combo.setToolTip("Stored preference only; semantic narrative tense enforcement is deferred.")
                combo.currentIndexChanged.connect(lambda _,combo=combo: self._comma_option(settings,"grammar/narration_tense",combo.currentData()))
                options.addWidget(combo)
                panel.hide()
                control.layout().addWidget(panel)
                control.expand.toggled.connect(panel.setVisible)

            if category in (Category.DIALOGUE, Category.STYLE):
                from blue_book_engine.catalog import FICTION_RULES
                control.switch.setToolTip('Local fiction conventions and optional editorial preferences')
                control.placeholder.setText('Preferences express author choices; uncertain cases are accepted.')
                panel = QWidget()
                options = QVBoxLayout(panel)
                boxes = {}
                groups = {}
                group_boxes = {}
                option_boxes = []
                for rule in FICTION_RULES:
                    if rule.category != category: continue
                    if rule.subcategory not in groups:
                        group = QGroupBox(rule.subcategory)
                        group.setCheckable(True)
                        body = QWidget()
                        inner = QVBoxLayout(body)
                        QVBoxLayout(group).addWidget(body)
                        self._restore_group(settings, category, rule.subcategory, group, body)
                        options.addWidget(group)
                        groups[rule.subcategory] = inner
                        group_boxes[rule.subcategory] = group
                    box = QCheckBox(rule.name)
                    box.setChecked(settings.boolean('rules/'+rule.identifier,rule.enabled))
                    box.setToolTip(rule.description)
                    box.setAccessibleDescription(rule.description)
                    box.toggled.connect(lambda v,rid=rule.identifier:self._comma_option(settings,'rules/'+rid,v))
                    boxes[rule.identifier] = box
                    groups[rule.subcategory].addWidget(box)
                if category==Category.DIALOGUE: self.dialogue_rules=boxes
                else: self.style_rules=boxes
                for label,value in [('Enable all implemented rules',True),('Disable all rules',False),('Restore recommended defaults',None)]:
                    button=QPushButton(label)
                    button.clicked.connect(lambda checked=False,v=value,bs=boxes,gs=group_boxes,opts=option_boxes:self._fiction_all(settings,bs,gs,opts,v))
                    options.addWidget(button)
                if category==Category.DIALOGUE:
                    import json
                    policy=QComboBox()
                    for label,value in [('Standard grammar','standard'),('Conservative grammar','conservative'),('Punctuation and spelling only','punctuation_only'),('Custom rule selection','custom')]: policy.addItem(label,value)
                    saved=__import__('dataclasses').asdict(settings.engine_config())
                    policy.setCurrentIndex(max(0,policy.findData(saved.get('dialogue_policy','standard'))))
                    policy.currentIndexChanged.connect(lambda _,combo=policy:self._editorial_option(settings,'dialogue_policy',combo.currentData()))
                    options.addWidget(policy)
                if category==Category.STYLE:
                    import json
                    saved=__import__('dataclasses').asdict(settings.engine_config())
                    for name,label,default in [('style_narration','Check narration',True),('style_dialogue','Check dialogue',False),('style_suggestions','Show editorial suggestions',True),('style_observations','Show informational observations',False)]:
                        box=QCheckBox(label);box.setChecked(saved.get(name,default))
                        box.toggled.connect(lambda v,n=name:self._editorial_option(settings,n,v))
                        options.addWidget(box);option_boxes.append(box)
                    for name,label,default in [('max_sentence_words','Narration word threshold',40),('dialogue_max_words','Dialogue word threshold',60),('max_total_clauses','Total clause threshold',8),('max_subordinate_clauses','Subordinate clause threshold',4),('max_nesting_depth','Nesting depth threshold',4),('repetition_min_length','Minimum repeated word length',5),('repetition_count','Repetition count',3),('repetition_distance','Repetition word window',100)]:
                        options.addWidget(QLabel(label));spin=QSpinBox();spin.setRange(1,10000);spin.setValue(saved.get(name,default))
                        spin.valueChanged.connect(lambda v,n=name:self._editorial_option(settings,n,v));options.addWidget(spin)
                    for name,label,default in [('repetition_case_sensitive','Case sensitive repetition',False),('repetition_inflections','Match limited inflections',False),('repetition_narration','Repetition in narration',True),('repetition_dialogue','Repetition in dialogue',False),('repetition_exclude_names','Exclude capitalized words',True)]:
                        box=QCheckBox(label);box.setChecked(saved.get(name,default));box.toggled.connect(lambda v,n=name:self._editorial_option(settings,n,v));options.addWidget(box);option_boxes.append(box)
                    combo=QComboBox();combo.addItems(['words','sentences']);combo.setCurrentText(saved.get('repetition_window','words'));combo.setAccessibleName('Repetition window measurement');combo.currentTextChanged.connect(lambda v:self._editorial_option(settings,'repetition_window',v));options.addWidget(combo)
                    button=QPushButton('Editorial rules and profiles…')
                    button.clicked.connect(self.editorialRequested);options.addWidget(button)
                panel.hide();control.layout().addWidget(panel);control.expand.toggled.connect(panel.setVisible)
        layout.addStretch()

    def _grammar_all(self, settings, value):
        from blue_book_engine.catalog import GRAMMAR_RULES
        if value is True:
            for group in self.grammar_groups.values():
                group.setChecked(True)
        for rule in GRAMMAR_RULES:
            enabled = rule.enabled if value is None else value
            with QSignalBlocker(self.grammar_rules[rule.identifier]):
                self.grammar_rules[rule.identifier].setChecked(enabled)
            settings.store.setValue("rules/"+rule.identifier, enabled)
        if value is True:
            for box in self.grammar_options.values():
                box.setChecked(True)
        self.configurationChanged.emit()

    def _punctuation_all(self, settings, value):
        from blue_book_engine.catalog import PUNCTUATION_RULES
        if value is True:
            for group in self.punctuation_groups.values():
                group.setChecked(True)
        for rule in PUNCTUATION_RULES:
            enabled = rule.enabled if value is None else value
            box = self.punctuation_rules[rule.identifier]
            with QSignalBlocker(box): box.setChecked(enabled)
            settings.store.setValue("rules/"+rule.identifier, enabled)
        if value is True:
            for box in self.punctuation_options.values():
                box.setChecked(True)
        self.configurationChanged.emit()

    def _comma_all(self, value):
        from blue_book_engine.catalog import COMMA_RULES
        for rule in COMMA_RULES:
            self.comma_rules[rule.identifier].setChecked(rule.enabled if value is None else value)
        if value is True:
            for box in self.comma_options.values():
                box.setChecked(True)

    def _spelling_all(self):
        self.spelling_rule.setChecked(True)
        for box in self.spelling_options.values():
            box.setChecked(True)

    def _comma_option(self, settings, key, value):
        settings.store.setValue(key,value)
        self.configurationChanged.emit()

    def _option(self, settings, name, value):
        settings.store.setValue('spelling/'+name, value)
        self.configurationChanged.emit()

    def _toggle(self, settings, category, enabled):
        settings.set_category(category, enabled)
        self.configurationChanged.emit()

    def _fiction_all(self,settings,boxes,groups,options,value):
        from blue_book_engine.fiction import RULE_MAP
        if value is True:
            for group in groups.values(): group.setChecked(True)
        for rid,box in boxes.items(): box.setChecked(RULE_MAP[rid].enabled if value is None else value)
        if value is True:
            for box in options: box.setChecked(True)

    def _editorial_option(self,settings,name,value):
        import json
        from blue_book_engine.validation import load_object
        try:options=load_object(settings.store.value('editorial/options','{}'))
        except ValueError:options={}
        options[name]=value;settings.store.setValue('editorial/options',json.dumps(options));self.configurationChanged.emit()
