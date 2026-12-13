"""Reusable paragraph index. Updates tokenize changed blocks only; snapshots are explicit."""
from dataclasses import dataclass
from collections import Counter
import re
from bisect import bisect_right
from .regions import classify
from .tokenization import tokens,key
from .delimiters import DelimiterState

@dataclass(frozen=True)
class BlockStatistics:
    words: int
    sentences: tuple[int,...]
    dialogue_words: int
    occurrences: dict
    phrases: dict
    openings: dict
    outgoing: DelimiterState
    entries: tuple = ()

class DocumentIndex:
    def __init__(self):
        self.blocks={};self.word_counts=Counter();self.phrase_counts=Counter();self.opening_counts=Counter();self.tokenizations=0;self.last_analysis=None
    def reset_repetition(self):
        self.candidate_config = None
        self.candidate_cache = {}
        self.group_members = {}
        self.cluster_anchors = {}
        self.previous_layout = []
        self.regrouped = 0

    def update(self,identifier,text,incoming=DelimiterState()):
        old=self.blocks.get(identifier)
        if old and old[:2]==(text,incoming):return old[2]
        if old:self.remove(identifier)
        if self.last_analysis and self.last_analysis[:2]==(text,incoming):
            stats=self.last_analysis[2]
        else:
            self.tokenizations+=1
            ts=tuple(tokens(text));regions=classify(text,incoming)
            counts=Counter(key(t.text) for t in ts)
            phrases=Counter(tuple(key(x.text) for x in ts[i:i+3]) for i in range(max(0,len(ts)-2)))
            sentences=tuple(len(tuple(tokens(s))) for s in re.split(r'(?<=[.!?])[”"]?\s+',text) if s.strip())
            openings=Counter(tuple(key(t.text) for t in tuple(tokens(s))[:2]) for s in re.split(r'(?<=[.!?])[”"]?\s+',text) if s.strip())
            boundaries=[m.end() for m in re.finditer(r'[.!?]+\s+',text)]
            stats=BlockStatistics(len(ts),sentences,sum(regions.at(t.start).kind in ('dialogue','quoted','nested') for t in ts),dict(counts),dict(phrases),dict(openings),regions.outgoing,tuple((t,bisect_right(boundaries,t.start),regions.at(t.start).kind) for t in ts))
            self.last_analysis=(text,incoming,stats)
        self.blocks[identifier]=(text,incoming,stats)
        self.word_counts.update(stats.occurrences);self.phrase_counts.update(stats.phrases);self.opening_counts.update(stats.openings)
        return stats
    def remove(self,identifier):
        old=self.blocks.pop(identifier,None)
        if old:
            for counter,values in ((self.word_counts,old[2].occurrences),(self.phrase_counts,old[2].phrases),(self.opening_counts,old[2].openings)):
                counter.subtract(values)
                for k in values:
                    if counter[k]<=0:del counter[k]
    def snapshot(self,findings=()):
        stats=[v[2] for v in self.blocks.values()];words=sum(s.words for s in stats);sentences=[n for s in stats for n in s.sentences];spoken=sum(s.dialogue_words for s in stats)
        return dict(words=words,sentences_estimate=len(sentences),paragraphs=sum(bool(v[0].strip()) for v in self.blocks.values()),average_sentence_words_estimate=words/len(sentences) if sentences else 0,longest_sentence_words_estimate=max(sentences,default=0),dialogue_percentage_estimate=100*spoken/words if words else 0,narration_percentage_estimate=100*(words-spoken)/words if words else 0,filter_findings=sum(f.rule_id=='style.filter' for f in findings),passive_findings=sum(f.rule_id=='style.passive' for f in findings),adverb_findings=sum('adverb' in f.rule_id for f in findings),repetition_findings=sum(f.rule_id in ('style.repetition','style.phrase_repetition','style.openings') or f.rule_id.startswith('custom.') and bool(f.related_locations) for f in findings),custom_violations=sum(f.rule_id.startswith('custom.') for f in findings),by_category=dict(Counter(f.category.value for f in findings)))

def document_statistics(text,findings=()):
    index=DocumentIndex();state=DelimiterState()
    for i,block in enumerate(text.splitlines()):state=index.update(i,block,state).outgoing
    return index.snapshot(findings)
