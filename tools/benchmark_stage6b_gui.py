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
                p99=ordered[min(len(ordered)-1,int(len(ordered)*.99))], max=max(samples), samples=len(samples),min=min(samples))


def child(size, mode, *, extended=False):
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
        settings.set_category(Category.SPELLING, mode in ("spelling","all","objective"))
        settings.set_category(Category.COMMAS, mode in ("commas","combined","all","objective"))
        settings.set_category(Category.PUNCTUATION, mode in ("punctuation","combined","all","objective"))
        settings.set_category(Category.GRAMMAR, mode in ("grammar","combined","all","objective"))
        settings.set_category(Category.DIALOGUE,mode in ('dialogue','fiction','all','objective','general','strict','author'))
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
        if extended and mode=='all':
            from blue_book_engine.catalog import COMMA_RULES,PUNCTUATION_RULES,GRAMMAR_RULES,FICTION_RULES
            for rule in (*COMMA_RULES,*PUNCTUATION_RULES,*GRAMMAR_RULES,*FICTION_RULES):
                settings.store.setValue('rules/'+rule.identifier,True)
            for option in ('commas/optional','punctuation/optional','grammar/optional','grammar/probable','grammar/dialogue','grammar/dialogue_reviews'):
                settings.store.setValue(option,True)
            settings.store.setValue('grammar/suppress_uncertain',False)
            settings.store.setValue('commas/suppress_low',False)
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
        memory_samples=[result['idle_rss_mib']]
        if extended:
            from PySide6.QtCore import QTimer
            memory_timer=QTimer(window)
            memory_timer.timeout.connect(lambda:memory_samples.append(rss()))
            memory_timer.start(50)
        # Exactly 25 whitespace-delimited fiction-like words per paragraph.
        paragraph = '“The quiet forest seemed strange tonight” she whispered. John watched the distant window, wondering whether his freind would return before the rain began again today.\n'
        assert len(paragraph.split()) == 25
        text = paragraph*(size//25) if os.environ.get('BLUE_BOOK_CORPUS','repeated')=='repeated' else ''.join(paragraph.replace('John',f'John{i}') for i in range(size//25))
        if extended and os.environ.get('BLUE_BOOK_CORPUS')=='unique':
            templates=(
                'At station {i}, Mira shut the wooden gate and waited beside the empty platform until the last carriage disappeared around the bend before dawn broke.',
                'The keeper of pier {i} lowered his lantern into the water. Somewhere below the boards, a little fish scattered the silver circles in the tide.',
                '“Wait by marker {i},” she said. He kept his eyes on the narrow bridge while she gathered the damp charts and folded them into thirds.',
                'Under arch {i}, cold rain slipped through the stonework. Mara held her coat above the parcel and crossed the square before the bells began again.')
            text=''.join(templates[i%4].format(i=i)+'\n' for i in range(size//25))
            assert len(text.split())==size
        result['corpus']=os.environ.get('BLUE_BOOK_CORPUS','repeated')
        first = [];first_by_category={}
        def visible_findings():
            block = window.editor.firstVisibleBlock()
            while block.isValid():
                if window.editor.blockBoundingGeometry(block).translated(window.editor.contentOffset()).top() > window.editor.viewport().height(): break
                if getattr(block.userData(), 'findings', None):
                    for f in block.userData().findings:first_by_category.setdefault(f.category.value,time.perf_counter())
                    if not first:first.append(time.perf_counter())
                block = block.next()
        c.findingsChanged.connect(visible_findings)
        if extended:
            from dataclasses import asdict
            config=settings.engine_config()
            from blue_book_engine.catalog import COMMA_RULES,PUNCTUATION_RULES,GRAMMAR_RULES,FICTION_RULES
            result['enabled_rules']=[r.identifier for r in (*COMMA_RULES,*PUNCTUATION_RULES,*GRAMMAR_RULES,*FICTION_RULES) if config.is_enabled(r)]
            result['config']=asdict(config)
            result['config']['enabled_categories']=sorted(c.value for c in config.enabled_categories)
            statistics_updates=[]
            window.show_statistics()
            snapshot=window.document_analysis.session.index.snapshot
            refresh_samples=[]
            def timed_snapshot(findings):
                tick=time.perf_counter()
                values=snapshot(findings)
                refresh_samples.append((time.perf_counter()-tick)*1000)
                return values
            window.document_analysis.session.index.snapshot=timed_snapshot
            window.document_analysis.statisticsReady.connect(lambda stats:statistics_updates.append(time.perf_counter()))
            app.processEvents()
            statistics_updates.clear()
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
        result['first_by_category_ms']={k:(v-start)*1000 for k,v in first_by_category.items()}
        def wait_document():
            nonlocal peak
            predicate=lambda: settled() and statistics_updates and window.document_analysis.accepted_text==window.editor.snapshot()
            limit=time.perf_counter()+600
            while not predicate():
                app.processEvents()
                peak=max(peak,rss())
                if time.perf_counter()>limit:raise RuntimeError('Document service timed out')
                time.sleep(.002)
        if extended:
            wait_document()
            result['end_to_end_load_ms']=(statistics_updates[-1]-start)*1000
            result['statistics_after_paragraph_ms']=max(0,result['end_to_end_load_ms']-elapsed*1000)
            statistics_updates.clear()
        # Dirty one block; include configured debounce in end-to-end measurement.
        window.editor.moveCursor(QTextCursor.MoveOperation.Start)
        if extended:
            session=window.document_analysis.session
            tokens_before=session.index.tokenizations
            parsed_before=c.grammar.comma_analyzer.parser.misses if c.grammar.comma_analyzer else 0
            analyzed_before=[x.blocks_analyzed for x in (c,c.grammar)]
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
        if extended:
            wait_document()
            result['end_to_end_edit_ms']=(statistics_updates[-1]-start)*1000
            result['retokenized_blocks']=session.index.tokenizations-tokens_before
            result['parser_miss_delta']=(c.grammar.comma_analyzer.parser.misses if c.grammar.comma_analyzer else 0)-parsed_before
            result['spelling_and_objective_blocks_checked']=[x.blocks_analyzed-n for x,n in zip((c,c.grammar),analyzed_before)]
            result['document_blocks']=len(window.document_analysis.session.blocks)
            result['document_groups_regrouped']=getattr(window.document_analysis.session.index,'regrouped',0)
            result['document_blocks_repainted']=window.document_analysis.blocks_repainted
        times = []
        # Trigger a fresh background pass and type during it. Revisions must supersede it.
        c.configure()
        app.processEvents()
        max_dirty=0
        if extended:
            # The RSS timer runs on the GUI thread. Discover and sample the
            # process tree between timed edits so OS instrumentation is excluded.
            memory_timer.stop()
            next_sample = time.perf_counter()
            typing_memory_samples = []
        for i in range(100):
            t = time.perf_counter()
            QTest.keyClicks(window.editor, 'x')
            app.processEvents()
            times.append((time.perf_counter()-t)*1000)
            if extended:
                now = time.perf_counter()
                if now >= next_sample:
                    memory_samples.append(rss())
                    typing_memory_samples.append((i, (time.perf_counter()-now)*1000))
                    next_sample = now + memory_timer.interval()/1000
                max_dirty=max(max_dirty,len(c.dirty),len(c.grammar.dirty))
                assert max_dirty<=window.editor.document().blockCount()
            time.sleep(.005)
        result['typing_during_analysis_ms'] = summary(times)
        if extended:
            memory_timer.start()
            result['typing_rss_sample_event_and_ms'] = typing_memory_samples
            result['edit_event_ms']=times
            result['max_dirty_blocks']=max_dirty
        pump_until(settled)
        times = []
        bar = window.editor.verticalScrollBar()
        for i in range(60):
            t = time.perf_counter()
            bar.setValue(int(bar.maximum()*i/59))
            app.processEvents()
            times.append((time.perf_counter()-t)*1000)
        result['scroll_ms'] = summary(times)
        if extended:
            wait_document()
            result['peak_sampled_tree_mib']=max(peak,rss())
        if enabled and any(c.findings()):
            block, finding = next(c.findings())
            t = time.perf_counter()
            menu = c.show_finding(block, finding)
            app.processEvents()
            result['popup_shell_ms'] = (time.perf_counter()-t)*1000
            pump_until(lambda: c.popup is not menu or not any(a.text() == 'Loading suggestions…' for a in menu.actions()))
            if c.popup is menu:
                result['popup_with_suggestions_ms'] = (time.perf_counter()-t)*1000
                menu.close()
        if extended and mode in ('general','author','strict') and size==1000:
            statistics_updates.clear()
            switch=time.perf_counter()
            settings.apply_profile(built_in_profiles()[1 if mode!='strict' else 2])
            c.configure()
            wait_document()
            result['profile_switch_reanalysis_ms']=(time.perf_counter()-switch)*1000
        before = c.jobs_started+c.grammar.jobs_started
        settings.set_category(Category.SPELLING, False)
        settings.set_category(Category.COMMAS, False)
        settings.set_category(Category.PUNCTUATION, False)
        settings.set_category(Category.GRAMMAR, False)
        settings.set_category(Category.DIALOGUE,False)
        settings.set_category(Category.STYLE,False)
        c.configure()
        if extended:
            from blue_book_engine import from_qt_position
            before_disabled=window.editor.snapshot()
            assert before_disabled=='mispelled '+('x'*100)+text
            cursor=window.editor.textCursor()
            lo=from_qt_position(before_disabled,cursor.selectionStart())
            hi=from_qt_position(before_disabled,cursor.selectionEnd())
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
        if extended:
            memory_timer.stop()
            result['peak_sampled_tree_mib']=max(result['peak_sampled_tree_mib'],*memory_samples)
            result['memory_sample_count']=len(memory_samples)
            result['statistics_computation_ms']=refresh_samples
            assert window.editor.snapshot()==before_disabled[:lo]+'hello'+before_disabled[hi:]
        window.editor.document().setModified(False)
        window.close()
        print(json.dumps(result), flush=True)


if __name__=='__main__':
    if '--child' in sys.argv:
        child(int(sys.argv[2]),sys.argv[3],extended='--extended' in sys.argv)
    else:
        import argparse
        parser=argparse.ArgumentParser()
        parser.add_argument('--sizes',type=int,nargs='+',default=[1000,10000,50000,100000])
        parser.add_argument('--modes',nargs='+',default=['off','spelling','commas','punctuation','grammar','dialogue','style','objective','all','general','strict','author'])
        parser.add_argument('--corpora',nargs='+',default=['repeated','unique'])
        parser.add_argument('--repeats',type=int,default=3)
        parser.add_argument('--output',default='artifacts/performance-stage6b-gui.json')
        args=parser.parse_args();records=[]
        for corpus in args.corpora:
            for size in args.sizes:
                for mode in args.modes:
                    for repetition in range(args.repeats):
                        started=time.perf_counter()
                        output=subprocess.check_output([sys.executable,__file__,'--child',str(size),mode],text=True,env=dict(os.environ,BLUE_BOOK_CORPUS=corpus))
                        row=json.loads(output);row['process_wall_ms']=(time.perf_counter()-started)*1000;row['repetition']=repetition
                        records.append(row)
                        Path(args.output).write_text(json.dumps(dict(platform=platform.platform(),methodology='Serial fresh-process GUI probes. Native event loop or offscreen as labeled; automated event handling, no physical latency claim. Unique corpus varies one name per paragraph; not diverse natural prose. Not equivalent to independent natural paragraphs.',records=records),indent=2)+'\n')
                        print(corpus,size,mode,repetition,flush=True)
