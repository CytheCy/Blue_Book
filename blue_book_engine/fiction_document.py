"""Caller-owned incremental fiction session. No Qt imports or document mutation."""
from dataclasses import replace
from . import Category,CheckConfig,Correction,TextEdit
from .fiction import FictionAnalyzer
from .statistics import DocumentIndex
from .delimiters import DelimiterState

class FictionDocument:
    def __init__(self,config=None,parser=None):
        self.config=config or CheckConfig();self.analyzer=FictionAnalyzer(parser);self.index=DocumentIndex()
        self.blocks=[];self.results={};self.next_id=0;self.revision=0
    def configure(self,config):
        if config!=self.config:
            if Category.STYLE in self.config.enabled_categories and Category.STYLE not in config.enabled_categories:
                self.index.reset_repetition()
            self.config=config
            self.results.clear()
    def update(self,text,*,cancelled=lambda:False):
        """Reuse unchanged blocks and propagate quote boundaries; returns current findings.

        Splitting/offset assembly is O(document size); grammatical/token analysis is
        limited to modified blocks and changed boundary contexts. Call on a worker.
        """
        fresh=text.split('\n');old=self.blocks;prefix=0
        while prefix<min(len(old),len(fresh)) and old[prefix][1]==fresh[prefix]:prefix+=1
        suffix=0
        while suffix<min(len(old),len(fresh))-prefix and old[-suffix-1][1]==fresh[-suffix-1]:suffix+=1
        reused={i for i,_ in old[:prefix]+(old[len(old)-suffix:] if suffix else [])}
        for identifier,_ in old:
            if identifier not in reused:self.index.remove(identifier);self.results.pop(identifier,None)
        blocks=old[:prefix]
        for block in fresh[prefix:len(fresh)-suffix if suffix else len(fresh)]:
            blocks.append((self.next_id,block));self.next_id+=1
        if suffix:blocks+=old[len(old)-suffix:]
        self.blocks=blocks # Cancellation may leave a partial index; next update resumes these identities.
        from .repetition import IDS
        local_config=replace(self.config,rule_overrides={**self.config.rule_overrides,**dict.fromkeys(IDS,False)})
        state=DelimiterState();all_findings=[];offset=0;self.revision+=1
        for identifier,block in blocks:
            if cancelled():return []
            entry=self.index.blocks.get(identifier);changed=entry is None or entry[:2]!=(block,state)
            stats=self.index.update(identifier,block,state)
            if not local_config.enabled_categories:
                state=stats.outgoing
                offset+=len(block)+1
                continue
            if changed or identifier not in self.results:
                self.results[identifier]=self.analyzer.check(block,local_config,incoming=state,completed=True,cancelled=cancelled)
                if cancelled():
                    self.results.pop(identifier,None)
                    return []
            for f in self.results[identifier]:
                corrections=tuple(Correction(c.label,tuple(TextEdit(e.start+offset,e.end+offset,e.expected,e.replacement) for e in c.edits)) for c in f.corrections)
                all_findings.append(replace(f,start=f.start+offset,end=f.end+offset,revision=self.revision,display_start=None if f.display_start is None else f.display_start+offset,display_end=None if f.display_end is None else f.display_end+offset,corrections=corrections,related_locations=tuple((a+offset,b+offset) for a,b in f.related_locations)))
            state=stats.outgoing;offset+=len(block)+1
        self.blocks=blocks
        from .repetition import observations, IDS
        custom_ids={r.identifier for r in self.config.custom_rules if r.rule_type=='repetition'}
        all_findings=[f for f in all_findings if f.rule_id not in IDS|custom_ids]
        for f in observations(self.index,blocks,self.config,cancelled):
            all_findings.append(replace(f,original_text=text[f.start:f.end],revision=self.revision))
        self.findings=all_findings
        return all_findings
    def statistics(self):return self.index.snapshot(getattr(self,'findings',()))
