"""Reproducible Stage 6 measurements; real event processing, no compositor latency claim."""
import json
import os
from pathlib import Path
import statistics
import sys
import tempfile
import time
import platform
import subprocess
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import psutil



def summary(samples):
    ordered = sorted(samples)
    return dict(median=statistics.median(samples), p95=ordered[min(len(ordered)-1,int(len(ordered)*.95))],
                p99=ordered[min(len(ordered)-1,int(len(ordered)*.99))], max=max(samples), samples=len(samples))


def child(size, mode):
    from PySide6.QtCore import QSettings
    from PySide6.QtGui import QTextCursor
    from PySide6.QtWidgets import QApplication
    from PySide6.QtTest import QTest
    from blue_book.gui.window import MainWindow
    from blue_book.settings import Settings
    from blue_book.files import LoadedFile
    from blue_book_engine import Category

    enabled = mode != "off"
    started = time.perf_counter()
    app = QApplication(['Blue_Book'])
    with tempfile.TemporaryDirectory() as temp:
        settings = Settings(QSettings(temp+'/settings.ini', QSettings.IniFormat))
        settings.store.setValue('spelling/personal_path', temp+'/personal.json')
        settings.set_category(Category.SPELLING, mode in ("spelling","all"))
        settings.set_category(Category.COMMAS, mode in ("commas","combined","all"))
        settings.set_category(Category.PUNCTUATION, mode in ("punctuation","combined","all"))
        settings.set_category(Category.GRAMMAR, mode in ("grammar","combined","all"))
        settings.set_category(Category.DIALOGUE,mode in ('dialogue','fiction','all','general','strict','author'))
        settings.set_category(Category.STYLE,mode in ('style','fiction','all','general','strict','author'))
        if mode in ('general','strict','author'):
            from blue_book_engine.editorial import built_in_profiles
            settings.apply_profile(built_in_profiles()[('general','strict','author').index(mode)])
            for category in Category: settings.set_category(category,True)
        if mode in ('style','fiction','all'):
            import json as json_local
            settings.store.setValue('editorial/options',json_local.dumps({'style_observations':True}))
            from blue_book_engine.catalog import STYLE_RULES
            for rule in STYLE_RULES: settings.store.setValue('rules/'+rule.identifier,True)
        window = MainWindow(settings)
        window.show()
        app.processEvents()
        process = psutil.Process()
        result = dict(words=size, mode=mode, qt_platform=app.platformName(),
            inside_startup_ms=(time.perf_counter()-started)*1000)
        def pump_until(predicate, timeout=240):
            limit = time.perf_counter()+timeout
            while not predicate():
                assert time.perf_counter()<limit, 'measurement timed out'
                app.processEvents()
                time.sleep(.001)
        c = window.checking
        def settled():
            return all(not x.active and not x.dirty and not x.timer.isActive() for x in (c,c.grammar))
        pump_until(settled)
        tracked = [process]
        last_tree_refresh = [0.0]
        def process_tree():
            now = time.perf_counter()
            if now-last_tree_refresh[0] > .25:
                tracked[:] = [process]+process.children(recursive=True)
                last_tree_refresh[0] = now
            return [p for p in tracked if p.is_running()]
        rss = lambda: sum(p.memory_info().rss for p in process_tree())/1024**2
        cpu = lambda: sum(sum(p.cpu_times()[:2]) for p in process_tree())
        result['idle_rss_mib'] = rss()
        start, cpu_start = time.perf_counter(), cpu()
        while time.perf_counter()-start < 2:
            app.processEvents()
            time.sleep(.01)
        result['idle_cpu_percent'] = (cpu()-cpu_start)/(time.perf_counter()-start)*100
        # Exactly 25 whitespace-delimited fiction-like words per paragraph.
        paragraph = '“The quiet forest seemed strange tonight” she whispered. John watched the distant window, wondering whether his freind would return before the rain began again today.\n'
        assert len(paragraph.split()) == 25
        text = paragraph*(size//25)
        first = []
        def visible_findings():
            if first: return
            block = window.editor.firstVisibleBlock()
            while block.isValid():
                if window.editor.blockBoundingGeometry(block).translated(window.editor.contentOffset()).top() > window.editor.viewport().height(): break
                if getattr(block.userData(), 'findings', None):
                    first.append(time.perf_counter())
                    return
                block = block.next()
        c.findingsChanged.connect(visible_findings)
        start, cpu_start = time.perf_counter(), cpu()
        window.editor.load(LoadedFile(text, ()))
        result['load_ms'] = (time.perf_counter()-start)*1000
        peak = rss()
        while not settled():
            app.processEvents()
            peak = max(peak, rss())
            assert time.perf_counter()-start < 240
            time.sleep(.001)
        elapsed = time.perf_counter()-start
        result.update(initial_analysis_including_load_ms=elapsed*1000,
            first_visible_ms=(first[0]-start)*1000 if first else None,
            analysis_cpu_percent=(cpu()-cpu_start)/elapsed*100,
            analysis_peak_rss_mib=peak, loaded_rss_mib=rss(), findings=sum(1 for _ in c.findings()))
        # Dirty one block; include configured debounce in end-to-end measurement.
        window.editor.moveCursor(QTextCursor.MoveOperation.Start)
        start = time.perf_counter()
        QTest.keyClicks(window.editor, 'mispelled ')
        dispatched = []
        while not settled():
            if any(x.active for x in (c,c.grammar)) and not dispatched:
                dispatched.append(time.perf_counter())
            app.processEvents()
            time.sleep(.001)
        result['incremental_including_debounce_ms'] = (time.perf_counter()-start)*1000
        result['incremental_after_dispatch_ms'] = (time.perf_counter()-dispatched[0])*1000 if dispatched else None
        times = []
        # Trigger a fresh background pass and type during it. Revisions must supersede it.
        c.configure()
        app.processEvents()
        for i in range(100):
            t = time.perf_counter()
            QTest.keyClicks(window.editor, 'x')
            app.processEvents()
            times.append((time.perf_counter()-t)*1000)
            time.sleep(.005)
        result['typing_during_analysis_ms'] = summary(times)
        pump_until(settled)
        times = []
        bar = window.editor.verticalScrollBar()
        for i in range(60):
            t = time.perf_counter()
            bar.setValue(int(bar.maximum()*i/59))
            app.processEvents()
            times.append((time.perf_counter()-t)*1000)
        result['scroll_ms'] = summary(times)
        if enabled and any(c.findings()):
            block, finding = next(c.findings())
            t = time.perf_counter()
            menu = c.show_finding(block, finding)
            app.processEvents()
            result['popup_shell_ms'] = (time.perf_counter()-t)*1000
            pump_until(lambda: not any(a.text() == 'Loading suggestions…' for a in menu.actions()))
            result['popup_with_suggestions_ms'] = (time.perf_counter()-t)*1000
            menu.close()
        before = c.jobs_started+c.grammar.jobs_started
        settings.set_category(Category.SPELLING, False)
        settings.set_category(Category.COMMAS, False)
        settings.set_category(Category.PUNCTUATION, False)
        settings.set_category(Category.GRAMMAR, False)
        settings.set_category(Category.DIALOGUE,False)
        settings.set_category(Category.STYLE,False)
        c.configure()
        QTest.keyClicks(window.editor, 'hello')
        t = time.perf_counter()
        while time.perf_counter()-t<.4:
            app.processEvents()
            time.sleep(.01)
        result['jobs_while_disabled'] = c.jobs_started+c.grammar.jobs_started-before
        if c.grammar.punctuation_analyzer:
            a=c.grammar.punctuation_analyzer
            result['punctuation_cache'] = dict(hits=a.hits, misses=a.misses, entries=len(a.cache))
        if c.grammar.comma_analyzer:
            parser = c.grammar.comma_analyzer.parser
            result['parser'] = dict(initialization_ms=parser.initialization_ms,cache_hits=parser.hits,cache_misses=parser.misses)
        window.editor.document().setModified(False)
        window.close()
        print(json.dumps(result), flush=True)

if __name__ == '__main__':
    if '--child' in sys.argv:
        child(int(sys.argv[2]), sys.argv[3])
    else:
        results = []
        for size in (1000,10000,50000,100000):
            for enabled in ('off','spelling','dialogue','style','fiction','combined','all','general','strict','author'):
                output = subprocess.check_output([sys.executable,__file__,'--child',str(size),enabled], text=True)
                results.append(json.loads(output))
                print(size, enabled, flush=True)
        target = ROOT/'artifacts/performance-stage6.json'
        target.write_text(json.dumps(dict(platform=platform.platform(), python=platform.python_version(),
            cpu=subprocess.check_output(['lscpu'], text=True), ram_gib=psutil.virtual_memory().total/1024**3,
            measurements=results), indent=2)+'\n')
        print(target)
