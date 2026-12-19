from pathlib import Path
root=Path(__file__).parent
paras=(root/'original.txt').read_text().strip().split('\n\n')
for line in (root/'expected.psv').read_text().splitlines():
    n,label,a,b,reason=line.split('|')
    i=int(n)-1
    assert a in paras[i],line
    if label in ('error','probable'):
        paras[i]=paras[i].replace(a,b,1)
(root/'corrected.txt').write_text('\n\n'.join(paras)+'\n')
