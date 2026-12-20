"""Build the comparison tables and record all changed rule locations."""
import json
from collections import Counter
from pathlib import Path
from score import read, root

def show(n):
    return '—' if n is None else f'{100*n:.1f}%'

def table(out,name,d):
    def line(s):print(s,file=out)
    line(f'## {name}\n')
    line('|Sample|Profile|TP|FP|FN|Precision|Recall|F1|FP/1k|Gained|Lost|\n|---|---|---|---|---|---|---|---|---|---|---|')
    for version,profiles in d.items():
        for profile,r in profiles.items():
            s=r['scores']['all']
            line(f"|{version}|{profile}|{s['tp']}|{s['fp']}|{s['fn']}|{show(s['precision'])}|{show(s['recall'])}|{show(s['f1'])}|{s['fp_per_1000']:.2f}|{len(r['added'])}|{len(r['lost'])}|")
    line('\nStrict Copy Editing by category and location. General Fiction and Custom Author have the same scored results except for duplicate-word detection. Other personal preferences are outside the objective labels.\n')
    stages=''.join(v.title()+' TP/FP/FN|' for v in d)
    line('|Scope|'+stages+'Final precision|Final recall|Final F1|\n|'+'---|'*(4+len(d)))
    for k in ['spelling','commas','punctuation','grammar','dialogue','style','spoken','narration']:
        row=[]
        for v in d:
            m=d[v]['Strict Copy Editing']['scores'][k]
            row.append('/'.join(str(m[x]) for x in ('tp','fp','fn')))
        line('|'+k+'|'+'|'.join(row)+'|'+'|'.join(show(m[x]) for x in ('precision','recall','f1'))+'|')
    line('')
    for v in d:
        issues=Counter(x[1] for x in d[v]['Strict Copy Editing']['review'] if x[2]=='first edit differs')
        stage={'before':'Baseline','first':'Unseen sample','after':'Replay'}[v]
        line(f'{stage} · first-choice disagreements on matched Strict alerts — {dict(issues) or "none"}.\n')

def signatures(fs):
    return {(f['rule_id'],f['start'],f['end']):f for f in fs}

with (root/'results.md').open('w') as out, (root/'changes.jsonl').open('w') as changes:
    print("""# Accuracy comparisons

For all four sets, **first** measures progressively later builds on unseen text. **After** is the regression replay after investigation. D was frozen after A–C and exposed two lost alerts on its first evaluation. Labels are identical across versions. Report sets separately. Location counts compare the original production engine (before) to each run.

Scores use the exact rule ID and overlap with an annotated span. A zero-width insertion must lie inside or on an edge of the anchor. Each label can be matched once. Identical whole-text proposals count once with dialogue taking precedence. A hit need not supply a correct edit. First-choice comparisons use the complete repaired text, including capitalization. They exclude hits with no proposed edit. Spelling candidates are suggestions. None were silently applied.

Each set counts whitespace-delimited words. The spoken and narration split uses the position of the finding in double quotes. Attribution outside the quotation belongs to narration. Style.duplicate is scored against seeded duplicates. Other style and custom preferences, and purely editorial dialogue observations, are excluded from objective counts. The category table includes misses even where the profile intentionally avoids the construction. An unlabelled objective alert counts as a false positive, including names without a personal dictionary and additional plausible comma edits in historical text.

""",file=out)
    for dataset,scores,title in [('holdout','accuracy','A · 520 passages'),('reserve','reserve-scores','B · 500 passages'),('final','final-scores','C · 500 passages from separate books and new writing'),('independent','independent-scores','D · 500 original passages')]:
        d=json.loads((root/(scores+'.json')).read_text())
        table(out,title,d)
        data=read(dataset+'.jsonl')
        old,new=(read(v+'-'+dataset+'.jsonl') for v in ('before','after'))
        for (i,p,fs),(j,q,gs) in zip(old,new,strict=True):
            assert (i,p)==(j,q)
            a,b=signatures(fs),signatures(gs)
            for key in sorted(a.keys()^b.keys()):
                rid,start,end=key
                f=(b if key in b else a)[key]
                status='added' if key in b else 'removed'
                if rid.startswith(('style.','custom.')) and rid!='style.duplicate' or f['classification'] in ('preference','editorial','informational') and rid!='style.duplicate':
                    decision='editorial behavior change'
                elif any(rid==r and (l<=start<=h if start==end else max(start,l)<min(end,h)) for l,h,_,r in data[i]['labels']):
                    decision='intended improvement' if key in b else 'lost labelled alert'
                elif key not in b:
                    decision='suppressed unlabelled alert'
                elif (dataset,i) in {('reserve',77),('reserve',327),('final',378),('final',379),('final',471)}:
                    decision='annotation or convention disagreement, scored FP'
                else:
                    decision='new unlabelled alert, scored FP'
                print(json.dumps([dataset,i,p,status,rid,start,end,decision]),file=changes)
    print("""## Reading the errors

- In A, 44 artificial suffix misspellings produced a different top dictionary suggestion. The action-beat label records only a period while the engine correctly also capitalizes the new sentence. The first-choice discrepancy is retained. Some extra alerts identified correct names in a sentence with a separate misspelling. An unmatched location in JSON means that another label with the same rule was still open.
- In B, an interrupted speaker received an extra capitalization proposal after a misplaced period. Suppressing that proposal and recognizing the conditional inversion removed six false alerts. A present-tense verb following an infinitive marker also needed an agreement guard. A rhetorical splice and a shared-predicate pause remain defensible editorial choices.
- In C, the first build lost two comma anchors where the parser attached a finite clause as a complement. Requiring direct coordination and a distinct pronoun subject for this fallback recovered both. New suggestions before independent statements in conventional printed prose remain disagreements with presumed-negative labels. A subsequent negative-command guard briefly suppressed the boundary before a first-person statement at 151. Restricting the guard to a possible noun object restored it. The replay also suppresses incorrect case after inverted attribution, inflection of bare infinitives, a dialect correction and a misplaced boundary inside a contracted relative.
- In D, the first run lost the clause following a direct object at index 37 and the finite do before a stranded infinitive at 369. Both were regressions. The first build also misread a short reporting aside at 438 as a splice, put a comma before the object of see at 407 and offered a comma for an existential question at 317. These prompted separate development controls. The final replay keeps the original labels. Its four unmatched alerts concern three coined names and a spelling alert for an apostrophe error labelled under punctuation. Dictionary first choices for peice and Wensday disagree with the references.
- Matched first-choice disagreements are an exact-text check. They cannot estimate all unsafe revisions. No human editor adjudicated all meanings. Unmatched alerts can offer wrong changes. Retain deliberate rhetoric, speaker voice, quantities and proper names. Dictionary alternatives should always be inspected. The separate 7A report documents observed meaning changes in the archived experimental outputs.

[All changed locations](changes.jsonl) use zero-based sample index, profile, status, rule, start, end and review disposition. [Set A](accuracy.json), [set B](reserve-scores.json), [set C](final-scores.json) and [set D](independent-scores.json) contain every per-profile rule denominator, raw alert counts, hit locations, gained and lost locations and review records. The raw before, first and after JSONL files retain every generated finding.
""",file=out)
