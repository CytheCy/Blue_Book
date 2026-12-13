"""Document occurrence windows. Block tokenization is cached by DocumentIndex.

Inflections use deliberately limited English suffix normalization, not semantics.
Offsets are Python code points. Distance is between occurrence starts, inclusive.
"""
from collections import defaultdict, deque
from dataclasses import replace
import re
from . import Category, Finding
from .rules import Severity
from .tokenization import key

IDS={'style.repetition','style.phrase_repetition','style.openings'}
def stem(word):
    if len(word)>4:
        if word.endswith('ies'): return word[:-3]+'y'
        for suffix in ('ing','ed','s'):
            if word.endswith(suffix): return word[:-len(suffix)]
    return word

def observations(index, blocks, config, cancelled=lambda:False, *, trace=None):
    from .fiction import STOP, RULE_MAP
    if Category.STYLE not in config.enabled_categories: return []
    custom=[r for r in config.custom_rules if r.enabled and r.rule_type=='repetition' and config.rule_overrides.get(r.identifier,True)]
    enabled={rid for rid in IDS if config.is_enabled(RULE_MAP[rid]) and config.style_observations}
    ignored={key(x) for x in (*config.repetition_ignored,*config.repetition_terminology)}
    from .tokenization import tokens
    prepared=[]
    for r in custom:
        norm=lambda s: stem(key(s) if not r.case_sensitive else s) if r.inflection_matching else (key(s) if not r.case_sensitive else s)
        prepared.append((r,tuple(tuple(norm(x.text) for x in tokens(phrase)) for phrase in (r.phrase,*r.inflections))))
    prepared_index={}
    for r,targets in prepared:
        mode=(r.case_sensitive,r.inflection_matching)
        for target in targets:
            if target:prepared_index.setdefault(mode,{}).setdefault(target[0],[]).append((r,(target,)))
    expressions=tuple(tuple(key(t.text) for t in tokens(p)) for p in config.repetition_expressions)
    default_window = (config.repetition_count, config.repetition_distance, config.repetition_window, None)
    rule_windows = {r.identifier: (r.max_occurrences + 1, r.window_size, r.window_unit, r) for r in custom}
    fingerprint=repr(config)
    if getattr(index,'candidate_config',None)!=fingerprint:
        index.reset_repetition()
        index.candidate_config=fingerprint
    def block_candidates(entries,text):
        groups=defaultdict(list);word=sentence=offset=0
        for i,(t,local_sentence,kind) in enumerate(entries):
            spoken=kind in ('dialogue','quoted','nested')
            if kind in ('nonprose','monologue'): continue
            a,b=offset+t.start,offset+t.end
            valid=(spoken and config.repetition_dialogue or not spoken and config.repetition_narration)
            normalize=lambda s: stem(s if config.repetition_case_sensitive else key(s)) if config.repetition_inflections else (s if config.repetition_case_sensitive else key(s))
            for rid,n in [('style.repetition',1),('style.phrase_repetition',3),('style.openings',2)]:
                if rid not in enabled or not valid or i+n>len(entries):continue
                if rid=='style.repetition' and (len(t.text)<config.repetition_min_length or key(t.text) in STOP or key(t.text) in ignored or config.repetition_exclude_names and t.text[0].isupper()):continue
                if rid=='style.openings' and i and entries[i-1][1]==local_sentence:continue
                target=tuple(normalize(e[0].text) for e in entries[i:i+n])
                k=(rid,target)
                groups[k].append((word+i,sentence+local_sentence,a,offset+entries[i+n-1][0].end))
            if valid and config.style_observations and 'style.phrase_repetition' in enabled:
                for target in expressions:
                    n=len(target)
                    if n and tuple(key(e[0].text) for e in entries[i:i+n])==target:
                        k=('style.phrase_repetition',target)
                        entry=(word+i,sentence+local_sentence,a,offset+entries[i+n-1][0].end)
                        if not groups[k] or groups[k][-1]!=entry:groups[k].append(entry)
            candidates=[]
            for (case,inflect),lookup in prepared_index.items():
                first=t.text if case else key(t.text)
                if inflect:first=stem(first)
                candidates.extend(lookup.get(first,()))
            for r,targets in candidates:
                if spoken and not r.dialogue or not spoken and not r.narration:continue
                norm=lambda s: stem(key(s) if not r.case_sensitive else s) if r.inflection_matching else (key(s) if not r.case_sensitive else s)
                for target in targets:
                    n=len(target)
                    if not n or i+n>len(entries) or tuple(norm(e[0].text) for e in entries[i:i+n])!=target:continue
                    end=entries[i+n-1][0].end
                    exception=next((e for e in r.exceptions if key(e) in key(text[max(0,t.start-60):end+60])),None)
                    if trace is not None:
                        trace.append((r.identifier,block_offset+t.start,block_offset+end,exception))
                    if exception:continue
                    k=(r.identifier,())
                    entry=(word+i,sentence+local_sentence,a,offset+end)
                    if not groups[k] or groups[k][-1]!=entry:groups[k].append(entry)
                    break

        return groups
    # Occurrences stay local to stable blocks. Only changed memberships and
    # windows spanning a splice need regrouping. Publish absolute ranges last.
    layout=[]
    bases={}
    dirty=set()
    word=sentence=offset=0
    members=index.group_members
    anchors=index.cluster_anchors
    last_stats=None
    for identifier,text in blocks:
        if cancelled():
            index.candidate_config=None
            return []
        stats=index.blocks[identifier][2]
        cached=index.candidate_cache.get(identifier)
        if cached is None or cached[0] is not stats:
            if cached:
                for group in cached[1]:
                    dirty.add(group)
                    members[group].pop(identifier,None)
            block_offset=offset
            if trace is not None or last_stats is not stats:
                local_groups=block_candidates(stats.entries,text)
                last_stats=stats
            index.candidate_cache[identifier]=(stats,local_groups)
            for group,occurrences in local_groups.items():
                members.setdefault(group,{})[identifier]=occurrences
                dirty.add(group)
        bases[identifier]=(word,sentence,offset)
        layout.append((identifier,stats))
        word+=stats.words
        sentence+=stats.entries[-1][1]+1 if stats.entries else 0
        offset+=len(text)+1
    for identifier in index.candidate_cache.keys()-bases.keys():
        for group in index.candidate_cache.pop(identifier)[1]:
            dirty.add(group)
            del members[group][identifier]

    previous=index.previous_layout
    prefix=0
    limit=min(len(layout),len(previous))
    while prefix<limit and layout[prefix][0]==previous[prefix][0] and layout[prefix][1] is previous[prefix][1]:
        prefix+=1
    suffix=0
    while suffix<limit-prefix and layout[-suffix-1][0]==previous[-suffix-1][0] and layout[-suffix-1][1] is previous[-suffix-1][1]:
        suffix+=1
    old_size=getattr(index,'window_size',(0,0))
    index.window_size=(word,sentence)
    index.previous_layout=layout
    left=bases[layout[prefix][0]][2] if prefix<len(layout) else offset
    right=bases[layout[-suffix][0]][2] if suffix else offset
    out=[]
    index.regrouped=0
    for group in list(members):
        if cancelled():
            index.candidate_config=None
            return []
        by_block=members[group]
        if not by_block:
            del members[group]
            anchors.pop(group,None)
            continue
        cached=anchors.get(group)
        shifted=False
        if cached and group not in dirty:
            axis=0 if cached[4]=='words' else 1
            shifted=(old_size[axis]!=index.window_size[axis] and
                     bases[cached[0]][2]<right and bases[cached[1]][2]>=left)
        if group in dirty or cached is None or shifted:
            ordered=sorted(by_block,key=lambda identifier:bases[identifier][2])
            first,last=ordered[0],ordered[-1]
            count,distance,unit,rule=rule_windows.get(group[0], default_window)
            axis=0 if unit=='words' else 1
            clusters=[]
            window=deque()
            previous_end=-1
            ordinal=0
            for identifier in ordered:
                if cancelled():
                    index.candidate_config=None
                    return []
                for occurrence in by_block[identifier]:
                    position=bases[identifier][axis]+occurrence[axis]
                    while window and position-window[0][0]>distance:
                        window.popleft()
                    window.append((position,ordinal,(identifier,*occurrence[2:])))
                    if len(window)>=count:
                        if window[0][1]>previous_end:
                            clusters.append(tuple(item[2] for item in window))
                        previous_end=ordinal
                    ordinal+=1
            cached=anchors[group]=(first,last,clusters,distance,unit,rule)
            index.regrouped+=1
        _,_,clusters,distance,unit,r=cached
        for cluster in clusters:
            locations=tuple((bases[i][2]+a,bases[i][2]+b) for i,a,b in cluster)
            rid=group[0]
            why=(r.explanation+' ' if r else '')+f'{len(cluster)} occurrences within {distance} {unit} (distance between starts).'
            out.append(Finding(rid,*locations[0],why,category=Category.STYLE,severity=Severity(r.severity) if r else Severity.SUGGESTION,definite=False,classification='preference' if r else 'informational',rule_name=r.name if r else RULE_MAP[rid].name,related_locations=locations[1:]))
    return sorted(out,key=lambda f:(f.start,f.end,f.rule_id))
