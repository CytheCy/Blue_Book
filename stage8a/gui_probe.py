"""Integration probe on a temporary desktop profile. No changes to user settings."""
from dataclasses import asdict
from pathlib import Path
import json
import tempfile
import time
from PySide6.QtCore import Qt
from PySide6.QtGui import QTextCursor
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication,QWidgetAction
from blue_book.files import LoadedFile
from blue_book_engine.editorial import built_in_profiles,EditorialProfile
from verify import create,root
from run import profiles

def main():
    app=QApplication([])
    text=(root/'original.txt').read_text()
    expected={n:fs for _,n,fs in map(json.loads,(root/'after-fixture.jsonl').open())}
    options=asdict(profiles['All'])
    rules=options.pop('rule_overrides')
    for k in ('enabled_categories','custom_rules'):options.pop(k)
    result={}
    with tempfile.TemporaryDirectory() as directory:
        w=create(directory+'/probe.ini')
        w.resize(1040,850)
        w.show()
        w.show_statistics()
        c=w.checking
        service=w.document_analysis
        def wait(check):
            limit=time.monotonic()+50
            while not check():
                app.processEvents()
                time.sleep(.005)
                assert time.monotonic()<limit
        def settled():
            return (all(not x.active and not x.dirty and not x.timer.isActive() for x in (c,c.grammar))
                    and not service.active and not service.timer.isActive() and service.accepted_text==w.editor.snapshot())
        try:
            for p in (*built_in_profiles(),EditorialProfile('All',rules,options)):
                w.settings.apply_profile(p)
                c.configure()
                w.editor.load(LoadedFile(text,()))
                wait(settled)
                assert w.editor.snapshot()==text
                marks=list(c.findings())
                raw={(f['rule_id'],f['start'],f['end']) for f in expected[p.name]}
                seen={(f.rule_id,b.position()+f.start,b.position()+f.end) for b,f in marks}
                row=result[p.name]=dict(visible=len(marks),engine=len(raw),engine_only=sorted(raw-seen),
                                     editor_only=sorted(seen-raw),stats=w.statistics_panel.result.toPlainText()[:350])
                for block,f in marks:
                    assert c.anchor(block,f).selectedText()==f.original_text
                if p.name=='General Fiction':
                    block,f=next((b,f) for b,f in marks if f.rule_id=='commas.compound')
                    cur=QTextCursor(block)
                    cur.setPosition(block.position()+f.display_start+1)
                    w.editor.setTextCursor(cur)
                    w.editor.ensureCursorVisible()
                    app.processEvents()
                    QTest.mouseClick(w.editor.viewport(),Qt.MouseButton.LeftButton,pos=w.editor.cursorRect(cur).center())
                    app.processEvents()
                    wait(lambda:c.popup is None or any(a.text().startswith('Apply:') for a in c.popup.actions()))
                    menu=c.popup
                    row['popup']=bool(menu)
                    if menu:
                        assert any(isinstance(a,QWidgetAction) and a.defaultWidget() and a.defaultWidget().text()==f.explanation for a in menu.actions())
                        next(a for a in menu.actions() if a.text().startswith('Apply:')).trigger()
                        menu.close()
                        wait(settled)
                        assert w.editor.snapshot()==text[:f.start]+','+text[f.start:]
                        row['after_accept']=sum(1 for b,f in c.findings())
                        assert row['after_accept']==len(marks)-1
                        w.editor.undo()
                        wait(settled)
                        assert w.editor.snapshot()==text
                    elif app.platformName()=='offscreen':
                        raise AssertionError('Offscreen click failed')
        finally:
            w.editor.document().setModified(False)
            w.close()
    (root/f'gui-{app.platformName()}.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__':main()
