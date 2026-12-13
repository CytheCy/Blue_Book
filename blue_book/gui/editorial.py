"""Native declarative rule editor, explicit import preview and profile management."""
import json
from dataclasses import replace
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QLineEdit,QListWidget,QPlainTextEdit,QPushButton,QLabel,QFileDialog,QMessageBox,QComboBox,QInputDialog,QFormLayout,QCheckBox,QSpinBox,QScrollArea)
from blue_book_engine.editorial import (CustomRule,export_rules,preview_import,merge_rules,read_mappings,built_in_profiles,EditorialProfile)

class ConflictInspector(QDialog):
    def __init__(self, existing, preview, parent=None):
        super().__init__(parent)
        from blue_book_engine.tokenization import key
        self.setWindowTitle('Review import conflicts')
        self.incoming=preview.conflicts
        self.decisions={}
        by_id={r.identifier:r for r in (*existing,*preview.new)}
        by_phrase={key(r.phrase):r for r in (*existing,*preview.new)}
        self.previous=[]
        for rule in self.incoming:
            old=by_id.get(rule.identifier) or by_phrase.get(key(rule.phrase))
            self.previous.append(old)
            by_id[rule.identifier]=rule
            by_phrase[key(rule.phrase)]=rule
        layout=QVBoxLayout(self)
        self.page=QSpinBox()
        self.page.setRange(1,len(self.incoming))
        self.page.setSuffix(f' of {len(self.incoming)}')
        self.page.setAccessibleName('Conflict number')
        layout.addWidget(self.page)
        row=QHBoxLayout()
        self.details=[]
        for title in ('Existing','Incoming'):
            column=QVBoxLayout()
            column.addWidget(QLabel(title))
            view=QPlainTextEdit()
            view.setReadOnly(True)
            column.addWidget(view)
            row.addLayout(column)
            self.details.append(view)
        layout.addLayout(row)
        self.choice=QComboBox()
        self.choice.addItems(['Keep existing','Use incoming'])
        layout.addWidget(self.choice)
        self.choice.currentIndexChanged.connect(self.decide)
        self.page.valueChanged.connect(self.display)
        for label,callback in [('Import with these decisions',self.accept),('Cancel',self.reject)]:
            button=QPushButton(label)
            button.clicked.connect(callback)
            layout.addWidget(button)
        self.display(1)

    def decide(self,choice):
        self.decisions[self.page.value()-1]=bool(choice)

    def display(self,page):
        i=page-1
        for view,rule in zip(self.details,(self.previous[i],self.incoming[i])):
            view.setPlainText(export_rules([rule]) if rule else '')
        self.choice.setCurrentIndex(int(self.decisions.get(i,False)))


class EditorialDialog(QDialog):
    def __init__(self,settings,parent=None):
        super().__init__(parent);self.settings=settings;self.setWindowTitle('Editorial rules and profiles');self.resize(800,650)
        self.rules=list(settings.engine_config().custom_rules)
        layout=QVBoxLayout(self)
        row=QHBoxLayout();self.profiles=QComboBox()
        self.profile_data=list(built_in_profiles())
        try:
            saved=json.loads(settings.store.value('editorial/profiles','[]'))
            if not isinstance(saved,list):raise ValueError('Expected profile list')
            for value in saved:
                try:self.profile_data.append(EditorialProfile.loads(value))
                except (ValueError,TypeError,KeyError):pass
        except (ValueError,TypeError):pass
        self.profiles.addItems([p.name+(' (built-in)' if p.built_in else '') for p in self.profile_data]);row.addWidget(self.profiles)
        for label,callback in [('Apply',self.apply_profile),('Save as…',self.save_profile),('Delete',self.delete_profile),('Import profile',self.import_profile),('Export profile',self.export_profile),('Rename',self.rename_profile)]:
            b=QPushButton(label);b.clicked.connect(callback);row.addWidget(b)
        layout.addLayout(row)
        settings_button=QPushButton('Dictionaries, matching and thresholds…');settings_button.clicked.connect(self.edit_options);layout.addWidget(settings_button)
        self.search=QLineEdit();self.search.setPlaceholderText('Search rules, explanations and groups');self.search.textChanged.connect(self.refresh);layout.addWidget(self.search)
        self.list=QListWidget();self.list.currentRowChanged.connect(self.select);layout.addWidget(self.list)
        self.fields={};form=QFormLayout();container=QDialog();container.setLayout(form)
        for name in ('name','phrase','replacement','explanation','inflections','exceptions','group'):
            widget=QLineEdit();widget.setAccessibleName(name.replace('_',' '));form.addRow(name.replace('_',' ').title(),widget);self.fields[name]=widget
        for name,values in [('rule_type',['match','repetition']),('severity',['suggestion','warning','error']),('window_unit',['words','sentences']),('capitalization',['explicit','match'])]:
            widget=QComboBox();widget.addItems(values);widget.setAccessibleName(name);form.addRow(name.replace('_',' ').title(),widget);self.fields[name]=widget
        for name in ('enabled','case_sensitive','whole_word','narration','dialogue','inflection_matching'):
            widget=QCheckBox(name.replace('_',' ').title());form.addRow(widget);self.fields[name]=widget
        for name in ('max_occurrences','window_size'):
            widget=QSpinBox();widget.setRange(1,100000);widget.setAccessibleName(name);form.addRow(name.replace('_',' ').title(),widget);self.fields[name]=widget
        scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setWidget(container);layout.addWidget(scroll)
        advanced=QCheckBox('Advanced JSON representation');layout.addWidget(advanced)
        self.definition=QPlainTextEdit();self.definition.hide();advanced.toggled.connect(self.definition.setVisible);layout.addWidget(self.definition)
        self.advanced=advanced
        for widget in self.fields.values():
            signal=widget.textChanged if isinstance(widget,QLineEdit) else widget.currentTextChanged if isinstance(widget,QComboBox) else widget.toggled if isinstance(widget,QCheckBox) else widget.valueChanged
            signal.connect(self.form_changed)
        self.loading_form=False
        row=QHBoxLayout()
        for label,callback in [('New',self.new),('Save edit',self.save),('Duplicate',self.duplicate),('Delete',self.delete),('Import…',self.import_rules),('Export…',self.export_rules)]:
            b=QPushButton(label);b.clicked.connect(callback);row.addWidget(b)
        layout.addLayout(row)
        self.sample=QPlainTextEdit();self.sample.setPlaceholderText('Sample text for testing saved rules');self.sample.setMaximumHeight(85);layout.addWidget(self.sample)
        b=QPushButton('Test rules on sample');b.clicked.connect(self.test_sample);layout.addWidget(b)
        self.result=QLabel();self.result.setWordWrap(True);layout.addWidget(self.result)
        close=QPushButton('Close');close.clicked.connect(self.accept);layout.addWidget(close);self.refresh()

    def persist(self): self.settings.save_editorial('editorial/custom',export_rules(self.rules))
    def refresh(self,*_):
        self.list.clear();term=self.search.text().casefold();self.visible=[r for r in self.rules if term in (r.name+' '+r.phrase+' '+r.explanation+' '+r.group).casefold()]
        self.list.addItems([('✓ ' if r.enabled else '○ ')+r.name+' — '+r.phrase+' ['+r.group+']' for r in self.visible])
    def selected(self):
        i=self.list.currentRow();return self.visible[i] if 0<=i<len(self.visible) else None
    def select(self,*_):
        r=self.selected()
        if r:
            self.loading_form=True
            from dataclasses import asdict
            for name,widget in self.fields.items():
                value=getattr(r,name)
                if isinstance(widget,QLineEdit):widget.setText('; '.join(value) if isinstance(value,tuple) else value or '')
                elif isinstance(widget,QComboBox):widget.setCurrentText(value)
                elif isinstance(widget,QCheckBox):widget.setChecked(value)
                else:widget.setValue(value)
            self.loading_form=False
            self.definition.setPlainText(json.dumps(asdict(r),ensure_ascii=False,indent=2))
    def form_changed(self,*_):
        if self.loading_form:return
        r=self.selected()
        if not r:return
        from dataclasses import asdict
        data=asdict(r)
        for name,widget in self.fields.items():
            value=widget.text() if isinstance(widget,QLineEdit) else widget.currentText() if isinstance(widget,QComboBox) else widget.isChecked() if isinstance(widget,QCheckBox) else widget.value()
            if name in ('exceptions','inflections'):value=tuple(x.strip() for x in value.split(';') if x.strip())
            if name=='replacement' and not value:value=None
            data[name]=value
        self.definition.setPlainText(json.dumps(data,ensure_ascii=False,indent=2))

    def new(self):
        self.rules.append(CustomRule.create('example'));self.persist();self.refresh();self.list.setCurrentRow(self.list.count()-1)
    def save(self):
        try:
            r=CustomRule(**json.loads(self.definition.toPlainText()));old=self.selected()
            if old and r.identifier!=old.identifier: raise ValueError('Permanent rule IDs cannot be edited')
            self.rules=[r if x==old else x for x in self.rules];self.persist();self.refresh()
        except (ValueError,TypeError) as e:
            message=str(e)
            self.result.setText(message)
            for name,widget in self.fields.items():
                if name in message.lower():
                    widget.setAccessibleDescription(message)
                    widget.setFocus()
                    break
    def duplicate(self):
        r=self.selected()
        if r:
            from uuid import uuid4
            self.rules.append(replace(r,identifier='custom.'+uuid4().hex,name=r.name+' copy'));self.persist();self.refresh()
    def delete(self):
        r=self.selected()
        if r:self.rules.remove(r);self.persist();self.refresh()
    def import_rules(self):
        path,_=QFileDialog.getOpenFileName(self,'Import JSON rules or pipe vocabulary')
        if not path:return
        try:
            from pathlib import Path
            if Path(path).stat().st_size>4_000_000:raise ValueError('Import exceeds 4 MB')
            text=Path(path).read_text(encoding='utf-8-sig')
            if not text.lstrip().startswith(('{','[')):text=export_rules([CustomRule.create(k,replacement=v) for k,v in read_mappings(text).items()])
            p=preview_import(text,self.rules)
            self.result.setText(f'New {len(p.new)}, duplicate {len(p.duplicates)}, conflicts/modifications {len(p.conflicts)}, invalid {len(p.invalid)}')
            if p.invalid: raise ValueError('\n'.join(p.invalid))
            if len(p.conflicts)>1:
                inspector=ConflictInspector(self.rules,p,self)
                if inspector.exec()!=QDialog.DialogCode.Accepted:return
                accepted=tuple(r for i,r in enumerate(p.conflicts) if inspector.decisions.get(i))
                self.rules=list(merge_rules(self.rules,replace(p,conflicts=accepted),'merge'))
                self.persist()
                self.refresh()
                return
            details=[]
            for incoming in p.conflicts:
                old=next((r for r in self.rules if r.identifier==incoming.identifier or r.phrase.casefold()==incoming.phrase.casefold()),None)
                details.append('Existing: '+export_rules([old])+'Incoming: '+export_rules([incoming]) if old else 'Incoming: '+export_rules([incoming]))
            policy,ok=QInputDialog.getItem(self,'Import preview',self.result.text()+'\n'+'\n'.join(details),['skip','merge','replace'],0,False)
            if ok:self.rules=list(merge_rules(self.rules,p,policy));self.persist();self.refresh()
        except (OSError,ValueError) as e:self.result.setText(str(e))
    def export_rules(self):
        path,_=QFileDialog.getSaveFileName(self,'Export version 1 JSON rules')
        if path:
            from pathlib import Path
            Path(path).write_text(export_rules(self.rules),encoding='utf-8')
    def test_sample(self):
        from blue_book_engine.fiction import FictionAnalyzer
        from blue_book_engine import CheckConfig,Category
        from blue_book_engine.fiction_document import FictionDocument
        config=replace(self.settings.engine_config(),enabled_categories=frozenset({Category.STYLE}),custom_rules=tuple(self.rules))
        session=FictionDocument(config)
        text=self.sample.toPlainText()
        fs=session.update(text)
        from blue_book_engine.repetition import observations
        session.index.candidate_config=None
        trace=[]
        observations(session.index,session.blocks,config,trace=trace)
        crossed={(f.rule_id,*f.related_locations[-1]) for f in fs if f.related_locations}
        counts=[]
        for rid,a,b,exception in trace:
            status='exempt ('+exception+')' if exception else 'counted'
            if (rid,a,b) in crossed:status+=' — threshold crossed'
            counts.append(f'{rid} {a}:{b} {text[a:b]} — {status}')
        from blue_book_engine.editorial import CustomMatcher
        prevented=[];text=self.sample.toPlainText()
        for r in self.rules:
            if not r.exceptions:continue
            actual={(a,b) for _,a,b in CustomMatcher((r,)).matches(text)}
            for _,a,b in CustomMatcher((replace(r,exceptions=()),)).matches(text):
                if (a,b) not in actual:prevented.append(f'{a}:{b} {text[a:b]} — exception prevented match: '+', '.join(r.exceptions))
        self.result.setText('\n'.join([*(f'{f.start}:{f.end} {f.rule_name}: {f.original_text} — {f.explanation} Replacements: {f.corrections}' for f in fs),*prevented,*counts]) or 'No matches')
    def store_profiles(self): self.settings.save_editorial('editorial/profiles',json.dumps([p.dumps() for p in self.profile_data if not p.built_in]))
    def apply_profile(self):
        self.settings.apply_profile(self.profile_data[self.profiles.currentIndex()]);self.rules=list(self.settings.engine_config().custom_rules);self.refresh();self.result.setText('Profile applied. Close to refresh editor controls.')
    def save_profile(self):
        name,ok=QInputDialog.getText(self,'Save profile','New profile name')
        if not ok or not name.strip():return
        if any(p.name==name for p in self.profile_data):self.result.setText('Choose a unique name');return
        cfg=self.settings.engine_config()
        from dataclasses import fields
        options={f.name:getattr(cfg,f.name) for f in fields(cfg) if f.name not in ('rule_overrides','custom_rules')}
        options['enabled_categories']=[x.value for x in cfg.enabled_categories]
        p=EditorialProfile(name,dict(cfg.rule_overrides),options,tuple(self.rules));self.profile_data.append(p);self.profiles.addItem(name);self.store_profiles()
    def delete_profile(self):
        i=self.profiles.currentIndex()
        if self.profile_data[i].built_in:self.result.setText('Built-in defaults cannot be deleted; save a copy to modify.');return
        self.profile_data.pop(i);self.profiles.removeItem(i);self.store_profiles()
    def import_profile(self):
        path,_=QFileDialog.getOpenFileName(self,'Import profile')
        if not path:return
        try:
            from pathlib import Path
            if Path(path).stat().st_size>4_000_000:raise ValueError('Import exceeds 4 MB')
            p=EditorialProfile.loads(Path(path).read_text(encoding='utf-8-sig'))
            if any(x.name==p.name for x in self.profile_data):raise ValueError('Profile name already exists; rename before import')
            self.profile_data.append(p);self.profiles.addItem(p.name);self.store_profiles()
        except (ValueError,OSError,TypeError) as e:self.result.setText(str(e))
    def export_profile(self):
        path,_=QFileDialog.getSaveFileName(self,'Export profile')
        if path:
            from pathlib import Path
            Path(path).write_text(self.profile_data[self.profiles.currentIndex()].dumps(),encoding='utf-8')

    def rename_profile(self):
        i=self.profiles.currentIndex();p=self.profile_data[i]
        if p.built_in:self.result.setText('Save a copy to rename a built-in profile.');return
        name,ok=QInputDialog.getText(self,'Rename profile','New name',text=p.name)
        if ok and name.strip() and not any(x.name==name for x in self.profile_data):
            self.profile_data[i]=p.duplicate(name);self.profiles.setItemText(i,name);self.store_profiles()

    def edit_options(self):
        from dataclasses import replace
        from pathlib import Path
        cfg=self.settings.engine_config()
        choices=['filter_words','weasel_words','filler_words','redundant_phrases','contractions','style_exclusions','repetition_ignored','repetition_terminology','repetition_expressions']
        name,ok=QInputDialog.getItem(self,'Editable dictionary','Choose a local dictionary',choices,0,False)
        if not ok:return
        value=getattr(cfg,name)
        text=''.join(k+'|'+v+'\n' for k,v in value.items()) if isinstance(value,dict) else '\n'.join(value)
        dialog=QDialog(self);dialog.setWindowTitle(name);layout=QVBoxLayout(dialog);editor=QPlainTextEdit(text);layout.addWidget(editor)
        def imported():
            path,_=QFileDialog.getOpenFileName(dialog,'Preview dictionary import')
            if path:editor.setPlainText(Path(path).read_text(encoding='utf-8-sig'))
        def exported():
            path,_=QFileDialog.getSaveFileName(dialog,'Export dictionary')
            if path:Path(path).write_text(editor.toPlainText(),encoding='utf-8')
        for title,callback in [('Import into preview…',imported),('Export…',exported),('Apply preview',dialog.accept),('Cancel',dialog.reject)]:
            b=QPushButton(title);b.clicked.connect(callback);layout.addWidget(b)
        if dialog.exec()==QDialog.DialogCode.Accepted:
            try:
                value=read_mappings(editor.toPlainText()) if name=='contractions' else tuple(x.strip() for x in editor.toPlainText().splitlines() if x.strip())
                replace(cfg,**{name:value})
                options=json.loads(self.settings.store.value('editorial/options','{}'));options[name]=value;self.settings.save_editorial('editorial/options',json.dumps(options))
            except (ValueError,TypeError) as e:self.result.setText(str(e))


class StatisticsDialog(QDialog):
    def __init__(self,window):
        super().__init__(window);self.setWindowTitle('Document statistics (estimates)');self.resize(420,430)
        layout=QVBoxLayout(self);self.result=QPlainTextEdit();self.result.setReadOnly(True);layout.addWidget(self.result)
        self.result.setPlainText('Calculating locally… Counts reflect currently enabled findings, not writing quality.')
        from .workers import FileJob
        from blue_book_engine.statistics import document_statistics
        self.job=FileJob(document_statistics,window.editor.snapshot(),tuple(f for _,f in window.checking.findings()))
        self.job.signals.done.connect(self.finished);window.pool.start(self.job)
    def finished(self,result,error):self.result.setPlainText(str(error) if error else json.dumps(result,indent=2))
