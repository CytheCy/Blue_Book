"""Run final deterministic suites and frozen scoring without writing 6B artifacts."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'artifacts'/'stage6c'


def main():
    DEST.mkdir(parents=True,exist_ok=True)
    files=[p for dirname in ('blue_book','blue_book_engine','tests','tools') for p in (ROOT/dirname).rglob('*')
           if p.is_file() and '__pycache__' not in p.parts]
    manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    (DEST/'final-source.json').write_text(json.dumps(manifest,indent=2)+'\n')
    for qt in ('offscreen','wayland'):
        with (DEST/f'final-tests-{qt}.txt').open('w') as log:
            subprocess.run([sys.executable,'-m','pytest','-q','-rs'],cwd=ROOT,env=dict(os.environ,QT_QPA_PLATFORM=qt),
                           stdout=log,stderr=subprocess.STDOUT,check=True)
    for p in (ROOT/'tests'/'corpus').glob('*.sha256'):
        assert p.read_text().strip()==manifest[str(p.with_suffix('').relative_to(ROOT))]
    with tempfile.TemporaryDirectory() as temp:
        work=Path(temp)
        (work/'tests').symlink_to(ROOT/'tests',target_is_directory=True)
        (work/'artifacts').mkdir()
        changed={}
        for name,output,baseline in [
                ('commas','comma-evaluation-v1-latest','comma-evaluation-stage6b'),
                ('punctuation','punctuation-evaluation-v1','punctuation-evaluation-stage6b'),
                ('grammar','grammar-evaluation-v1','grammar-evaluation-stage6b'),
                ('fiction','fiction-evaluation-v1','fiction-evaluation-stage6b'),
                ('fiction_natural','fiction-natural-evaluation-v1','fiction-natural-evaluation-stage6b'),
                ('stage6b','stage6b-review-package','stage6b-review-package')]:
            with (DEST/f'evaluate-{name}.txt').open('w') as log:
                subprocess.run([sys.executable,str(ROOT/'tools'/f'evaluate_{name}.py')],cwd=work,
                               stdout=log,stderr=subprocess.STDOUT,check=True)
            source=work/'artifacts'/(output+'.json')
            dest=DEST/(output+'.json')
            dest.write_bytes(source.read_bytes())
            current=json.loads(dest.read_text())
            old=json.loads((ROOT/'artifacts'/(baseline+'.json')).read_text())
            changed[name]=current!=old
        (DEST/'evaluation-changes.json').write_text(json.dumps(changed,indent=2)+'\n')


if __name__=='__main__':
    main()
