"""Offline ranking comparisons using saved lists. The exploratory sort sees dev only."""
import json
from pathlib import Path
import statistics
root=Path(__file__).parent
def read(build,split):
    return json.loads((root/f'{build}-{split}.json').read_text())[1]

def distance(a,b):
    # Restricted Damerau-Levenshtein distance, including one adjacent swap.
    d=[[i+j for j in range(len(b)+1)] for i in range(len(a)+1)]
    for i,c in enumerate(a,1):
        for j,k in enumerate(b,1):
            d[i][j]=min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(c!=k))
            if i>1 and j>1 and a[i-2:i]==b[j-2:j][::-1]:
                d[i][j]=min(d[i][j],d[i-2][j-2]+1)
    return d[-1][-1]

def neighbors(a,b):
    changes=[(x,y) for x,y in zip(a,b) if x!=y]
    if len(a)!=len(b) or len(changes)!=1:return False
    x,y=changes[0]
    return any(x in row and y in row and abs(row.index(x)-row.index(y))==1
               for row in ('qwertyuiop','asdfghjkl','zxcvbnm'))

def measure(data):
    ranks=[x['rank'] for x in data]
    return [len(data)]+['%.1f%%'%(100*sum(0<x<=n for x in ranks)/len(data)) for n in (1,3,5)]+[
        '%.4f'%statistics.mean(1/x if x else 0 for x in ranks),
        '%.1f%%'%(100*ranks.count(0)/len(data))]

def errors(rows):
    return [r for r in rows if r['kind'] not in ('context','valid')]

with (root/'spelling.md').open('w') as f:
    def line(s=''):print(s,file=f)
    def row(label,rows,timing=True):
        ms=sorted(x['ms'] for x in rows)
        times=['%.2f'%statistics.median(ms),'%.2f'%ms[int(.95*len(ms))]] if timing else ['—','—']
        line('|'+ '|'.join(map(str,[label,*measure(rows),*times]))+'|')
    def table():
        line('|Run|N|Top 1|Top 3|Top 5|MRR|Absent|Median ms|p95 ms|')
        line('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    line('# Spelling correction benchmark\n')
    line('The [frozen list](spelling.jsonl) contains 442 error transformations, 15 valid controls and five real-word probes. The recorded rank is the position of the exact intended text among at most eight suggestions, with reciprocal rank zero if absent or unflagged. The original adapter adds a spacing preference to raw Hunspell. The native comparison removes just that preference in a temporary copy. Fresh process per timed invocation, input order fixed. Times cover an isolated token check and suggestions, including cache effects and any unflagged tokens. Popup times are measured separately.\n')
    table()
    for split in ('dev','test'):
        for build in ('native','base','ranked'):
            row(f'[{split} {build}]({build}-{split}.json)',errors(read(build,split)))
    for build in ('base','ranked'):
        rows=sum([read(build,s) for s in ('dev','test')],[])
        row('pooled '+build,errors(rows))
        row('nonwords '+build,[r for r in errors(rows) if r['flag']])
        row('ordinary test '+build,[r for r in errors(read(build,'test')) if r['flag'] and r['kind']!='fiction'])
    line('\nTest has 150 intended errors, including a valid real word. The new top counts are 134, 145 and 147. Raw Hunspell and Stage 8A each got 129, 141 and 143. Three intended test corrections are absent. The pooled metric includes development data. No valid controls or real-word probes were flagged on either split. The generated pairs preset → present and ruff → rough are valid dictionary inputs. They stay in the frozen totals and are excluded only from the supplemental nonword rows. A context error needs separate evidence.\n')
    line('## Candidate ordering\n')
    line('Native order favors some unrelated short edits, omits some common swaps and can lose curly punctuation. The engine retains that order except for explicit nearby personal or preferred entries, a matching negative contraction and dictionary-confirmed adjacent swaps. It restores curly apostrophes on output. These are alternatives that require selection. A document is never mined for vocabulary. No frequency list or new runtime was distributed.\n')
    line('The first two exploratory sorts below apply to saved development suggestions alone. The keyboard variant prefers a horizontal QWERTY neighbor at equal distance. Ties keep Hunspell order. These comparisons are descriptive and were computed after choosing the narrow rules. Neither alternative was selected on test outcomes.\n')
    table()
    for keyboard in (False,True):
        rows=errors(read('base','dev'))
        for r in rows:
            a=r['input'].casefold()
            choices=sorted(r['choices'],key=lambda b:(distance(a,b.casefold()),-int(keyboard and neighbors(a,b.casefold()))))
            r['rank']=choices.index(r['expected'])+1 if r['expected'] in choices else 0
        row('distance + keyboard' if keyboard else 'distance',rows,False)
    line('\nIncremental contribution by error type, including configured terms. The development set has no rank losses. Three of the five first-place gains on test are configured invented terms. No independent estimate of ordinary English accuracy should rely solely on the pooled gain. Targets recur across splits under different corruptions, so the test measures unseen misspellings of partly familiar vocabulary.\n')
    line('|Split|Input|Target|Old rank|New rank|\n|---|---|---|---:|---:|')
    for s in ('dev','test'):
        for a,b in zip(read('base',s),read('ranked',s)):
            assert a['input']==b['input']
            if a['rank']!=b['rank']:
                line(f"|{s}|{b['input']}|{b['expected']}|{a['rank'] or '—'}|{b['rank'] or '—'}|")
    line('\nThe profile and dictionary tests cover full phrases, case, explicit plural variants, compounds and possessives. The personal file format stores single tokens. Multiword preferred expressions travel with the profile and provide candidate tokens, so a typo in one component can be corrected without replacing the whole phrase. Recognition alone does not enforce capitalization or exact word order. A valid dictionary word wins over fuzzy matching.\n')
    line('## Error types across both splits\n')
    table()
    for group in sorted({r['kind'] for r in errors(rows+read('base','test'))}):
        for build in ('base','ranked'):
            row(group+' '+build,[r for s in ('dev','test') for r in read(build,s) if r['kind']==group])
