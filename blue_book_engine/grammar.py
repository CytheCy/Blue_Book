"""Bounded fiction-aware core grammar. No Qt, cloud or model-specific objects."""
import re
from dataclasses import replace
from . import Finding, CheckConfig, Category, Correction, TextEdit
from .catalog import GRAMMAR_RULES, GRAMMAR_METADATA
from .rules import Severity
from .parser import SpacyParser
from .commas import quoted_ranges
from .grammatical import GrammarView, NUMBER, NOUNS, MORPH, PRESENT, VARIABLE_NUMBER

RULE_MAP={r.identifier:r for r in GRAMMAR_RULES}
LEXICAL={'passed','supposed','affect','whose','lose','were','their','your','then_than','to_too','reflexive_case','existential','progressive','comparison','article','demonstrative','could_have','should_have','would_have','parallel','double_negative','redundant_at'}
SOUNDS={**dict.fromkeys(('umbrella','apple','orange','engine','empty','old','hour','honest','honor','MRI','FBI'),True),**dict.fromkeys(('university','uniform','unicorn','unit','European','one','robot','machine','container','USB','NASA'),False)}

SOUNDS.update(dict.fromkeys("enormous ancient unusual ordinary open honest angry expensive icy abandoned urgent".split(), True))
SOUNDS.update(dict.fromkeys("wooden table chair small metal bright heavy broken large narrow dark red quiet".split(), False))
PARTICIPLES = frozenset(row[3] for row in MORPH.values()) | frozenset(
    "brought tested left known found told called asked helped tried done heard stayed sold danced liked bought seen given come made read kept met paid sent lost gone fallen".split())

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
            if not optional and (dialogue or key=='were'):
                if not config.grammar_probable or config.grammar_suppress_uncertain: return
            rid='grammar.'+key;r=RULE_MAP[rid];m=GRAMMAR_METADATA[rid]
            if replacement is not None and text[a:b] != "I" and text[a:b][:1].isupper(): replacement=replacement[:1].upper()+replacement[1:]
            if replacement and text[a:b].isupper() and len(text[a:b])>1: replacement=replacement.upper()
            if replacement and "'" in replacement and "’" in text and "'" not in text:
                replacement=replacement.replace("'", "’")
            edits=() if replacement is None else (Correction('Replace with '+replacement,(TextEdit(a,b,text[a:b],replacement),)),)
            classification='optional' if optional else 'probable' if dialogue or key=='were' else 'definite'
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
            for m in re.finditer(r'\b([Aa]n?)\s+([A-Za-z]+)\b',text):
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
            matches(key,r'\b'+modal+r'\s+(of)\s+(\w+)\b',lambda m,k=key:emit(k,*m.span(1),'have',f'“{modal}” needs the auxiliary “have” before the participle “{m[2]}”.') if m[2].lower() in PARTICIPLES or re.fullmatch(r'[a-z]{3,}ed',m[2],re.I) else None)
        matches('parallel',r'\b\w+ing,\s+\w+ing,?\s+and\s+(to\s+\w+)\b',lambda m:emit('parallel',*m.span(1),None,'Two -ing elements precede this infinitive. Review whether they share a grammatical role; different roles can be valid.',True))
        matches('double_negative',r'\b(?:do|does|did)n[’\x27]t\s+have\s+(no)\s+(?:'+ '|'.join(NOUNS.values())+r')\b',lambda m:emit('double_negative',*m.span(1),'any','Negative concord may be intentional dialect. Consider any only if standard edited narration is intended.',True))
        matches('redundant_at',r'\bwhere\s+(?:is|are)\s+(?:he|she|it|they|we|you)\s+(at)\?',lambda m:emit('redundant_at',m.start(1)-1,m.end(1),'','Where already asks for the location; retain at if it belongs to the character voice.',True))
        matches('their',r'(?:^|[.!?]\s+|[“"])(Their|There)\s+(?:going|coming)\s+to\s+(?:the|a)\s+\w+\.(?=$|\s|[”"])',lambda m:emit('their',*m.span(1),"they're",'This bounded statement needs a subject plus are before its progressive verb.'))
        matches('your',r'(?:^|[.!?]\s+|[“"])(Your)\s+(?:holding|carrying)\s+(?:the|a)\s+(?:wrong\s+)?(?:container|box|key|lantern)\.(?=$|\s|[”"])',lambda m:emit('your',*m.span(1),"you're",'This bounded statement needs you are before the ongoing action.'))
        matches('then_than',r'\b(?:larger|smaller|faster|slower|better|worse|taller|cleaner|shorter|older|younger|colder|warmer|higher|lower|brighter|longer|darker|lighter|less|more (?:expensive|difficult|dangerous|important))\s+(then)\s+(?:the|another|any|his|hers|ours|theirs|mine|yours|an?|I|we|it|they|you|she|he|water|air|oxygen|gold)\b',lambda m:emit('then_than',*m.span(1),'than',f'“{m[0]}” compares two terms. Use “than” for comparison and “then” for time.'))
        matches('to_too',r'\b(?:is|are|was|were)\s+(to)\s+(?:heavy|large|small|late)\s+to\s+\w+\b',lambda m:emit('to_too',*m.span(1),'too','This adjective expresses excess before a to-infinitive.'))
        matches('reflexive_case',r'\bPlease\s+(?:give|send|bring)\s+(?:the|a)\s+\w+\s+to\s+(myself)\b',lambda m:emit('reflexive_case',*m.span(1),'me','The imperative addresses you, so myself has no matching first-person subject here.'))
        # Require a syntactic frame, never replace a homophone in isolation.
        frames = (
            ('to_too', r'\b(?:spent|spend|paid|pay|ate|eat|drank|drink|cost|costs)\s+(two|to)\s+(?:much|little)\b','too'),
            ('passed', r'\b(?:walks?|walked|runs?|ran|drives?|drove|marches|marched|rises|rose|floats?|floated|flies|flew)\s+(passed)\s+(?:the|an?|my|our|his|her|their)\b', 'past'),
            ('supposed', r'\b(?:am|is|are|was|were|be|been)\s+(?:not\s+)?(suppose)\s+to\s+[a-z]+\b', 'supposed'),
            ('lose', r'\b(?:will|might|could|may|would|to)\s+(loose)\s+(?:sight of|track of|control of|consciousness|patience)\b', 'lose'),
            ('whose', r'(?:^|[“"\n]|[.!?]\s+)(Whose)\s+(?:holding|taking|driving|wearing|carrying)\s+(?:the|an?|my|your)\s+\w+\?', "who's"),
            ('whose', r"(?:^|[“\"\n]|[.!?]\s+)(Who['’]s)\s+\w+\s+(?:is|was)\s+(?:this|that)\?", 'whose'),
            ('your', r'(?:^|[“"\n]|[.!?]\s+)(Your)\s+going\s+to\s+(?:need|want|have|be|get|see|die|regret|lose|find)\b(?![^.!?,”"\n]*\b(?:is|was|has|will|would|could|might|seems|makes)\b)[^.!?,”"\n]{0,60}[.!]', "you're"),
            ('were', r'(?:^|[“"\n]|[.!?]\s+)(Were)\s+(?:just\s+)?(?:looking around|going home|leaving|coming back|waiting here)[.!]', "we're"),
            ('to_too', r'\b(?:is|are|was|were)\s+(two)\s+(?:heavy|large|small|late)\s+to\s+\w+\b','too'),
        )
        for key,pattern,fix in frames:
            matches(key,pattern,lambda m:emit(key,*m.span(1),fix,f'In “{m[0].strip()}” use “{fix}” here.'))
        matches('affect',r'\b(?:will|might|could|may|would|can)\s+(effect)\s+(?:the|our|your)\s+(?:pumps?|motors?|engines?|sensors?|lights?|equipment|health|hearing|vision|pay|salary|income)\b',
                lambda m:emit('affect',*m.span(1),None,f'If “{m[0]}” describes an influence on something already present, use affect.'))
        matches('agreement',r'(?:^|[.!?]\s+|\n)(?:beside|along|over|behind|beneath|near|beyond|against|under)\s+(?:the|a)\s+(?:\w+\s+){1,3}?(stands|lies|sits|hangs)\s+((?:two|three|four|five|six|seven|eight|nine|ten|several|many|[2-9])\s+(?:\w+\s+){0,2}?\w+s)(?=[.,;!]|$)',
                lambda m:emit('agreement',*m.span(1),m[1][:-1],f'The plural subject “{m[2]}” follows the verb after a location. Use “{m[1][:-1]}”.'))
        matches('agreement',r'(?:^|[.!?]\s+|\n)(?:inside|outside|above|below|behind|beside|beneath|under|near|over|beyond)(?:\s+(?:the|a)(?:\s+\w+){1,3}?)?\s+(is|was)\s+((?:two|three|four|five|six|seven|eight|nine|ten|several|many|[2-9])\s+(?:\w+\s+){0,2}?\w+s)(?=[.!;]|$)',
               lambda m:emit('agreement',*m.span(1),'are' if m[1].lower()=='is' else 'were',f'The counted plural “{m[2]}” follows “{m[1]}” after a location. Use the plural verb.') if m[2].split()[-1].lower() not in VARIABLE_NUMBER else None)
        needed=enabled-LEXICAL
        triggers = {
            'fused': r'\b(?:opens|closed|stops|stopped|opens|opened)\s+(?:he|she|it|they|we|I)\b',
            'agreement': r'\b(?:is|are|am|was|were|has|have|do|does|'+ '|'.join(PRESENT)+r')\b',
            'participle': r"(?:\b(?:has|have|had)|['’]ve)\s+(?:not\s+)?\w+\b",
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
            if ('agreement' in needed and w in ('are','were') and t.dep=='ROOT'
                    and not any(ts[j].text=='?' for j in v.children[i])
                    and not v.subject(i) and i+2<len(ts) and ts[i+1].text.lower() in ('a','an')):
                noun=ts[i+2]
                if (noun.head==i and noun.tag=='NN' and noun.dep=='attr'
                        and noun.text.lower() not in VARIABLE_NUMBER | {'number','variety','range','handful'}
                        and not any(ts[j].dep in ('conj','cc') for j in v.children[i+2])
                        and any(ts[j].dep=='prep' and j<i and ts[j].text.lower() in
                                ('inside','outside','below','over','under','behind','near','beneath')
                                for j in v.children[i])):
                    replacement='is' if w=='are' else 'was'
                    emit('agreement',t.start,t.end,replacement,
                         f'The singular subject “{text[ts[i+1].start:noun.end]}” follows “{t.text}” after a location. Use “{replacement}”.')
            if 'agreement' in needed and t.dep in ('nsubj','nsubjpass'):
                n=v.nominal_number(i);h=ts[t.head]
                head=t
                if (w in ('who','that','which') and h.dep=='relcl' and h.head==i-1
                        and ts[h.head].tag in ('NN','NNS') and ts[h.head].dep!='conj'):
                    head=ts[h.head]
                    n=v.nominal_number(h.head)
                if w=='one' and re.match(r'\s+of\s+(?:the|our|my|those)\b',text[t.end:],re.I) and not any(ts[j].dep=='conj' for j in v.children[i]):
                    n=1
                verb=v.finite_verb(t.head)
                if verb is None:
                    # Other checks (e.g. pronoun case) still need this token.
                    n=None
                    verb=h
                aux=verb is not h
                vw=verb.text.lower();replacement=None
                region=text[t.start:verb.end].lower()
                prefix=re.split(r'[.!?;\n]',text[max(0,t.start-100):t.start].lower())[-1]
                # A detached parenthetical can share a spurious subject with
                # the main verb. Require a local pronoun after its own comma.
                local_aside = i>0 and ts[i-1].text==',' and t.tag=='PRP' and t.end+1==verb.start
                if ((len(v.subject(t.head)) != 1 and not local_aside) or vw == 'be'
                        or (h.dep in ('aux','auxpass') and not
                            (t.tag=='PRP' and vw in ('is','are','have','has','do','does') and i+1==t.head))
                        or (h.dep in ('xcomp','ccomp') and verb.tag in ('VB','VBP')
                            and ts[h.head].text.lower() in ('see','saw','watch','watched','hear','heard','let','make','made','help','helped'))):
                    n=None
                if vw=='do' and re.search(r'\b(if|when|unless|whenever)\b[^,]*$',prefix):
                    n=None
                if vw=='were' and n==1 and w not in ('either','neither') and not re.search(r'\b(if|unless|wish|wishes|wished|as|though|suppose|whether|would|rather|only|lest|provided)\b',prefix):
                    replacement='was'
                if verb.tag=='VB' and (verb.dep!='ROOT' or re.search(r'\b(that|if|unless|lest|demand|insist|require|suggest)\b',prefix)):
                    n=None
                if n and not any(x in region.split() for x in ('if','wish','would','as','than')) and t.start<verb.start:
                    if vw in ('is','are','am'): replacement=('am' if w=='i' and not any(ts[j].dep=='conj' for j in v.children[i]) else 'are' if n==2 else 'is')
                    elif vw=='was' and n==2: replacement='were'
                    elif vw in ('has','have'): replacement='have' if n==2 or w=='i' else 'has'
                    elif vw in ('does','do'): replacement='do' if n==2 or w=='i' else 'does'
                    elif vw in PRESENT and verb.tag in ('VBP','VBZ','VB') and not aux:
                        replacement=PRESENT[vw][0 if n==2 or w=='i' else 1]
                    if replacement and replacement!=vw:
                        # Do not pile a verb correction onto an already conflicting determiner.
                        dets=[ts[j].text.lower() for j in v.children[i] if ts[j].dep=='det']
                        if not any(d in ('this','that') and n==2 or d in ('these','those') and n==1 for d in dets):
                            number='plural' if n==2 else 'singular'
                            gap=text[t.end:verb.start].strip()
                            note=f' “{gap}” does not control the verb.' if w not in ('some','number') and gap.lower().startswith(('of ','near ','in ','with ','that ','who ','on ','behind ')) else ''
                            dialect=re.search(r"\b\w+in[’']\s+[^.!?\n]{0,72}$",text[max(0,t.start-90):t.start])
                            if dialect:
                                emit('agreement',verb.start,verb.end,None,f'Standard agreement with “{head.text}” gives “{replacement}”. Keep the original if the surrounding voice is intentional.',True)
                            else:
                                emit('agreement',verb.start,verb.end,replacement,f'The subject headed by “{head.text}” takes a {number} verb.{note} Replace “{verb.text}” with “{replacement}”.')
                    if n==2 and not aux and verb.tag in ('VBZ','VBP') and vw in MORPH:
                        for j in v.children[t.head]:
                            other=ts[j]
                            forms=MORPH.get(other.text.lower())
                            if forms and forms[0]!=other.text.lower() and other.dep=='conj' and other.tag=='VBZ' and not v.subject(j) and text[verb.end:other.start].strip().lower() in ('and','or'):
                                emit('agreement',other.start,other.end,forms[0],f'“{other.text}” shares the plural subject “{head.text}” with “{verb.text}”. Use “{forms[0]}”.')
            if t.dep=='aux' and 0<=t.head<len(ts):
                h=ts[t.head];hw=h.text.lower();forms=MORPH.get(hw)
                if hw in ('come','comes','came'): forms=('come','comes','came','come')
                if hw in ('make','makes','made'): forms=('make','makes','made','made')
                if not forms: continue
                gap=text[t.end:h.start].strip().lower() if t.end<=h.start else 'inverted'
                if gap not in ('','not',"n't",'n’t'): continue
                if w in ('has','have','had',"'ve",'’ve') and hw!=forms[3] and h.pos=='VERB' and h.tag!='VBG':
                    emit('participle',h.start,h.end,forms[3],f'“{t.text}” is the perfect auxiliary of “{h.text}”; this verb needs its participle “{forms[3]}”.')
                if w in ('can','could','may','might','must','shall','should','will','would') and hw!=forms[0]:
                    emit('modal_base',h.start,h.end,forms[0],f'“{t.text}” supplies modality; “{h.text}” must use the base form.')
                if w in ('do','does','did') and hw!=forms[0]:
                    emit('do_base',h.start,h.end,forms[0],f'“{t.text}” carries tense, so its main verb takes the base form.')
            role=v.case_role(i)
            # Object pronouns can be logical subjects of a nonfinite complement
            # (let them leave, saw him running, made me nervous).
            if (role in ('nsubj','nsubjpass') and w in ('me','him','us','them')
                    and (t.dep=='conj' or ts[t.head].dep=='ROOT'
                         or ts[t.head].tag in ('VBP','VBZ','VBD','MD'))
                    and not (ts[t.head].dep in ('ccomp','xcomp') and ts[t.head].tag not in ('VBP','VBZ','MD'))):
                emit('subject_case',t.start,t.end,{'me':'I','him':'he','us':'we','them':'they'}[w],f'“{t.text}” belongs to the subject of a parsed clause.')
            if (role in ('dobj','pobj','dative') and w in ('i','he','she','we','they')
                    and ts[t.head].text.lower() not in ('than','as')
                    # A final particle can be mistaken for a preposition in
                    # "as the train rolled by he waved".
                    and not (role=='pobj' and i+1<len(ts) and ts[i+1].tag in
                             ('VBD','VBZ','VBP','MD') and ts[t.head].text.lower() in
                             ('by','past','through','over','around','off','out'))
                    and not (t.head==i-1 and i>=2 and ts[i-2].text in ('”','"'))):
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
                    if any(ts[j].text.lower() in ('when','if','after','before','once','while','unless','whenever','until','as','because')
                           for j in v.children[t.head]):
                        continue
                    subjects=v.subject(i)
                    if len(subjects)==1 and v.subject(t.head):
                        subject=ts[subjects[0]]
                        # "opens it's wings" has a possessive error, not a
                        # missing clause boundary before a new statement.
                        if (subject.text.lower()=='it' and t.text.lower() in ("'s","’s")
                                and i+1<len(ts) and ts[i+1].tag in ('NN','NNS','JJ')):
                            continue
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
