"""Stage 8A location and correction scoring. Each stratum uses its own word count."""
from pathlib import Path
from collections import Counter, defaultdict
import json
import re
from stage8a.score import metrics, unique, quoted_ranges
from blue_book_engine import RULES

root=Path(__file__).parent
out=root/'replay'
old=root.parent/'stage8a'
strict='Strict Copy Editing'
datasets=('holdout','reserve','final','independent','unseen')
def load(p):
    return list(map(json.loads,p.open()))

def rows_for(name):
    return load((root if name in ('unseen','confirmation') else old)/f'{name}.jsonl')

def records(name,version):
    if name=='unseen' and version=='after' and (out/'replay-unseen.jsonl').exists():
        return load(out/'replay-unseen.jsonl')
    if version=='before' and name not in ('unseen','confirmation'):
        return load(old/f'after-{name}.jsonl')
    return load(out/f'{version}-{name}.jsonl')

def score(rows,records,profile):
    word=Counter()
    counts=defaultdict(Counter)
    hits=[]
    review=[]
    alerts=Counter()
    for i,p,fs in records:
        if p!=profile:continue
        row=rows[i]
        text=row['text']
        quotes=quoted_ranges(text)
        era='historical' if 'gutenberg.org' in row['source'] else 'contemporary'
        def region(pos):
            return 'spoken' if any(a<=pos<b for a,b in quotes) else 'narration'
        for m in re.finditer(r'\S+',text):
            word['all']+=1
            word[era]+=1
            word[region(m.start())]+=1
        def count(rid,pos,event):
            for g in ('all',rid,rid.split('.')[0],region(pos),era):
                counts[g][event]+=1
        remaining=row['labels'].copy()
        alerts.update(f['rule_id'] for f in fs)
        for f,fixes in unique(text,fs):
            rid=f['rule_id']
            a,b=f['start'],f['end']
            label=next((x for x in remaining if x[3]==rid and
                        (x[0]<=a<=x[1] if a==b else max(a,x[0])<min(b,x[1]))),None)
            count(rid,a,'tp' if label else 'fp')
            if label:
                remaining.remove(label)
                l,h,repair,_=label
                hits.append([i,rid,l])
                gold=text[:l]+repair+text[h:]
                if not fixes:
                    count(rid,a,'explanation')
                elif fixes[0]==gold:
                    count(rid,a,'exact')
                else:
                    count(rid,a,'differs')
                    review.append([i,rid,a,b,'first differs',fixes[0],gold])
                if gold in fixes:count(rid,a,'any_exact')
            else:
                review.append([i,rid,a,b,'unmatched',fixes[0] if fixes else None,None])
        for a,b,_,rid in remaining:
            count(rid,a,'fn')
    table={}
    for r in RULES:
        counts[r.identifier]
        counts[r.category.value]
    for g,c in counts.items():
        table[g]=dict(**metrics(c['tp'],c['fp'],c['fn'],word.get(g,word['all'])),
                      **{k:c[k] for k in ('exact','differs','explanation','any_exact')})
    return dict(scores=table,hits=hits,review=review,raw_alerts=alerts)

def audit(name,review_out, *, first=False):
    rows=rows_for(name)
    result={}
    for version in ('before','after'):
        recs=load(out/'after-unseen.jsonl') if first and version=='after' else records(name,version)
        assert len(recs)==len(rows)*3
        result[version]={}
        for p in dict.fromkeys(r[1] for r in recs):
            r=score(rows,recs,p)
            result[version][p]=r
            prior=result['before'][p]
            for k in ('hits','review'):
                r['added_'+k]=[x for x in r[k] if x not in prior[k]]
                r['lost_'+k]=[x for x in prior[k] if x not in r[k]]
            for i,rid,a,b,reason,choice,gold in r['review']:
                t=rows[i]['text']
                print(json.dumps(dict(dataset=name,version=version,profile=p,index=i,rule=rid,
                      start=a,end=b,reason=reason,original=t,first=choice,reference=gold),
                      ensure_ascii=False),file=review_out)
            if p==strict:print(name,version,r['scores']['all'],len(r['lost_hits']))
    file='accuracy' if name=='holdout' else name+'-scores'
    if name not in ('unseen','confirmation'):
        orig=json.loads((old/f'{file}.json').read_text())['after']
        for p,r in result['before'].items():
            assert orig[p]['hits']==r['hits']
            assert orig[p]['scores']['all'].items() <= r['scores']['all'].items()
    if first:file='first-'+file
    (out/f'{file}.json').write_text(json.dumps(result,ensure_ascii=False,indent=1))
    return result

def diagnostic():
    text=(old/'original.txt').read_text()
    paragraphs=text.split('\n\n')
    labels=[]
    for line in (old/'expected.psv').read_text().splitlines():
        n,status,x,y,reason=line.split('|')
        j=int(n)-1
        a=sum(len(s)+2 for s in paragraphs[:j])+paragraphs[j].index(x)
        if status in ('error','probable'):labels.append((a,a+len(x),status,x,y,reason))
    result={}
    for name in ('fixture','fixture-configured'):
        for _,p,fs in load(out/f'after-{name}.jsonl'):
            hits=set()
            fp=[]
            wrong=[]
            for f,edits in unique(text,fs):
                if f['rule_id']=='style.duplicate' and f['original_text']=='very':continue
                a,b=f['start'],f['end']
                match=next((x for x in labels if (x[0]<=a<=x[1] if a==b else max(a,x[0])<min(b,x[1]))),None)
                if not match:
                    fp.append([f['rule_id'],a,text[a:b]])
                else:
                    hits.add(match)
                    l,h,_,_,y,_=match
                    if edits and edits[0].replace('...','…')!=(text[:l]+y+text[h:]).replace('...','…'):
                        wrong.append([f['rule_id'],a])
            result.setdefault(name,{})[p]=dict(hits=Counter(x[2] for x in hits),misses=[x for x in labels if x not in hits],fp=fp,wrong=wrong)
    (out/'diagnostic.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))

if __name__=='__main__':
    with (out/'review.jsonl').open('w') as file:
        for dataset in datasets:audit(dataset,file)
    if not (out/'first-unseen-scores.json').exists():
        with (out/'first-review.jsonl').open('w') as file:
            audit('unseen',file,first=True)
    diagnostic()
