"""Restricted fiction patterns. Observations express conventions, never literary quality."""
import re
from collections import Counter, defaultdict
from . import CheckConfig, Finding, Correction, TextEdit, Category
from .rules import Severity
from .catalog import FICTION_RULES, FICTION_METADATA
from .regions import classify, TAG, SPEECH, SUBJECT, attributed_question
from .delimiters import DelimiterState
from .tokenization import tokens, key
from .editorial import CustomMatcher
from .parser import SpacyParser

FILTER = ('see','sees','saw','seen','hear','hears','heard','feel','feels','felt','notice','notices','noticed','watch','watches','watched','smell','smells','smelled','taste','tastes','tasted','think','thinks','thought','know','knows','knew','realize','realizes','realized','wonder','wonders','wondered','observe','observes','observed','recognize','recognizes','recognized','remember','remembers','remembered','believe','believes','believed','understand','understands','understood','sense','senses','sensed','become aware','becomes aware','became aware','find oneself','finds herself','found himself','seem','seems','seemed','appear','appears','appeared')
WEASEL=tuple('somewhat|rather|fairly|quite|apparently|supposedly|possibly|perhaps|probably|generally|usually|seemingly|to some extent|in a way|more or less|kind of|sort of|it seems|it appears|some people say|many believe'.split('|'))
FILLER=tuple('just really very actually basically simply literally totally absolutely completely quite rather somehow suddenly almost pretty'.split())
REDUNDANCY=tuple('small little|return back|repeat again|past history|advance planning|end result|final outcome|unexpected surprise|completely unanimous|join together|close proximity|each and every|free gift|actual fact|basic fundamentals'.split('|'))
WEAK=tuple('begins to|began to|begin to|starts to|started to|proceeds to|attempts to|tries to|manages to|is able to|makes an effort to|takes a look at|gives a nod|makes a decision|has a conversation'.split('|'))
CONTRACTIONS=dict(x.split('|') for x in ("are not|aren't","is not|isn't","do not|don't","does not|doesn't","did not|didn't","cannot|can't","will not|won't","would not|wouldn't","could not|couldn't","should not|shouldn't","I am|I'm","you are|you're","they are|they're","we have|we've"))
STOP=set('the a an and or but of to in on at by for from with as is was are were be been has have had do does did it its he she they we you i his her their this that these those not then there here'.split())
RULE_MAP={r.identifier:r for r in FICTION_RULES}
ACTION=r'(?:closes?|closed|opens?|opened|reaches?|reached|turns?|turned|places?|placed|walks?|walked|grabs?|grabbed)'


def phrase_matches(text,phrases):
    if not phrases: return ()
    return re.finditer(r'(?<!\w)(?:'+'|'.join(re.escape(p) for p in sorted(phrases,key=len,reverse=True))+r')(?!\w)',text,re.I)

class FictionAnalyzer:
    def __init__(self,parser=None):
        self.parser=parser if parser is not None else SpacyParser()
        self._custom=None; self._matcher=None

    def check(self,text,config=None,*,revision=0,cancelled=lambda:False,incoming=DelimiterState(),completed=False):
        c=config or CheckConfig()
        enabled={r.identifier for r in FICTION_RULES if c.is_enabled(r)}
        enabled={rid for rid in enabled if not (rid.startswith('style.') and ((FICTION_METADATA[rid]['classification']=='informational' and not c.style_observations) or (FICTION_METADATA[rid]['classification'] in ('editorial','preference') and not c.style_suggestions)))}
        custom=Category.STYLE in c.enabled_categories and c.custom_rules
        if (not enabled and not custom) or not text or len(text)>24000 or cancelled(): return []
        if custom:
            if self._custom!=c.custom_rules or getattr(self,'_custom_switches',None)!=c.rule_overrides:
                self._custom=c.custom_rules;self._custom_switches=dict(c.rule_overrides)
                self._matcher=CustomMatcher(tuple(r for r in c.custom_rules if c.rule_overrides.get(r.identifier,True)))
            custom=bool(self._matcher.literal_index.next[0])
        if not enabled and not custom:return []
        regions=classify(text,incoming);out=[]
        def emit(rid,a,b,why='',replacement=None,edits=None,related=()):
            if rid not in enabled or cancelled(): return
            r=RULE_MAP[rid];m=FICTION_METADATA[rid];classification=m['classification']
            region=regions.at(a)
            if region.kind in ('nonprose','monologue'): return
            if r.category==Category.STYLE:
                spoken=region.kind in ('dialogue','quoted','nested')
                if spoken and not c.style_dialogue or not spoken and not c.style_narration: return
                if classification=='informational' and not c.style_observations: return
                if classification in ('editorial','preference') and not c.style_suggestions: return
            if r.category==Category.DIALOGUE and classification=='informational' and not c.style_observations: return
            correction=() if replacement is None and edits is None else (Correction('Apply selected convention',tuple(edits) if edits is not None else (TextEdit(a,b,text[a:b],replacement),)),)
            out.append(Finding(rid,a,b,r.description+' '+why,severity=r.severity,definite=classification=='definite',category=r.category,rule_name=r.name,original_text=text[a:b],source_reference=(m['source_title'] if m['source_url'] else 'Your selected editorial preferences'),revision=revision,classification=classification,corrections=correction,related_locations=related))
        # Restrict objective checks to a quotation followed immediately by a clear attribution/action.
        for m in re.finditer(r'([.!?,])[”"]\s+('+SUBJECT+r')\s+('+SPEECH+'|'+ACTION+r')\b',text):
            if cancelled(): return []
            punct,subject,verb=m[1],m[2],m[3]
            region=regions.at(m.start())
            if region.kind not in ('dialogue','quoted','nested'): continue
            speech=bool(re.fullmatch(SPEECH,verb))
            pronoun=subject.lower() in ('he','she','they','we','you','it')
            if speech:
                remainder=text[m.end(3):]
                # A literal call/answer or a new reported statement need not attribute this quotation.
                if subject.lower()=='it' and re.match(r'\s+(?:on|in|that|to)\b',remainder,re.I): continue
                if re.match(r'\s+(?:a|an|the|nothing|everything|that)\b',remainder,re.I): continue
                if re.fullmatch(r'(?:calls?|called|answers?|answered|asks?|asked)',verb,re.I) and re.match(r'\s+(?:for|[A-Z][a-z]+\b)',remainder): continue
                if punct=='.' and text[max(0,m.start()-2):m.start()] not in ('..','…'):
                    question=attributed_question(text[region.start:m.start()].lstrip('“"'),verb)
                    mark='?' if question else ','
                    edits=[TextEdit(*m.span(1),punct,mark)]
                    if pronoun and subject[0].isupper(): edits.append(TextEdit(*m.span(2),subject,subject.lower()))
                    reason='This direct question needs a question mark.' if question else 'Use a comma before the closing quotation mark.'
                    if len(edits)>1:
                        reason+=f' Lowercase “{subject}” in the attribution.'
                    emit('dialogue.tag_punctuation',*m.span(1),reason,edits=edits)
                elif punct in ',?!' and pronoun and subject[0].isupper(): emit('dialogue.tag_capitalization',*m.span(2),replacement=subject.lower())
                emit('dialogue.tags_after',m.start(2),m.end(3),'A conventional following tag is valid; this profile prefers another structure. No action is invented.')
                emit('dialogue.beats_before',m.start(2),m.end(3),'Consider whether an existing action can introduce this speech. No action is invented.')
                tail=text[m.end():]
                if re.match(r'\s*,\s*[“"]',tail):
                    emit('dialogue.tags_interrupt',m.start(2),m.end(3),'The tag divides one speaker’s dialogue.')
            elif punct==',':
                edits=[TextEdit(*m.span(1),',','.')]
                if pronoun and subject[0].islower(): edits.append(TextEdit(*m.span(2),subject,subject.capitalize()))
                emit('dialogue.beat_punctuation',*m.span(1),'This physical action is independent.',edits=edits)
            elif punct in '.?!' and pronoun and subject[0].islower(): emit('dialogue.beat_capitalization',*m.span(2),replacement=subject.capitalize())
        for m in re.finditer(r'\b('+SUBJECT+r')\s+('+SPEECH+r')\s*,\s*[“"]([A-Za-z])',text):
            interrupted = bool(re.search(r'[,.][”"]\s*$',text[:m.start()]))
            if m[3].islower() and not interrupted: emit('dialogue.opening',*m.span(3),'An explicit speech attribution introduces a new quotation.',replacement=m[3].upper())
            emit('dialogue.tags_before',m.start(1),m.end(2))
        for m in re.finditer(r'[,][”"]\s+'+SUBJECT+r'\s+'+SPEECH+r'\s*,\s*[“"](He|She|They|We|You)\b',text):
            emit('dialogue.resumption',*m.span(1),'Comma-delimited attribution continues the same sentence.',replacement=m[1].lower())
        # Proper nouns and I retain capitals in resumed dialogue.
        tag_matches=list(re.finditer(SUBJECT+r'\s+'+SPEECH+r'\b',text))
        if len(tag_matches)>=3:
            emit('dialogue.repeated_tags',*tag_matches[0].span(),f'{len(tag_matches)} apparent tags occur in this paragraph.',related=tuple(m.span() for m in tag_matches[1:]))
        speakers={m[0].split()[0] for m in tag_matches if m[0][0].isupper() and m[0].split()[0].lower() not in ('he','she','they','i','we','you')}
        if len(speakers)>1: emit('dialogue.speakers',*tag_matches[0].span(),'Different explicitly named speakers may need separate paragraphs.')
        # Simple dictionary observations do not invoke the parser.
        dictionaries={'filter':c.filter_words,'weasel':c.weasel_words,'filler':c.filler_words,'redundancy':c.redundant_phrases,'weak':WEAK,'intensifier':('very','really','absolutely','totally'),'redundant_adverb':('whisper quietly','shout loudly','repeat again'),'cliche':('at the end of the day','cold as ice','in the nick of time'),'wordiness':('in order to','due to the fact that','it is important to note')}
        parsed=None
        def parse():
            nonlocal parsed
            if parsed is None: parsed=self.parser.parse(text)
            return parsed
        for name,phrases in dictionaries.items():
            rid='style.'+name
            if rid not in enabled: continue
            for m in phrase_matches(text,phrases):
                if cancelled():return []
                region=regions.at(m.start())
                if region.kind in ('nonprose','monologue') or region.kind in ('quoted','dialogue','nested') and not c.style_dialogue or region.kind not in ('quoted','dialogue','nested') and not c.style_narration: continue
                if key(m[0]) in {key(x) for x in c.style_exclusions}: continue
                if name in ('filter','filler') and c.style_matching!='strict':
                    if name=='filler':
                        if key(m[0])=='just' and re.match(r'\s+(?:arrived|left|now|then)\b',text[m.end():],re.I): continue
                        if key(m[0]) not in ('very','really','quite','rather','pretty'): continue
                    else:
                        p=parse();covered=[t for t in p.tokens if m.start()<=t.start<m.end()]
                        if not covered: continue
                        t=covered[0]
                        if t.pos not in ('VERB','AUX'): continue
                        children=[x for x in p.tokens if x.head==p.tokens.index(t) and x is not t]
                        # Complement clauses or perceived objects plus a participle; plain ownership/touch/care excluded.
                        if not any(x.dep in ('ccomp','xcomp') for x in children) and not re.match(r'\s+(?:that\b|\w+(?:\s+\w+){0,3}\s+\w+ing\b)',text[m.end():]): continue
                emit(rid,*m.span(),f'Configured expression: “{m[0]}”. Context determines its value.')
        ts=tuple(tokens(text))
        if 'style.duplicate' in enabled:
            for a,b in zip(ts,ts[1:]):
                if key(a.text)==key(b.text) and key(a.text) not in ('had','that') and text[a.end:b.start].isspace():
                    emit('style.duplicate',b.start,b.end,'Review for accidental duplication.',edits=(TextEdit(a.end,b.end,text[a.end:b.end],''),) if key(a.text) not in ('very','really','never','no','not','so','far','more','much','less','little','too') else None)
        if 'style.repetition' in enabled:
            groups=defaultdict(list)
            for i,t in enumerate(ts):
                w=key(t.text)
                if len(w)<c.repetition_min_length or w in STOP or w in c.repetition_ignored or c.repetition_exclude_names and t.text[0].isupper(): continue
                if c.repetition_exclude_dialogue and regions.at(t.start).kind in ('quoted','dialogue'): continue
                groups[w].append((i,t))
            for word,occ in groups.items():
                cluster=[]
                for i,t in occ:
                    cluster=[(j,x) for j,x in cluster if i-j<=c.repetition_distance];cluster.append((i,t))
                    if len(cluster)>=c.repetition_count:
                        first=cluster[0][1];emit('style.repetition',first.start,first.end,f'“{word}” appears {len(cluster)} times in this window.',related=tuple((x.start,x.end) for _,x in cluster[1:]));break
        for rid,n in [('style.phrase_repetition',3),('style.openings',2)]:
            if rid not in enabled: continue
            occurrences=defaultdict(list)
            for i in range(len(ts)-n+1):
                if rid.endswith('openings') and i and not re.search(r'[.!?]',text[ts[i-1].end:ts[i].start]): continue
                phrase=tuple(key(t.text) for t in ts[i:i+n]);occurrences[phrase].append((ts[i].start,ts[i+n-1].end))
            for phrase,locs in occurrences.items():
                if len(locs)>= (3 if rid.endswith('openings') else 2): emit(rid,*locs[0],related=tuple(locs[1:]))
        if 'style.exclamations' in enabled:
            for m in re.finditer(r'!{2,}',text): emit('style.exclamations',*m.span(),f'{len(m[0])} consecutive exclamation marks.')
        if 'style.emotion' in enabled:
            for m in re.finditer(r'\b(?:he|she|they)\s+(?:is|was|feels?|felt|becomes?|became)\s+(?:angry|nervous|frightened|embarrassed|frustrated|disappointed)\b',text,re.I): emit('style.emotion',*m.span())
        for rid,mapping in [('style.contractions',c.contractions),('style.avoid_contractions',{v:k for k,v in c.contractions.items()})]:
            if rid not in enabled: continue
            for m in phrase_matches(text,tuple(mapping)):
                # Never contract stranded auxiliaries, explicit emphasis, or quotations with unknown syntax.
                tail=text[m.end():]
                if rid.endswith('.contractions') and (not re.match(r'\s+\w',tail) or m[0].isupper()): continue
                replacement=next(v for k,v in mapping.items() if key(k)==key(m[0]))
                if m[0][0].isupper(): replacement=replacement[0].upper()+replacement[1:]
                emit(rid,*m.span(),replacement=replacement)
        syntactic={f'style.{x}' for x in ('passive','speech_adverb','action_adverb','ly_adverb','stacked_adverbs','length','fragment','tense')}
        if enabled & syntactic:
            p=parse();pts=p.tokens
            for i,t in enumerate(pts):
                if cancelled(): return []
                if 'style.passive' in enabled and t.dep=='auxpass' and 0<=t.head<len(pts):
                    h=pts[t.head]
                    if h.text.lower() in ('suppose','supposed') and re.match(r'\s+to\b',text[h.end:]): continue
                    # State readings remain ambiguous without an agent or eventive participle.
                    if h.text.lower() in ('closed','opened','broken','tired','worried','excited') and not re.search(r'\bby\b',text[h.end:]): continue
                    emit('style.passive',t.start,h.end,'The parser identifies a passive auxiliary and participle. No agent is invented.')
                if t.pos=='ADV' and enabled & {'style.ly_adverb','style.speech_adverb','style.action_adverb','style.stacked_adverbs'}:
                    head=pts[t.head] if 0<=t.head<len(pts) else t
                    if t.text.lower().endswith('ly'): emit('style.ly_adverb',t.start,t.end)
                    if re.fullmatch(SPEECH,head.text,re.I): emit('style.speech_adverb',t.start,t.end)
                    elif head.pos=='VERB': emit('style.action_adverb',t.start,t.end)
                    if i and pts[i-1].pos=='ADV': emit('style.stacked_adverbs',pts[i-1].start,t.end)
                if 'style.tense' in enabled and c.narration_tense!='unspecified' and t.dep=='conj' and t.pos=='VERB':
                    h=pts[t.head]
                    if regions.at(t.start).kind!='narration': continue
                    wanted=('VBP','VBZ') if c.narration_tense=='present' else ('VBD',)
                    mismatch = h.tag in wanted and (t.tag=='VBD' if c.narration_tense=='present' else t.tag in ('VBP','VBZ'))
                    if mismatch:
                        if not re.search(r'\b(?:if|when|remember|remembers|remembered|yesterday|tomorrow|would|could)\b',text,re.I): emit('style.tense',t.start,t.end,'Locally coordinated verbs have different finite tenses.')
            for lo,hi in (p.sentences if enabled & {'style.length','style.fragment'} else ()):
                if cancelled():return []
                sent=pts[lo:hi]
                if not sent: continue
                a,b=sent[0].start,sent[-1].end
                spoken=regions.at(a).kind in ('quoted','dialogue','nested')
                if 'style.length' in enabled:
                    count=sum(t.pos not in ('PUNCT','SPACE') for t in sent)
                    subordinate={'ccomp','xcomp','advcl','relcl','csubj','csubjpass'}
                    clauses=sum(t.dep in subordinate for t in sent)
                    reliable=all(lo<=t.head<hi for t in sent) and sum(t.dep=='ROOT' for t in sent)==1
                    total=sum(t.dep=='ROOT' or t.dep in subordinate or t.dep=='conj' and t.pos in ('VERB','AUX') for t in sent)
                    depth=0
                    for i,t in enumerate(sent,lo):
                        if cancelled():return []
                        seen=set();level=0
                        while i not in seen and lo<=i<hi:
                            if cancelled():return []
                            seen.add(i);node=pts[i];level+=node.dep in subordinate
                            if node.head==i: break
                            i=node.head
                        else: reliable=False
                        depth=max(depth,level)
                    threshold=c.dialogue_max_words if spoken else c.max_sentence_words
                    reasons=[]
                    if count>threshold: reasons.append(f'{count} words exceeds {threshold}')
                    if reliable:
                        for value,limit,label in [(clauses,c.max_subordinate_clauses,'subordinate/complement clauses'),(total,c.max_total_clauses,'total clauses'),(depth,c.max_nesting_depth,'levels of subordinate nesting')]:
                            if value>limit: reasons.append(f'{value} {label} exceeds {limit}')
                    if (completed or b<len(text)) and reasons: emit('style.length',a,b,'; '.join(reasons)+'. Parser estimates; this is an observation, not a grammatical error.')
                if 'style.fragment' in enabled:
                    # A final apparent plural after a noun may be a third-person
                    # predicate misread as the head of a compound noun.
                    if len(sent)>=3 and sent[-2].tag=='NNS' and sent[-3].dep=='compound' and sent[-3].head==hi-2:
                        continue
                    imperative=any(t.dep=='ROOT' and t.tag=='VB' and t.pos=='VERB' and not any(x.head==lo+i and x.tag=='TO' for x in sent) for i,t in enumerate(sent))
                    if completed and not spoken and not imperative and (any(t.pos=='ADP' for t in sent) or [t.tag for t in sent]==['JJ','NN','.']) and not re.match(r'Its (?:covered|carrying|holding)\b',text[a:b]) and not any(t.dep=='ROOT' and t.tag=='NNS' for t in sent) and text[b-1:b] in '.!?' and not any(t.tag in ('VBD','VBP','VBZ','MD') and t.dep not in ('advcl','relcl') for t in sent): emit('style.fragment',a,b,'No finite main clause was found. Review manually.')
        if custom:
            for r,a,b in self._matcher.matches(text):
                if cancelled(): return []
                if not c.rule_overrides.get(r.identifier,True): continue
                region=regions.at(a);spoken=region.kind in ('dialogue','quoted','nested')
                if region.kind in ('nonprose','monologue') or spoken and not r.dialogue or not spoken and not r.narration: continue
                replacement=r.replacement
                if replacement is not None and r.capitalization=='match' and text[a:b][0].isupper(): replacement=replacement[:1].upper()+replacement[1:]
                corrections=() if replacement is None else (Correction('Use preferred vocabulary',(TextEdit(a,b,text[a:b],replacement),)),)
                out.append(Finding(r.identifier,a,b,r.explanation,severity=Severity(r.severity),category=Category.STYLE,definite=False,rule_name=r.name,original_text=text[a:b],source_reference='Your editorial preferences — '+r.group,revision=revision,classification='preference',corrections=corrections))
        return out
