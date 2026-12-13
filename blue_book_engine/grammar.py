"""Bounded fiction-aware core grammar. No Qt, cloud or model-specific objects."""
import re
from dataclasses import replace
from . import Finding, CheckConfig, Category, Correction, TextEdit
from .catalog import GRAMMAR_RULES, GRAMMAR_METADATA
from .rules import Severity
from .parser import SpacyParser
from .commas import quoted_ranges
from .grammatical import GrammarView, NUMBER, NOUNS, MORPH

RULE_MAP={r.identifier:r for r in GRAMMAR_RULES}
LEXICAL={'their','your','then_than','to_too','reflexive_case','existential','progressive','comparison','article','demonstrative','could_have','should_have','would_have','parallel','double_negative','redundant_at'}
SOUNDS={**dict.fromkeys(('umbrella','apple','orange','engine','empty','old','hour','honest','honor','MRI','FBI'),True),**dict.fromkeys(('university','uniform','unicorn','unit','European','one','robot','machine','container','USB','NASA'),False)}

class GrammarAnalyzer:
    def __init__(self, parser=None):
        self.parser=parser if parser is not None else SpacyParser()

    def check(self,text,config=None,*,revision=0,cancelled=lambda:False,continuation=False,completed=False):
        config=config or CheckConfig()
        enabled={r.identifier.split('.')[1] for r in GRAMMAR_RULES if config.is_enabled(r)}
        if not enabled or not text or len(text)>24000 or cancelled(): return []
        if not config.grammar_narration and not config.grammar_dialogue: return []
        quotes=quoted_ranges(text,continuation)
        out=[]
        def emit(key,a,b,replacement,why,optional=False):
            if key not in enabled or cancelled(): return
            dialogue=any(lo<=a<hi for lo,hi in quotes)
            if dialogue and not config.grammar_dialogue or not dialogue and not config.grammar_narration: return
            if dialogue and (config.dialogue_policy in ('conservative','punctuation_only') or config.dialogue_policy=='custom' and 'grammar.'+key not in config.dialogue_custom_rules): return
            if key in ('double_negative','fragment') and dialogue and not config.grammar_dialogue_reviews: return
            if optional and not config.grammar_optional: return
            if not optional and dialogue:
                if not config.grammar_probable or config.grammar_suppress_uncertain: return
            rid='grammar.'+key;r=RULE_MAP[rid];m=GRAMMAR_METADATA[rid]
            if replacement is not None and text[a:b] != "I" and text[a:b][:1].isupper(): replacement=replacement[:1].upper()+replacement[1:]
            edits=() if replacement is None else (Correction('Replace with '+replacement,(TextEdit(a,b,text[a:b],replacement),)),)
            classification='optional' if optional else 'probable' if dialogue else 'definite'
            out.append(Finding(rid,a,b,r.description+' '+why,severity=Severity.SUGGESTION if optional else Severity.WARNING,
                definite=classification=='definite',category=Category.GRAMMAR,rule_name=r.name,original_text=text[a:b],
                source_reference=m['source_title']+' — '+m['source_section'],revision=revision,classification=classification,
                corrections=edits,display_start=a,display_end=b))
        def matches(key,pattern,callback):
            if key in enabled:
                for m in re.finditer(pattern,text,re.I): callback(m)
        matches('existential',r'\bthere\s+(is|was)\s+(?:two|three|four|five|[2-9])\s+('+ '|'.join(NOUNS.values())+r')\b(?!\s*(?:,|and|or)\b)',
                lambda m:emit('existential',*m.span(1),'are' if m[1].lower()=='is' else 'were',f'The following subject “{m[2]}” is explicitly plural.'))
        matches('progressive',r'\b(?:he|she|it)\s+(?:is|was)\s+(walk|go|move)\s+(?:toward|towards|into)\b',lambda m:emit('progressive',*m.span(1),MORPH[m[1].lower()][4],f'“{m[1]}” follows be in an ongoing motion construction.'))
        matches('comparison',r'\b(more\s+(?:faster|slower|better|worse|larger|smaller)|most\s+(?:fastest|slowest|best|worst|largest|smallest))\b',lambda m:emit('comparison',*m.span(),m[0].split()[1],'The second word already expresses this degree of comparison.'))
        if 'article' in enabled:
            for m in re.finditer(r'\b(a|an)\s+([A-Za-z]+)\b',text):
                word=m[2];sound=SOUNDS.get(word,SOUNDS.get(word.lower()))
                if sound is not None and (m[1].lower()=='an')!=sound:
                    emit('article',*m.span(1),'an' if sound else 'a',f'The verified pronunciation of “{word}” starts with a '+('vowel' if sound else 'consonant')+' sound.')
        if 'demonstrative' in enabled:
            for m in re.finditer(r'\b(this|that|these|those)\s+(\w+)\s+(?:is|are|was|were)\b',text,re.I):
                n=NUMBER.get(m[2].lower());d=m[1].lower()
                if m[2].lower() in {*NOUNS,*NOUNS.values()} and n and (d in ('these','those'))!=(n==2):
                    emit('demonstrative',*m.span(1),{'this':'these','that':'those','these':'this','those':'that'}[d],f'“{m[2]}” is a known '+('plural' if n==2 else 'singular')+' count noun.')
        for modal in ('could','should','would'):
            key=modal+'_have'
            matches(key,r'\b'+modal+r'\s+(of)\s+(\w+)\b',lambda m,k=key:emit(k,*m.span(1),'have',f'The following “{m[2]}” is a verified participle.') if m[2].lower() in MORPH and MORPH[m[2].lower()][3]==m[2].lower() else None)
        matches('parallel',r'\b\w+ing,\s+\w+ing,?\s+and\s+(to\s+\w+)\b',lambda m:emit('parallel',*m.span(1),None,'Two -ing elements precede this infinitive. Review whether they share a grammatical role; different roles can be valid.',True))
        matches('double_negative',r'\b(?:do|does|did)n[’\x27]t\s+have\s+(no)\s+(?:'+ '|'.join(NOUNS.values())+r')\b',lambda m:emit('double_negative',*m.span(1),'any','Negative concord may be intentional dialect. Consider any only if standard edited narration is intended.',True))
        matches('redundant_at',r'\bwhere\s+(?:is|are)\s+(?:he|she|it|they|we|you)\s+(at)\?',lambda m:emit('redundant_at',m.start(1)-1,m.end(1),'','Where already asks for the location; retain at if it belongs to the character voice.',True))
        matches('their',r'(?:^|[.!?]\s+)(Their|There)\s+(?:going|coming)\s+to\s+(?:the|a)\s+\w+\.(?:$|\s)',lambda m:emit('their',*m.span(1),"they're",'This bounded statement needs a subject plus are before its progressive verb.'))
        matches('your',r'(?:^|[.!?]\s+)(Your)\s+(?:holding|carrying)\s+(?:the|a)\s+(?:wrong\s+)?(?:container|box|key|lantern)\.(?:$|\s)',lambda m:emit('your',*m.span(1),"you're",'This bounded statement needs you are before the ongoing action.'))
        matches('then_than',r'\b(?:larger|smaller|faster|slower|better|worse)\s+(then)\s+(?:the|another|any)\b',lambda m:emit('then_than',*m.span(1),'than','The comparative adjective introduces a comparison with the next noun phrase.'))
        matches('to_too',r'\b(?:is|are|was|were)\s+(to)\s+(?:heavy|large|small|late)\s+to\s+\w+\b',lambda m:emit('to_too',*m.span(1),'too','This adjective expresses excess before a to-infinitive.'))
        matches('reflexive_case',r'\bPlease\s+(?:give|send|bring)\s+(?:the|a)\s+\w+\s+to\s+(myself)\b',lambda m:emit('reflexive_case',*m.span(1),'me','The imperative addresses you, so myself has no matching first-person subject here.'))
        needed=enabled-LEXICAL
        triggers = {
            'fused': r'\b(?:opens|closed|stops|stopped|opens|opened)\s+(?:he|she|it|they|we|I)\b',
            'agreement': r'\b(?:'+ '|'.join(NUMBER)+r'|[A-Z][a-z]+ and [A-Z][a-z]+)\b.*?\b(?:is|are|am|was|were|has|have|do|does|'+ '|'.join(MORPH)+r')\b',
            'participle': r'\b(?:has|have|had)\s+(?:not\s+)?\w+\b',
            'modal_base': r'\b(?:can|could|may|might|must|shall|should|will|would)\s+\w+',
            'do_base': r"\b(?:do|does|did)(?:n['’]t)?\s+(?:not\s+)?\w+",
            'subject_case': r'\b(?:me|him|us|them)\b',
            'object_case': r'\b(?:I|he|she|we|they)\b',
            'reflexive': r'\b\w+(?:self|selves)\b',
            'who_subject': r'\b(?:whom|whomever)\b',
            'whom_formal': r'\bwho\b',
            'fragment': r'^\s*(?:because|although|unless)\b' if completed and config.grammar_optional else r'(?!)',
        }
        needed={k for k in needed if re.search(triggers[k],text,re.I)}
        if not needed or cancelled(): return out
        if not config.grammar_dialogue:
            visible=list(text)
            for a,b in quotes: visible[a:b]=' '*(b-a)
            if not any(re.search(triggers[k],''.join(visible),re.I) for k in needed): return out
        v=GrammarView(self.parser.parse(text));ts=v.tokens
        for i,t in enumerate(ts):
            if cancelled(): break
            w=t.text.lower()
            token_end=t.end
            if w=='i.' and t.dep=='conj': w='i';token_end-=1
            if 'agreement' in needed and t.dep in ('nsubj','nsubjpass'):
                n=v.number(i);h=ts[t.head]
                aux=[ts[j] for j in v.children[t.head] if ts[j].dep in ('aux','auxpass') and ts[j].tag in ('VBP','VBZ','VBD')]
                verb=aux[0] if len(aux)==1 else h
                vw=verb.text.lower();replacement=None
                region=text[t.start:verb.end].lower()
                if n and not any(x in region.split() for x in ('if','wish','would','as','than')) and t.start<verb.start:
                    if vw in ('is','are','am'): replacement=('am' if w=='i' and not any(ts[j].dep=='conj' for j in v.children[i]) else 'are' if n==2 else 'is')
                    elif vw=='was' and n==2: replacement='were'
                    elif vw in ('has','have'): replacement='have' if n==2 or w=='i' else 'has'
                    elif vw in ('does','do'): replacement='do' if n==2 or w=='i' else 'does'
                    elif vw in MORPH and verb.tag in ('VBP','VBZ') and not aux:
                        replacement=MORPH[vw][0 if n==2 or w=='i' else 1]
                    if replacement and replacement!=vw:
                        # Do not pile a verb correction onto an already conflicting determiner.
                        dets=[ts[j].text.lower() for j in v.children[i] if ts[j].dep=='det']
                        if not any(d in ('this','that') and n==2 or d in ('these','those') and n==1 for d in dets):
                            emit('agreement',verb.start,verb.end,replacement,f'“{t.text}” is the parsed grammatical subject; its '+('plural' if n==2 else 'singular')+' number determines “'+verb.text+'”, even across a describing phrase.')
            if t.dep=='aux' and 0<=t.head<len(ts):
                h=ts[t.head];hw=h.text.lower();forms=MORPH.get(hw)
                if not forms: continue
                gap=text[t.end:h.start].strip().lower() if t.end<=h.start else 'inverted'
                if gap not in ('','not',"n't",'n’t'): continue
                if w in ('has','have','had') and hw!=forms[3] and h.pos=='VERB':
                    emit('participle',h.start,h.end,forms[3],f'“{t.text}” is the perfect auxiliary of “{h.text}”; this verb needs its participle “{forms[3]}”.')
                if w in ('can','could','may','might','must','shall','should','will','would') and hw!=forms[0]:
                    emit('modal_base',h.start,h.end,forms[0],f'“{t.text}” supplies modality; “{h.text}” must use the base form.')
                if w in ('do','does','did') and hw!=forms[0]:
                    emit('do_base',h.start,h.end,forms[0],f'“{t.text}” carries tense, so its main verb takes the base form.')
            role=v.case_role(i)
            if role in ('nsubj','nsubjpass') and w in ('me','him','us','them'):
                emit('subject_case',t.start,t.end,{'me':'I','him':'he','us':'we','them':'they'}[w],f'“{t.text}” belongs to the subject of a parsed clause.')
            if role in ('dobj','pobj','dative') and w in ('i','he','she','we','they'):
                emit('object_case',t.start,token_end,{'i':'me','he':'him','she':'her','we':'us','they':'them'}[w],f'“{t.text}” belongs to a parsed object, so object case applies.')
            if role=='dobj' and w.endswith(('self','selves')):
                subjects=v.subject(t.head)
                if len(subjects)==1:
                    sw=ts[subjects[0]].text.lower();expected='themselves' if sw in NOUNS.values() else {'i':'myself','we':'ourselves','he':'himself','she':'herself','it':'itself'}.get(sw)
                    if expected and expected!=w: emit('reflexive',t.start,t.end,expected,f'The explicit subject “{ts[subjects[0]].text}” determines this local reflexive object.')
            if w in ('whom','whomever') and t.dep=='nsubj' and t.head==i+1 and ts[t.head].tag in ('VBZ','VBP','VBD','MD'):
                emit('who_subject',t.start,t.end,'who' if w=='whom' else 'whoever',f'“{t.text}” is the subject of “{ts[t.head].text}” inside its own clause.')
            if w=='who' and i>0 and ts[i-1].text.lower() in ('to','for','with','by','from') and i+1<len(ts) and ts[i+1].text.lower() in ('do','does','did','can','will','should'):
                emit('whom_formal',t.start,t.end,'whom','This pronoun is the preposition’s object. Who remains common informal usage.',True)
        if 'fused' in needed:
            for i,t in enumerate(ts):
                if t.dep=='ccomp' and t.tag in ('VBZ','VBP','VBD') and ts[t.head].text.lower() in ('opens','opened','stops','stopped','closed'):
                    subjects=v.subject(i)
                    if len(subjects)==1 and v.subject(t.head):
                        subject=ts[subjects[0]]
                        gap=text[ts[t.head].end:subject.start]
                        if gap.isspace() and subject.text.lower() in ('he','she','it','they','we','i'):
                            count=len(out)
                            emit('fused',subject.start,subject.end,None,'A finite pronoun-led statement immediately follows an intransitive predicate. Separate the statements with a period or semicolon if two statements are intended.')
                            if len(out)>count:
                                a=ts[t.head].end;b=subject.start
                                out[-1]=replace(out[-1],corrections=(
                                    Correction('Separate with semicolon',(TextEdit(a,b,text[a:b],'; '),)),
                                    Correction('Separate with period',(TextEdit(a,b,text[a:b],'. '),TextEdit(subject.start,subject.end,subject.text,subject.text[:1].upper()+subject.text[1:])))))
        if 'fragment' in needed and completed:
            for lo,hi in v.sentences:
                if ts[lo].text.lower() in ('because','although','unless') and ts[hi-1].text in ('.','!','?') and not any(t.text in (',',';',':') for t in ts[lo:hi]):
                    emit('fragment',ts[lo].start,ts[lo].end,None,'This dependent opening may lack a main clause. It can also be an intentional fiction fragment.',True)
        return out
