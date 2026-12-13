"""Fresh-process first category result probe with definite grammar and Style positives."""
import sys,time,json,tempfile,subprocess,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
if __name__=='__main__':
    if '--child' in sys.argv:
        from PySide6.QtCore import QSettings
        from PySide6.QtWidgets import QApplication
        from blue_book.settings import Settings
        from blue_book.gui.window import MainWindow
        from blue_book.files import LoadedFile
        from blue_book_engine import Category
        app=QApplication([])
        with tempfile.TemporaryDirectory() as temp:
            s=Settings(QSettings(temp+'/settings.ini',QSettings.IniFormat));s.store.setValue('spelling/personal_path',temp+'/personal.json')
            for category in Category:s.set_category(category,category in (Category.SPELLING,Category.GRAMMAR,Category.STYLE))
            s.store.setValue('rules/style.weasel',True)
            w=MainWindow(s);w.show();app.processEvents();first={};start=time.perf_counter()
            def record():
                for _,f in w.checking.findings():first.setdefault(f.category.value,(time.perf_counter()-start)*1000)
            w.checking.findingsChanged.connect(record)
            w.editor.load(LoadedFile('The machines is running. Perhaps the freind can help.',()))
            limit=start+60
            while any(x.active or x.dirty or x.timer.isActive() for x in (w.checking,w.checking.grammar)):
                app.processEvents();time.sleep(.001)
                if time.perf_counter()>limit:raise RuntimeError('Probe timed out')
            app.processEvents();record();w.editor.document().setModified(False);w.close();print(json.dumps(first))
    else:
        records=[json.loads(subprocess.check_output([sys.executable,__file__,'--child'],text=True)) for _ in range(5)]
        Path('artifacts/performance-stage6b-first.json').write_text(json.dumps({'methodology':'Five fresh processes, fixed short positive passage, milliseconds from load to category delivery; automated event handling only.','records':records},indent=2)+'\n')
