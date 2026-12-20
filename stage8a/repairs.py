"""Compare every offered candidate against exact gold edits, separately from alert recall."""
from collections import Counter, defaultdict
import json
from score import root, read, unique

def audit(dataset):
    samples = read(dataset+'.jsonl')
    totals = {}
    records = []
    for version in ('before','after'):
        by_profile = defaultdict(Counter)
        for i, profile, fs in read(version+'-'+dataset+'.jsonl'):
            counts = by_profile[profile]
            text = samples[i]['text']
            labels = list(samples[i]['labels'])
            for f, proposals in unique(text,fs):
                rid = f['rule_id']
                a,b = f['start'],f['end']
                label = next((l for l in labels if l[3]==rid and
                              (l[0]<=a<=l[1] if a==b else max(a,l[0])<min(b,l[1]))),None)
                if not label:
                    counts['unmatched_alerts'] += 1
                    counts['unmatched_proposals'] += len(proposals)
                    if proposals:
                        counts['unmatched_with_proposals'] += 1
                    records.append([version,profile,i,rid,a,b,'no label at location',proposals])
                    continue
                labels.remove(label)
                start,end,repair,_ = label
                gold = text[:start]+repair+text[end:]
                if not proposals:
                    counts['matched_explanation_only'] += 1
                    continue
                counts['matched_with_proposals'] += 1
                counts['exact_first'] += int(proposals[0]==gold)
                counts['exact_any'] += int(gold in proposals)
                counts['other_proposals'] += sum(t!=gold for t in proposals)
                if proposals[0]!=gold:
                    records.append([version,profile,i,rid,a,b,'first differs',proposals])
        totals[version]=by_profile
    return totals,records

out = ['# Objective correction audit\n',
       'This uses the same location and duplicate handling as the accuracy tables. Strict means Strict Copy Editing. The first two exact columns count matched alerts with a candidate equal to the complete reference edit, in first place or anywhere in the list. A mismatch can be an alternative correction or a bad suggestion. The other-candidates column counts all nonmatching choices on matched alerts, including dictionary alternatives. The final two columns describe alerts outside the labels. No proposed edit is applied without author selection.\n',
       '|Set|Build|Profile|Matched with choices|Exact first|Exact anywhere|Other candidates|Explanation only|Unmatched alerts|Unmatched with choices|',
       '|---|---|---|---:|---:|---:|---:|---:|---:|---:|']
with (root/'review.jsonl').open('w') as file:
    for name,dataset in zip('ABCD',('holdout','reserve','final','independent')):
        totals,records = audit(dataset)
        for rec in records:
            print(json.dumps([name,*rec],ensure_ascii=False),file=file)
        for version,profiles in totals.items():
            for profile,c in profiles.items():
                values=[c[k] for k in ('matched_with_proposals','exact_first','exact_any','other_proposals',
                                        'matched_explanation_only','unmatched_alerts','unmatched_with_proposals')]
                out.append('|'+ '|'.join([name,version,profile,*map(str,values)])+'|')
out += ['','[Review candidates](review.jsonl) contain set, build, profile, zero-based passage index, rule, start, end, reason and complete proposed texts for each unmatched alert and first-choice disagreement. The score JSON files also mark alerts that occurred while a label for the same rule was still available at a different location. A separate error elsewhere in the same sentence can cause this, so it is a review signal. Semantic validity cannot be deduced from offsets or string identity alone.']
(root/'repairs.md').write_text('\n'.join(out)+'\n')
