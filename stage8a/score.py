"""Location scoring. Keep preference observations separate from objective alerts."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import re
from blue_book_engine import RULES
from blue_book_engine.commas import quoted_ranges

root=Path(__file__).parent
def read(file):
    return list(map(json.loads,(root/file).read_text().splitlines()))

def metrics(tp,fp,fn,words):
    def ratio(n,d):return round(n/d,5) if d else None
    return dict(tp=tp,fp=fp,fn=fn,precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),
                f1=ratio(2*tp,2*tp+fp+fn),fp_per_1000=ratio(fp*1000,words),words=words)

def apply(t,fix):
    for e in sorted(fix['edits'],key=lambda e:e['start'],reverse=True):
        a,b=e['start'],e['end']
        assert t[a:b]==e['expected']
        t=t[:a]+e['replacement']+t[b:]
    return t

def candidates(t,f):
    return ([apply(t,fix) for fix in f['corrections']] or
            [t[:f['start']]+s+t[f['end']:] for s in f['suggestions']])

def unique(t,fs):
    seen=set()
    for f in sorted(fs,key=lambda x:x['category']!='dialogue'):
        if f['category']=='style' and f['rule_id']!='style.duplicate':continue
        if f['category']=='dialogue' and f['classification'] in ('informational','editorial','preference'):continue
        fixes=candidates(t,f)
        if fixes and fixes[0] in seen:continue
        seen.update(fixes)
        yield f,fixes

def groups(rid,region):
    return ['all',rid,rid.split('.')[0],region]

def holdout(dataset='holdout'):
    rows=read(dataset+'.jsonl')
    results={}
    versions = ('before','first','after')
    for version in versions:
        records=read(version+'-'+dataset+'.jsonl')
        assert len(records)==3*len(rows)
        for profile in dict.fromkeys(x[1] for x in records):
            counts=defaultdict(Counter)
            word=Counter()
            hits=[]
            review=[]
            alerts=Counter()
            definite=defaultdict(Counter)
            supplied=Counter()
            for i,n,fs in records:
                if n!=profile:continue
                t=rows[i]['text']
                quotes=quoted_ranges(t)
                def region(pos):return 'spoken' if any(a<=pos<b for a,b in quotes) else 'narration'
                for m in re.finditer(r'\S+',t):word[region(m.start())]+=1
                remaining=rows[i]['labels'].copy()
                alerts.update(f['rule_id'] for f in fs)
                for f,fixes in unique(t,fs):
                    rid=f['rule_id']
                    a,b=f['start'],f['end']
                    match=next((x for x in remaining if x[3]==rid and
                                (x[0]<=a<=x[1] if a==b else max(a,x[0])<min(b,x[1]))),None)
                    for g in groups(rid,region(a)):
                        counts[g]['tp' if match else 'fp']+=1
                    if f['definite']:
                        for scope in groups(rid,region(a)):
                            definite[scope]['tp' if match else 'fp']+=1
                    if match:
                        supplied['with_edit' if fixes else 'explanation_only']+=1
                        remaining.remove(match)
                        left,right,repair,_=match
                        hits.append([i,rid,left])
                        if fixes and t[:left]+repair+t[right:]!=fixes[0]:
                            review.append([i,rid,'first edit differs',fixes[0]])
                    else:
                        review.append([i,rid,'unmatched location' if any(x[3]==rid for x in remaining) else 'unlabelled',t[a:b]])
                for a,b,_,rid in remaining:
                    for g in groups(rid,region(a)):counts[g]['fn']+=1
            for r in RULES:
                counts[r.identifier]
                counts[r.category.value]
            table={g:metrics(c['tp'],c['fp'],c['fn'],word.get(g,sum(word.values()))) for g,c in counts.items()}
            for c in definite.values():
                c['precision']=round(c['tp']/(c['tp']+c['fp']),5)
            baseline=results.get('before',{}).get(profile,{}).get('hits',hits)
            results.setdefault(version,{})[profile]=dict(scores=table,hits=hits,review=review,raw_alerts=alerts,
                definite_alerts=definite,matched_corrections=supplied,
                added=[h for h in hits if h not in baseline],lost=[h for h in baseline if h not in hits])
            print(version,profile,table['all'],len(results[version][profile]['lost']))
    (root/('accuracy.json' if dataset=='holdout' else dataset+'-scores.json')).write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')

def diagnostic():
    text=(root/'original.txt').read_text()
    paras=text.split('\n\n')
    items=[]
    for line in (root/'expected.psv').read_text().splitlines():
        n,status,a,b,why=line.split('|')
        p=int(n)-1
        start=sum(len(s)+2 for s in paras[:p])+paras[p].index(a)
        items.append((n,status,a,b,why,start,start+len(a)))
    summary={}
    detail=[]
    for version in ('before','after'):
        for _,name,fs in read(version+'-fixture.jsonl'):
            scores=Counter()
            found={}
            mistakes=[]
            fps=[]
            for f,fixes in unique(text,fs):
                rid=f['rule_id']
                a,b=f['start'],f['end']
                if rid=='style.duplicate' and f['original_text']=='very':continue
                match=next((i for i,(_,status,_,_,_,lo,hi) in enumerate(items)
                            if status in ('error','probable') and (lo<=a<=hi if a==b else max(a,lo)<min(b,hi))),None)
                if match is None:
                    fps.append([rid,a])
                    continue
                _,status,src,dst,_,lo,hi=items[match]
                if fixes and fixes[0].replace('...','…')!=(text[:lo]+dst+text[hi:]).replace('...','…'):
                    mistakes.append([rid,a,fixes[0][lo:hi+3]])
                if match not in found:scores[status]+=1
                found[match]=rid
            detail.append((version,name,found))
            summary.setdefault(version,{})[name]=dict(counts=scores,fp=fps,edit_disagreements=mistakes,raw=len(fs))
    (root/'diagnostic.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    with (root/'diagnostic.md').open('w') as out:
        def line(s):print(s,file=out)
        line('# Fabrication room · development fixture v1\n')
        line('G = General Fiction, S = Strict Copy Editing, C = Custom Author, A = all switches. Hits count locations once. A wrong proposal can still locate an error. Preference rows are examples and stay outside objective scoring. Blank cells indicate no matching diagnostic.\n')
        line('|Paragraph|Class|Original|Reference|Reason|Before|After|Rule IDs observed|\n|---|---|---|---|---|---|---|---|')
        for i,(n,status,a,b,why,lo,hi) in enumerate(items):
            labels=[]
            rules=set()
            for v in ('before','after'):
                marks=''
                for version,name,found in detail:
                    if version!=v:continue
                    rids={found[i]} if i in found else set()
                    if status in ('editorial','preference'):
                        fs=next(fs for _,profile,fs in read(v+'-fixture.jsonl') if profile==name)
                        rids={f['rule_id'] for f in fs if lo<=f['start']<hi}
                    if rids:marks+=name[0]
                    rules.update(rids)
                labels.append(marks)
            line('|'+ '|'.join([n,status,a,b if b!='=' else 'retain / review',why,*labels,', '.join(sorted(rules))])+'|')
        line('\n## Objective locations and correction review\n')
        line('|Build|Profile|Definite errors|Probable|Unmatched|First correction differs|\n|---|---|---|---|---|---|')
        for v,profiles in summary.items():
            for name,data in profiles.items():
                c=data['counts']
                line(f"|{v}|{name}|{c['error']}/{sum(x[1]=='error' for x in items)}|{c['probable']}/{sum(x[1]=='probable' for x in items)}|{len(data['fp'])}|{len(data['edit_disagreements'])}|")
        line('\nThe baseline inserted a comma where the question needed a question mark, and treated “and what appears” as a new statement. Its tag after “this” left the pronoun capitalized. The revised tag repair combines the two edits. Crem counts as an unmatched spelling alert with empty personal vocabulary. Add it to the dictionary to recognize it. See diagnostic.json for offsets and the fixture JSONL files for explanations, edits, classifications and ranges.\n')
        line('## Profile and explanation review\n')
        line('General marks the four supported attribution and action errors without additional style advice. Strict also reports the doubled article, the repeated intensifier and “small little”. Only the article duplication has an executable deletion. The two uses of “very” could be emphasis.\n')
        line('Custom adds eight perception or thought observations, two filler flags, three passive readings, one fragment and five preferred-vocabulary suggestions. It also calls out five following tags, five opportunities for a preceding beat and one interrupting tag. Some of these describe the same passage. The “appears” findings can express genuine uncertainty, and “be damaged” can describe a state. Removing those words mechanically would risk changing meaning. The profile does not rewrite them.\n')
        line('The four spoken grammar errors are visible with the diagnostic All configuration. “Would of” and “could of” need the auxiliary have before participles. “Suppose” follows a form of be, and “Your” introduces a construction that means “you are going to”. These checks are separate from attribution punctuation. The built-ins preserve spoken grammar.\n')
        line('## Reference choices\n')
        line('The reference applies error and probable rows only. It preserves deliberate emphasis, interrupted speech, the identity of the unspecified walker, the fragment and the voice of the conditional. “If we had brought” is another reading. The dangling opening needs author input. Formal singular neither and present we’re are editorial assumptions. No personal Fem substitution is made in the reference.')
if __name__=='__main__':
    holdout()
    holdout('reserve')
    holdout('final')
    holdout('independent')
    diagnostic()
