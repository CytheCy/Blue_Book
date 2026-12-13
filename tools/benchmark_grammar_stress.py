"""Stage 5 delimiter/typing stress; synthetic Qt timings, not key-to-photon."""
import sys,json,time,statistics,platform
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blue_book_engine.delimiters import advance,DelimiterState
from blue_book_engine.punctuation import PunctuationAnalyzer
from blue_book_engine import Category

def summary(xs):
 xs=sorted(xs)
 return dict(samples=len(xs),median=statistics.median(xs),p95=xs[min(len(xs)-1,int(.95*len(xs)))],p99=xs[min(len(xs)-1,int(.99*len(xs)))],max=max(xs))

def main():
 from PySide6.QtWidgets import QApplication
 from PySide6.QtCore import QSettings
 from PySide6.QtGui import QTextCursor
 from PySide6.QtTest import QTest
 from blue_book.gui.window import MainWindow
 from blue_book.files import LoadedFile
 from blue_book.settings import Settings
 import tempfile,psutil
 app=QApplication(['Blue_Book stress'])
 result=dict(platform=platform.platform(),qt_platform=app.platformName(),delimiter=[])
 for words in (1000,10000,50000,100000):
  paragraphs=['“The navigator waited (beside the [warm] lamp). She counted sixty-seven stars and wondered whether the sky-wyrm would return before the frozen ocean began to thaw.”']*(words//25)
  # This template is intentionally distinct from the Stage 3 comparison template.
  result['delimiter'].append(dict(requested_words=words,actual_words=sum(len(p.split()) for p in paragraphs),paragraphs=len(paragraphs),quotation_marks=sum(p.count('“')+p.count('”') for p in paragraphs)))
  ts=[]
  for _ in range(5):
   start=time.perf_counter();state=DelimiterState()
   for paragraph in paragraphs: state=advance(paragraph,state)
   ts.append((time.perf_counter()-start)*1000)
  result['delimiter'][-1]['full_transition_ms']=summary(ts)
 with tempfile.TemporaryDirectory() as temp:
  settings=Settings(QSettings(temp+'/settings.ini',QSettings.IniFormat))
  settings.store.setValue('spelling/personal_path',temp+'/personal.json')
  settings.set_category(Category.COMMAS,False);settings.set_category(Category.SPELLING,False)
  w=MainWindow(settings);w.show();app.processEvents();c=w.checking.grammar
  def settle():
   start=time.perf_counter()
   while c.active or c.dirty or c.timer.isActive():
    assert time.perf_counter()-start<90
    app.processEvents();time.sleep(.001)
  # 2,001 paragraphs of continuing speech, over 2,000 quotation marks and nested delimiters.
  passage='The machines is running. Its raining.\n'+'“I waited (near the [warm] hatch).\n'*2000+'“Its raining.”\nThe watch was over.'
  first=[]
  c.findingsChanged.connect(lambda: first.append(time.perf_counter()) if not first and any(f.category==Category.PUNCTUATION for b,f in w.checking.findings()) else None)
  start=time.perf_counter();w.editor.load(LoadedFile(passage,()));app.processEvents()
  result['large_paste_return_ms']=(time.perf_counter()-start)*1000
  settle();result['large_paste_settled_ms']=(time.perf_counter()-start)*1000
  result['first_punctuation_finding_ms']=(first[0]-start)*1000 if first else None
  times=[]
  w.editor.moveCursor(QTextCursor.Start)
  before=c.blocks_analyzed
  for _ in range(100):
   t=time.perf_counter();QTest.keyClicks(w.editor,'x');app.processEvents();times.append((time.perf_counter()-t)*1000)
  settle();result['rapid_typing_ms']=summary(times);result['rapid_typing_blocks_analyzed']=c.blocks_analyzed-before
  # Change quotation state near the start. The next continuation opener restores state.
  w.editor.moveCursor(QTextCursor.Start);w.editor.moveCursor(QTextCursor.NextBlock)
  cursor=w.editor.textCursor()
  before=c.blocks_analyzed;t=time.perf_counter();cursor.deleteChar();settle()
  result['early_quote_change_ms']=(time.perf_counter()-t)*1000;result['early_quote_change_blocks']=c.blocks_analyzed-before
  # Remove the continuing opener chain; changed state must propagate over many paragraphs.
  w.editor.load(LoadedFile('“An open passage.\n'+'The guard waits.\n'*2000+'The guard sleeps.',()));settle()
  w.editor.moveCursor(QTextCursor.Start);cursor=w.editor.textCursor();cursor.deleteChar()
  before=c.blocks_analyzed;t=time.perf_counter();settle()
  result['downstream_quote_change_ms']=(time.perf_counter()-t)*1000;result['downstream_quote_change_blocks']=c.blocks_analyzed-before
  # Dedicated punctuation popup; no parser starts for these lexical passages.
  w.editor.load(LoadedFile('Its raining.',()));settle()
  b,f=next((b,f) for b,f in w.checking.findings() if f.category==Category.PUNCTUATION)
  t=time.perf_counter();menu=w.checking.show_finding(b,f);app.processEvents()
  while any(a.text()=='Loading suggestions…' for a in menu.actions()): app.processEvents();time.sleep(.001)
  result['punctuation_popup_ms']=(time.perf_counter()-t)*1000;menu.close()
  result['lexical_parser_started']=c.comma_analyzer.parser.executor is not None
  result['rss_mib']=psutil.Process().memory_info().rss/1024**2
  w.editor.document().setModified(False);w.close()
 Path('artifacts/performance-stage5-stress.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__': main()
