"""Targeted final-build edit, feedback, cancellation, and lifecycle probes."""
import json
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path
from threading import Event

import psutil

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def engine():
    from blue_book_engine import Category,CheckConfig
    from blue_book_engine.fiction_document import FictionDocument
    cfg=CheckConfig(frozenset({Category.STYLE}),{'style.repetition':True},
                    style_observations=True,repetition_exclude_names=False)
    results=[]
    for varied in (False,True):
        lines=[]
        words=0
        while words<100000:
            i=len(lines)
            line=(f'At station {i}, the keeper records a different tide. “Wait,” she says. The lantern shines beyond pier {i}.' if varied else
                  'The lantern lights the passage. “Come,” she says. The river flows beyond the gate.')
            lines.append(line)
            words+=len(line.split())
        text='\n'.join(lines)
        d=FictionDocument(cfg)
        d.update(text)
        samples=[]
        for i in range(5):
            before=d.index.tokenizations
            start=time.perf_counter()
            d.update(('A new beginning.\n' if i%2==0 else '')+text)
            elapsed=(time.perf_counter()-start)*1000
            samples.append(dict(ms=elapsed,blocks_visited=len(d.blocks),blocks_retokenized=d.index.tokenizations-before,
                                groups_regrouped=d.index.regrouped,parser_calls=d.analyzer.parser.misses))
        results.append(dict(varied=varied,words=words,edits=samples))
    return results


def busy():
    from PySide6.QtCore import QSettings
    from PySide6.QtGui import QTextCursor
    from PySide6.QtWidgets import QApplication
    from blue_book.settings import Settings
    from blue_book.files import LoadedFile
    from blue_book.gui.window import MainWindow
    from blue_book_engine import Category
    from blue_book_engine.fiction import FictionAnalyzer
    from blue_book_engine.editorial import built_in_profiles

    app=QApplication([])
    def pump(predicate,timeout=90):
        limit=time.perf_counter()+timeout
        while not predicate():
            app.processEvents()
            time.sleep(.001)
            if time.perf_counter()>limit:raise RuntimeError('Feedback probe timed out')
    with tempfile.TemporaryDirectory() as temp:
        settings=Settings(QSettings(temp+'/probe.ini',QSettings.IniFormat))
        settings.store.setValue('spelling/personal_path',temp+'/personal.json')
        settings.store.setValue('rules/style.weasel',True)
        settings.store.setValue('rules/style.length',True)
        settings.store.setValue('editorial/options','{"style_observations":true}')
        w=MainWindow(settings)
        w.show()
        c=w.checking
        entered=Event()
        edited=Event()
        yielded=Event()
        original=FictionAnalyzer.check
        def instrument(analyzer,text,cfg,**kw):
            if text.startswith('Long passage') and Category.STYLE in cfg.enabled_categories and not entered.is_set():
                cancelled=kw['cancelled']
                checks=0
                def checkpoint():
                    nonlocal checks
                    checks+=1
                    if checks==5:
                        entered.set()
                        if not edited.wait(15):raise RuntimeError('Edit did not arrive')
                    if cancelled():yielded.set()
                    return cancelled()
                kw['cancelled']=checkpoint
            return original(analyzer,text,cfg,**kw)
        FictionAnalyzer.check=instrument
        target='The machines is running. Perhaps the freind can help.'
        background='Long passage. '+'Perhaps the lamp seems rather dim. '*100
        text='\n'+background
        first={}
        start=None
        def observe():
            if start is None:return
            for f in getattr(w.editor.document().begin().userData(),'findings',()):
                if (f.category==Category.SPELLING and f.original_text=='freind' or
                    f.rule_id=='grammar.agreement' and f.definite or f.rule_id=='style.weasel'):
                    first.setdefault(f.category.value,(time.perf_counter()-start)*1000)
        c.findingsChanged.connect(observe)
        w.editor.load(LoadedFile(text,()))
        pump(entered.is_set)
        start=time.perf_counter()
        w.editor.moveCursor(QTextCursor.Start)
        w.editor.insertPlainText(target)
        edited.set()
        pump(lambda:len(first)==3)
        assert yielded.is_set() and w.editor.snapshot()==target+text
        before=psutil.Process().memory_info().rss
        cycles=[]
        for profile in built_in_profiles()*2:
            settings.apply_profile(profile)
            c.configure()
            pump(lambda:all(not x.active and not x.dirty and not x.timer.isActive() for x in (c,c.grammar)))
            cycles.append(psutil.Process().memory_info().rss/1024**2)
        assert w.editor.snapshot()==target+text
        c.configure()
        app.processEvents()
        active=bool(c.active or c.grammar.active)
        w.editor.document().setModified(False)
        start=time.perf_counter()
        w.close()
        return dict(edit_to_visible_ms=first,obsolete_style_yielded=yielded.is_set(),rss_before_cycles_mib=before/1024**2,
                    six_profile_cycles_rss_mib=cycles,close_while_busy=active,close_ms=(time.perf_counter()-start)*1000)


def paste():
    from PySide6.QtCore import QSettings
    from PySide6.QtWidgets import QApplication
    from blue_book.settings import Settings
    from blue_book.gui.window import MainWindow
    from blue_book_engine import Category
    from blue_book_engine.editorial import CustomRule,export_rules
    app=QApplication([])
    with tempfile.TemporaryDirectory() as temp:
        settings=Settings(QSettings(temp+'/probe.ini',QSettings.IniFormat))
        settings.store.setValue('spelling/personal_path',temp+'/personal.json')
        for c in Category:settings.set_category(c,c in (Category.DIALOGUE,Category.STYLE))
        rules=tuple(CustomRule(f'custom.probe.{i}',f'term{i}',replacement=f'local{i}') for i in range(5000))
        settings.save_editorial('editorial/custom',export_rules(rules))
        w=MainWindow(settings)
        w.show()
        text='\n'.join(['“Wait,” she says. “Come,” he says. “Listen.” The term4999 glows.']*1000)
        # QPlainTextEdit's paste entry point is insertFromMimeData. Use local
        # mime data to leave the physical desktop clipboard intact.
        from PySide6.QtCore import QMimeData
        mime=QMimeData()
        mime.setText(text)
        start=time.perf_counter()
        w.editor.insertFromMimeData(mime)
        paste_ms=(time.perf_counter()-start)*1000
        limit=start+240
        max_dirty=0
        while any(x.active or x.dirty or x.timer.isActive() for x in (w.checking,w.checking.grammar)):
            app.processEvents()
            max_dirty=max(max_dirty,len(w.checking.grammar.dirty))
            if time.perf_counter()>limit:raise RuntimeError('Paste did not settle')
            time.sleep(.002)
        count=sum(f.rule_id=='custom.probe.4999' for _,f in w.checking.findings())
        assert count==1000 and w.editor.snapshot()==text
        result=dict(custom_rules=5000,quotations=3000,paragraphs=1000,paste_ms=paste_ms,
                    settled_ms=(time.perf_counter()-start)*1000,max_dirty=max_dirty,expected_findings=count)
        w.editor.document().setModified(False)
        w.close()
        return result


if __name__=='__main__':
    print(json.dumps({'engine':engine,'busy':busy,'paste':paste}[sys.argv[1]](),indent=2))
