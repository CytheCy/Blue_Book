"""Offline Qt restart and correction replay checks. Run from the repository root."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
import json
import subprocess
import sys
import tempfile

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication
from blue_book.files import LoadedFile
from blue_book.gui.window import MainWindow
from blue_book.settings import Settings
from blue_book_engine import RULES, Correction, Finding, TextEdit

root=Path(__file__).parent

def boxes(w):
    panel=w.sidebar
    return {'spelling.dictionary':panel.spelling_rule,**panel.comma_rules,**panel.punctuation_rules,
            **panel.grammar_rules,**panel.dialogue_rules,**panel.style_rules}

def create(settings_path):
    s=Settings(QSettings(settings_path,QSettings.IniFormat))
    s.store.setValue('spelling/personal_path',str(Path(settings_path).with_suffix('.json')))
    return MainWindow(s)

def restart(path,step):
    w=create(path)
    controls=boxes(w)
    assert set(controls)=={r.identifier for r in RULES}
    cfg=w.settings.engine_config()
    for r in RULES:
        box=controls[r.identifier]
        assert box.isChecked()==cfg.is_enabled(r)
        if step:
            assert box.isChecked()==(step==2),r.identifier
        if step<2:
            box.setChecked(step==1)
    w.settings.store.sync()
    w.close()

def replay(w):
    counts=Counter()
    seen=set()
    c=w.checking
    for data in ('fixture','holdout','reserve','final','independent'):
        texts=[(root/'original.txt').read_text()] if data=='fixture' else [
            r['text'] for r in map(json.loads,(root/(data+'.jsonl')).open())]
        for i,n,fs in map(json.loads,(root/('after-'+data+'.jsonl')).open()):
            text=texts[i]
            for row in fs:
                a,b=row['start'],row['end']
                assert text[a:b]==row['original_text']
                start=text.rfind('\n',0,a)+1
                block=text[start:].split('\n',1)[0]
                f=Finding(row['rule_id'],a-start,b-start,row['explanation'],original_text=row['original_text'])
                fixes=[Correction(x['label'],tuple(replace(TextEdit(**e),start=e['start']-start,end=e['end']-start)
                                                 for e in x['edits'])) for x in row['corrections']]
                for fix in fixes or row['suggestions']:
                    key=(block,f.start,f.end,f.rule_id,fix)
                    if key in seen:continue
                    seen.add(key)
                    expected=fix.apply(block) if fixes else block[:f.start]+fix+block[f.end:]
                    w.editor.load(LoadedFile('😀\n'+block,()))
                    anchor=c.anchor(w.editor.document().lastBlock(),f)
                    generation=c.generation
                    c.correct(anchor,f,fix,generation)
                    assert w.editor.snapshot()=='😀\n'+expected
                    w.editor.undo()
                    assert w.editor.snapshot()=='😀\n'+block
                    c.correct(anchor,f,fix,generation)
                    assert w.editor.snapshot()=='😀\n'+block
                    w.editor.redo()
                    assert w.editor.snapshot()=='😀\n'+expected
                    counts[f.rule_id]+=1
    w.editor.document().setModified(False)
    w.close()
    return counts

if __name__=='__main__':
    app=QApplication([])
    if len(sys.argv)>1:
        restart(sys.argv[1],int(sys.argv[2]))
    else:
        with tempfile.TemporaryDirectory() as d:
            for step in range(3):
                subprocess.run([sys.executable,__file__,d+'/switches.ini',str(step)],check=True)
            counts=replay(create(d+'/edits.ini'))
            result=dict(platform=app.platformName(),restart_processes=3,switches=len(RULES),
                        tested_edits=sum(counts.values()),by_rule=counts)
            (root/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
