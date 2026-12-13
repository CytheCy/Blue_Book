"""Local human review utility. python tools/review_fiction.py package.json results.json

Package: {"version":1,"cases":[{"text":...,"expected":[],"findings":[...]}]}.
Results are separate from synthetic annotations. Existing results are loaded.
"""
import json,sys
from pathlib import Path
from PySide6.QtWidgets import QApplication,QWidget,QVBoxLayout,QPlainTextEdit,QComboBox,QPushButton,QLabel
from PySide6.QtGui import QTextCursor,QTextCharFormat,QColor

def main():
    source,target=map(Path,sys.argv[1:3]);package=json.loads(source.read_text());cases=package['cases']
    results=json.loads(target.read_text()) if target.exists() else {'version':1,'source':str(source),'human_review':True,'reviews':{},'missed_errors':{}}
    app=QApplication([]);w=QWidget();w.setWindowTitle('Blue_Book editorial review');w.resize(900,700);layout=QVBoxLayout(w)
    title=QLabel();layout.addWidget(title);text=QPlainTextEdit();text.setReadOnly(True);layout.addWidget(text)
    details=QPlainTextEdit();details.setReadOnly(True);layout.addWidget(details)
    status=QComboBox();status.addItems(['Unreviewed','Correct detection','False positive','Contextually inappropriate suggestion','Incorrect correction','Meaning-changing correction','Uncertain']);layout.addWidget(status)
    missed=QPlainTextEdit();missed.setPlaceholderText('Missed errors: quote text and describe the error and location');layout.addWidget(missed)
    items=[(i,j) for i,c in enumerate(cases) for j in range(max(1,len(c.get('findings',[]))))];position=[0]
    def show():
        i,j=items[position[0]];c=cases[i];fs=c.get('findings',[]);f=fs[j] if fs else {};k=f'{i}:{j}'
        title.setText(f'Passage {i+1}, finding {j+1} / {len(items)} review items');text.setPlainText(c['text'])
        if f:
            cursor=text.textCursor();cursor.setPosition(len(c['text'][:f['start']].encode('utf-16-le'))//2);cursor.setPosition(len(c['text'][:f['end']].encode('utf-16-le'))//2,QTextCursor.KeepAnchor);fmt=QTextCharFormat();fmt.setBackground(QColor('#ffd778'));cursor.mergeCharFormat(fmt)
        details.setPlainText(json.dumps({'finding':f,'expected':c.get('expected',[])},ensure_ascii=False,indent=2));status.setCurrentText(results['reviews'].get(k,'Unreviewed'));missed.setPlainText(results['missed_errors'].get(str(i),''))
    def save():
        i,j=items[position[0]];results['reviews'][f'{i}:{j}']=status.currentText();results['missed_errors'][str(i)]=missed.toPlainText()
        tmp=target.with_suffix('.tmp');tmp.write_text(json.dumps(results,ensure_ascii=False,indent=2));tmp.replace(target)
    def move(delta):
        save();position[0]=max(0,min(len(items)-1,position[0]+delta));show()
    for label,fn in [('Previous',lambda:move(-1)),('Save review',save),('Next',lambda:move(1))]:
        b=QPushButton(label);b.clicked.connect(fn);layout.addWidget(b)
    if not items:raise ValueError('No review cases')
    show();w.show();app.exec()
if __name__=='__main__':main()
