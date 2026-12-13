"""Run regression checks and engine benchmarks serially, retaining every log."""
import os,sys,subprocess,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1];os.chdir(root)
for platform in ('offscreen','wayland'):
    with open(f'artifacts/stage6b-tests-{platform}.txt','w') as log:
        subprocess.run([sys.executable,'-m','pytest','-q'],env=dict(os.environ,QT_QPA_PLATFORM=platform),stdout=log,stderr=subprocess.STDOUT,check=True)
for name in ('commas','punctuation','grammar','fiction','fiction_natural','stage6b'):
    with open(f'artifacts/stage6b-evaluate-{name}.txt','w') as log:
        subprocess.run([sys.executable,f'tools/evaluate_{name}.py'],stdout=log,stderr=subprocess.STDOUT,check=True)
    source={'commas':'comma','punctuation':'punctuation','grammar':'grammar','fiction':'fiction','fiction_natural':'fiction-natural'}.get(name)
    if source:
        file=Path(f'artifacts/{source}-evaluation-v1.json')
        if file.exists():shutil.copyfile(file,f'artifacts/{source}-evaluation-stage6b.json')
with open('artifacts/stage6b-performance-engine.txt','w') as log:
    subprocess.run([sys.executable,'tools/benchmark_stage6b.py'],stdout=log,stderr=subprocess.STDOUT,check=True)
print('Serial validation and engine benchmark completed.')
