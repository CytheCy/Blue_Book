"""Debounced lowest-priority document observations and optional live statistics."""
from dataclasses import replace
from threading import Event
from PySide6.QtCore import QObject, QTimer, QThreadPool, Signal
from PySide6.QtWidgets import QDockWidget, QPlainTextEdit
from PySide6.QtGui import QTextCursor
from blue_book_engine import Category, to_qt_position
from blue_book_engine.fiction_document import FictionDocument
from blue_book_engine.repetition import IDS, observations
from .checking import Job
import json

class DocumentAnalysis(QObject):
    statisticsReady=Signal(object)
    def __init__(self,window):
        super().__init__(window);self.window=window;self.session=FictionDocument();self.pool=QThreadPool(self);self.pool.setMaxThreadCount(1)
        self.active=None;self.closed=False;self.epoch=0;self.cancel=Event();self.stats_visible=False;self.document_ids=set(IDS);self.installed=False;self.accepted_revision=-1;self.accepted_text=None
        self.timer=QTimer(self);self.timer.setSingleShot(True);self.timer.timeout.connect(self.dispatch)
        window.editor.document().contentsChanged.connect(self.schedule)
        window.sidebar.configurationChanged.connect(self.schedule)
        window.checking.findingsChanged.connect(self.schedule)
        self.schedule()
    def schedule(self):
        self.epoch+=1;self.cancel.set();self.timer.start(600)
    def needed(self,c):
        return Category.STYLE in c.enabled_categories and (any(c.rule_overrides.get(r,False) for r in IDS) or any(r.enabled and r.rule_type=='repetition' and c.rule_overrides.get(r.identifier,True) for r in c.custom_rules))
    def dispatch(self):
        if self.closed or self.active:return
        c=self.window.checking
        if any(x.active or x.dirty or x.timer.isActive() for x in (c,c.grammar)):
            self.timer.start(200);return
        cfg=self.window.settings.engine_config()
        if not self.needed(cfg) and not self.stats_visible:
            if self.installed:self.install([])
            if self.session.blocks:
                self.session = FictionDocument()
            self.accepted_text = None
            self.accepted_revision = -1
            return
        text=self.window.editor.snapshot();epoch=self.epoch;self.cancel=cancel=Event()
        want_stats=self.stats_visible
        current=tuple(f for _,f in c.findings() if not self.is_document(f)) if want_stats else ()
        def work():
            # The indexing session executes no local rules and never parses.
            self.session.configure(replace(cfg,enabled_categories=frozenset()))
            self.session.update(text,cancelled=cancel.is_set)
            if Category.STYLE not in cfg.enabled_categories and getattr(self.session.index, 'candidate_cache', None):
                self.session.index.reset_repetition()
            fs=observations(self.session.index,self.session.blocks,cfg,cancel.is_set)
            fs=[replace(f,original_text=text[f.start:f.end]) for f in fs]
            stats=self.session.index.snapshot(current+tuple(fs)) if want_stats else None
            return fs,stats
        job=Job(work);self.active=job
        job.signals.done.connect(lambda result,error:self.finished(epoch,result,error));self.pool.start(job,-1)
    def is_document(self,f):
        return f.rule_id in self.document_ids
    def finished(self,epoch,result,error):
        self.active=None
        if self.closed:return
        if epoch!=self.epoch:self.timer.start(600);return
        if error:self.window.statusBar().showMessage(str(error),10000);return
        fs,stats=result;self.install(fs)
        if stats is not None and self.stats_visible:self.statisticsReady.emit(stats)
    def install(self,findings):
        self.installed=bool(findings)
        self.accepted_revision=self.window.editor.document().revision()
        editor=self.window.editor;doc=editor.document();text=editor.snapshot();self.accepted_text=text;by_block={}
        # Map code points to block-local ranges in one ordered walk. Qt block
        # positions count UTF-16 units and cannot index a Python string.
        ordered=iter(sorted(findings,key=lambda f:f.start))
        finding=next(ordered,None)
        block=doc.begin()
        base=0
        self.blocks_repainted=0
        while block.isValid():
            local=[]
            content=block.text()
            while finding is not None and finding.start<=base+len(content):
                local.append(replace(finding,start=finding.start-base,end=finding.end-base,
                    related_locations=tuple((a-base,b-base) for a,b in finding.related_locations)))
                finding=next(ordered,None)
            data=block.userData()
            if local or data and any(self.is_document(f) for f in data.findings):
                data=self.window.checking.data(block)
                old=[f for f in data.findings if self.is_document(f)]
                if old!=local:
                    data.findings=[f for f in data.findings if not self.is_document(f)]+local
                    data.ranges=[r for r in data.ranges if not self.is_document(r[2])]
                    data.ranges.extend((to_qt_position(content,f.start),to_qt_position(content,f.end),f) for f in local)
                    self.window.checking.highlighter.rehighlightBlock(block)
                    self.blocks_repainted+=1
            base+=len(content)+1
            block=block.next()
        self.document_ids = IDS | {f.rule_id for f in findings}

    def shutdown(self):
        self.closed=True;self.cancel.set();self.timer.stop();self.pool.waitForDone()

class StatisticsPanel(QDockWidget):
    def __init__(self,window):
        super().__init__('Live document statistics (estimates)',window);self.setObjectName('liveStatistics')
        self.result=QPlainTextEdit();self.result.setReadOnly(True);self.result.setAccessibleName('Live estimated document statistics');self.setWidget(self.result)
        self.visibilityChanged.connect(self.visibility)
        window.document_analysis.statisticsReady.connect(lambda stats:self.result.setPlainText(json.dumps(stats,indent=2)))
    def visibility(self,visible):
        service=self.parent().document_analysis;service.stats_visible=visible;service.schedule()
