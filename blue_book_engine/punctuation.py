"""Conservative, offline punctuation patterns; no Qt imports or eager model loading."""
import re
from collections import OrderedDict
from dataclasses import replace
from . import Finding, CheckConfig, Category, Correction, TextEdit
from .rules import Severity
from .catalog import PUNCTUATION_RULES, PUNCTUATION_METADATA
from .commas import quoted_ranges
from .grammatical import GrammarView
from .parser import SpacyParser

RULE_MAP = {r.identifier.split('.')[1]: r for r in PUNCTUATION_RULES}
NONPROSE = re.compile(r'^\s*(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|```|~~~|>|\|)|https?://|www\.|`|\]\(|[/\\]\w+[/\\]|\w+\.(?:txt|md|py|json)\b')
NUM = r'(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)'

def _independent_pairs(parsed, offsets):
    """Find mixed separators with a complete statement on each side."""
    view = GrammarView(parsed)
    ts = view.tokens

    def statement(start, stop):
        for i in range(start, stop):
            if ts[i].dep not in ('ROOT', 'conj', 'ccomp', 'parataxis'):
                continue
            # A complement inside an opener ("Although she knew I tried")
            # does not make the whole opener an independent statement.
            if ts[i].dep != 'ROOT' and start <= ts[i].head < stop:
                continue
            if not any(start <= j < i for j in view.subject(i)):
                continue
            if any(ts[j].dep == 'mark' for j in view.children[i]):
                continue
            if ts[i].tag in ('VBD', 'VBP', 'VBZ') or any(
                    ts[j].dep.startswith('aux') and ts[j].tag in ('VBD', 'VBP', 'VBZ', 'MD')
                    for j in view.children[i]):
                return True
        return False

    independent = set()
    for lo, hi in view.sentences:
        pairs = [i for i in range(lo, hi-1) if ts[i].start in offsets
                 and ts[i+1].end == ts[i].start+2]
        for n, i in enumerate(pairs):
            left = pairs[n-1]+2 if n else lo
            right = pairs[n+1] if n+1 < len(pairs) else hi
            if (i+2 < right and ts[i+2].pos != 'CCONJ'
                    and statement(left, i) and statement(i+2, right)):
                independent.add(ts[i].start)
    return independent

class PunctuationAnalyzer:
    def __init__(self, parser=None):
        self.parser = parser if parser is not None else SpacyParser()
        self.cache = OrderedDict()
        self.hits = self.misses = 0

    def check(self, text, config=None, *, revision=0, cancelled=lambda: False,
              completed=False, continuation=False, incoming_brackets=()):
        config = config or CheckConfig()
        if cancelled(): return []
        enabled = tuple(k for k,r in RULE_MAP.items() if config.is_enabled(r))
        if not enabled or not text: return []
        key = (text, enabled, config.punctuation_optional, config.punctuation_narration,
               config.punctuation_dialogue, config.em_dash_spacing,
               config.ellipsis_representation, completed, continuation, tuple(incoming_brackets))
        if key in self.cache:
            self.hits += 1
            self.cache.move_to_end(key)
            return [replace(f, revision=revision) for f in self.cache[key]]
        self.misses += 1
        findings = self._check(text, config, revision=revision, cancelled=cancelled,
            completed=completed, continuation=continuation, incoming_brackets=incoming_brackets)
        if not cancelled() and len(text)<=8192 and len(findings)<=128:
            self.cache[key] = tuple(findings)
            while len(self.cache)>256: self.cache.popitem(last=False)
        return findings

    def _check(self, text, config=None, *, revision=0, cancelled=lambda: False,
              completed=False, continuation=False, incoming_brackets=()):
        """completed explicitly opts into unmatched opening diagnostics. Default is live-safe."""
        config = config or CheckConfig()
        enabled = {k for k,r in RULE_MAP.items() if config.is_enabled(r)}
        if not text or not enabled or cancelled(): return []
        if NONPROSE.search(text) or '=' in text or re.search(r'\b\d+\s*[+*/]\s*\d',text) or len(text)>24000: return []
        quotes = quoted_ranges(text,continuation)
        result = []
        def emit(key,a,b,replacement,why,optional=False,edits=None,*,label=None):
            if key not in enabled or cancelled(): return
            optional |= not RULE_MAP[key].enabled
            if optional and not config.punctuation_optional: return
            dialogue = any(x<=a<y for x,y in quotes)
            if dialogue and not config.punctuation_dialogue or not dialogue and not config.punctuation_narration: return
            rule = RULE_MAP[key]; meta=PUNCTUATION_METADATA[rule.identifier]
            correction = Correction('Apply: '+(label or rule.name),
                                    tuple(edits) if edits else (TextEdit(a,b,text[a:b],replacement),))
            result.append(Finding(rule.identifier,a,b,rule.description+' '+why,
                severity=Severity.SUGGESTION if optional else Severity.WARNING,
                definite=not optional,category=Category.PUNCTUATION,rule_name=rule.name,
                original_text=text[a:b],source_reference=meta['source_title']+' — '+meta['source_section'],
                revision=revision,classification='optional' if optional else 'definite',corrections=(correction,),
                display_start=max(0,a-1) if a==b else a,display_end=max(1,b)))
        if 'comma_semicolon' in enabled:
            pairs = list(re.finditer(r',;|;,', text))
            offsets = {m.start() for m in pairs if m.end() < len(text)}
            independent = _independent_pairs(self.parser.parse(text), offsets) if offsets else set()
            for m in pairs:
                if m.start() in independent:
                    at = m.start() + m[0].index(',')
                    emit('comma_semicolon', at, at+1, '', 'Both clauses can stand alone. Keep the semicolon.',
                         label='remove the comma')
                else:
                    at = m.start() + m[0].index(';')
                    emit('comma_semicolon', at, at+1, '', 'Keep the comma here. A semicolon between clauses requires two independent statements.',
                         label='remove the semicolon')
        patterns = [
          ('period_abbreviation',r'\b(?:Dr|Mr|Mrs|Ms|Jr|Sr|etc|[A-Z])\.\.(?!\.)',lambda m:(m.end()-1,m.end(),'')),
          ('question_period',r'\?\.(?!\.)',lambda m:(m.end()-1,m.end(),'')),
          ('exclamation_period',r'!\.(?!\.)',lambda m:(m.end()-1,m.end(),'')),
          ('exclamation_comma',r'!(?:,([”"])|([”"]),)',lambda m:(m.start()+1 if m[1] else m.end()-1,m.start()+2 if m[1] else m.end(),'')),
          ('question_comma',r'\?(?:,([”"])|([”"]),)',lambda m:(m.start()+1 if m[1] else m.end()-1,m.start()+2 if m[1] else m.end(),'')),
          ('its_contraction',r'\b[Ii]ts(?=\s+(?:raining|snowing|been)\b)',lambda m:(m.start(),m.end(),m[0][:2]+('’' if '’' in text else "'")+m[0][2:])),
          ('pronoun_possessive',r'\b(?:your|her|our|their)[’\x27]s\b',lambda m:(m.start(),m.end(),m[0].replace('’','').replace("'",''))),
          ('hyphen_adverb',r'\b(?:highly|deeply|newly|finely|extremely|very)-(?=[a-z])',lambda m:(m.end()-1,m.end(),' ')),
          ('hyphen_number',r'\b(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety) (?:one|two|three|four|five|six|seven|eight|nine)\b(?!-)',lambda m:(m.start(),m.end(),m[0].replace(' ','-'))),

          ('range_dash',r'\b\d{4}(-)\d{4}\b',lambda m:(m.start(1),m.end(1),'–')),
          ('ellipsis_count',r'(?<!\.)\.{2}(?!\.)|(?<!\.)\.{4}(?=\?)|(?<!\.)\.{5,}(?!\.)',lambda m:(m.start(),m.end(),'...')),
        ]
        for key,pattern,span in patterns:
            if key in enabled:
                for m in re.finditer(pattern,text):
                    a,b,replacement=span(m)
                    emit(key,a,b,replacement,'The marked sequence is ‘'+m[0]+'’.')
        for key,mark in [('quote_period','.'),('quote_comma',',')]:
            if key in enabled:
                for m in re.finditer(r'([”"])(' + re.escape(mark) + r')(?![.\d])',text):
                    # Require an actual paired double quotation, not a measurement or lone mark.
                    if not any(y==m.start()+1 and (x==0 or not text[x-1].isalnum()) for x,y in quotes): continue
                    if m.start() and text[m.start()-1] in '.!?…—': continue
                    emit(key,m.start(),m.end(),mark+m[1],'This closing double quotation follows quoted material.')
        if 'spacing' in enabled and '  ' in text:
            for m in re.finditer(r'(?<=[.!?;:,]) {2,}(?=\S)',text):
                emit('spacing',*m.span(),' ','This is a typography preference after punctuation.',True)
            if '|' not in text and '\t' not in text:
                for m in re.finditer(r'(?<=[a-zA-Z])  (?=[a-zA-Z])',text):
                    emit('spacing',*m.span(),' ','Two spaces occur between words. Remove one if unintended.')
        if 'hyphen_compound' in enabled:
            for m in re.finditer(r'\b'+NUM+r'( )(?:legged|eyed|winged)\s+(?!(?:and|or|but|are|is|was|were)\b)[a-z]+\b',text,re.I):
                emit('hyphen_compound',*m.span(1),'-',f'In “{m[0]}” the two modifiers work together.')
        if 'its_contraction' in enabled:
            for m in re.finditer(r'(?:^|[.!?]\s+|[“"\n])(Its)\s+(?:covered (?:with|in|by)|carrying (?:a|an|the)|holding (?:a|an|the))\b',text):
                if not re.search(r'\b(?:is|was|has|will|would|could|might|seems|makes)\b',re.split(r'[.!?\n]',text[m.end():],1)[0]):
                    emit('its_contraction',*m.span(1),'It’s' if '’' in text and "'" not in text else "It's",'The opening describes a state or ongoing action. Read it as “it is.”')
        if 'its_possessive' in enabled:
            for m in re.finditer(r"\bit['’]s(\s+(?:(?:mechanical|metal|old|new|left|right|outer|inner|broken)\s+)?(?:own|battery|batteries|wings|tail|surface|engine|edge|fingers|arms|legs|head|eyes|creases|doors|wheels)\b)",text):
                if (re.search(r'\b(?:lost|raises|raised|spread|lowers|lowered|paints|painted|opened|closed|damaged|lifted|folds?|folded|along|across|beneath|under|against|around|near|on|from|with)\s+$',text[:m.start()],re.I)
                        or re.match(r'\s+(?:\w+\s+)?(?:fingers|wings|eyes|arms|legs|doors|wheels)\s+(?:opens?|closes?|moves?|folds?|turns?|are|were)\b',text[m.start(1):])):
                    emit('its_possessive',m.start(),m.start(1),'its',f'“{m[1].strip()}” names a part belonging to something here. Use possessive “its”.')
        if 'hyphen_age' in enabled:
            for m in re.finditer(r'\b('+NUM+r')[ -]year[ -]old(?=\s+(?:child|boy|girl|robot|machine|ship)\b)',text,re.I):
                replacement=re.sub('[ -]','-',m[0])
                if replacement!=m[0]: emit('hyphen_age',m.start(),m.end(),replacement,'A singular-unit age modifies the following noun.')
        if 'direct_question' in enabled:
            for m in re.finditer(r'(?:^|[“"]|[.!?]\s+)((?:Where|When|How|Why)\s+(?:is|are|was|were|do|does|did|can|will)\s+[^.!?“”"\n]+)\.',text):
                emit('direct_question',m.end()-1,m.end(),'?', 'This has explicit question-word/auxiliary order.',True)
        if 'indirect_question' in enabled:
            for m in re.finditer(r'\b(?:She|He|They|I)\s+(?:asks?|asked|wonders?|wondered)\s+(?:where|when|whether|if|how)\b[^.!?\n]*\?',text):
                emit('indirect_question',m.end()-1,m.end(),'.','A reporting verb introduces an embedded question.',True)
        if 'dash_spacing' in enabled and config.em_dash_spacing in ('closed','spaced'):
            for m in re.finditer(r'(?<=\w) *— *(?=\w)',text):
                replacement='—' if config.em_dash_spacing=='closed' else ' — '
                if m[0]!=replacement: emit('dash_spacing',m.start(),m.end(),replacement,'The selected dash spacing preference differs.',True)
        if 'ellipsis_form' in enabled and config.ellipsis_representation in ('unicode','dots'):
            pattern=r'(?<!\.)\.{3}(?!\.)' if config.ellipsis_representation=='unicode' else '…'
            for m in re.finditer(pattern,text):
                emit('ellipsis_form',m.start(),m.end(),'…' if config.ellipsis_representation=='unicode' else '...', 'The selected ellipsis representation differs.',True)
        stack=[(c,-1) for c in incoming_brackets]
        for i,c in enumerate(text):
            if c in '([': stack.append((c,i))
            elif c in ')]':
                if stack and stack[-1][0]=={')':'(',']':'['}[c]: stack.pop()
                elif stack:
                    expected={'(':')','[':']'}[stack.pop()[0]]
                    emit('delimiter',i,i+1,expected,'The closing delimiter does not match the nearest opening delimiter.')
                else: emit('delimiter',i,i+1,'','There is no opening delimiter in this prose paragraph.')
        if completed:
            for c,i in stack:
                if i < 0: continue
                emit('delimiter',len(text),len(text),{'(':')','[':']'}[c],'The finalized paragraph leaves this aside open.')
            if not continuation and quotes and quotes[-1][1]==len(text) and text[-1:] not in '”"':
                emit('quote_unmatched',len(text),len(text),'”' if text[quotes[-1][0]]=='“' else '"','The finalized passage leaves its double quotation open.',True)
        if 'parenthesis_period' in enabled:
            for m in re.finditer(r'(?<=[a-z]) \(([a-z][^()!?]*?)\.\)(?!\.)',text):
                at=m.end()-2
                emit('parenthesis_period',at,m.end(),').','This lowercase aside continues the surrounding sentence.')
        # Parse only when a candidate requires syntax, sharing the same cache as commas.
        candidates = (('missing_period' in enabled and completed and re.search(r'[a-z]$', text) and len(text.split())>=5) or
                      'semicolon_dependent' in enabled and '; because ' in text or
                      'semicolon_transition' in enabled and re.search(r';\s*(?:however|therefore|nevertheless)\s',text,re.I) or
                      'colon_object' in enabled and re.search(r'\w:\s+\w.*,',text))
        if candidates and not cancelled():
            ts=self.parser.parse(text).tokens
            def clause(tokens):
                return any(t.dep in ('nsubj','nsubjpass') for t in tokens) and any(t.pos in ('VERB','AUX') for t in tokens)
            if 'missing_period' in enabled and completed and re.search(r'[a-z]$',text) and len(text.split())>=5:
                roots=[(i,t) for i,t in enumerate(ts) if t.dep=='ROOT' and t.tag in ('VBD','VBP','VBZ')]
                if len(roots)==1 and any(t.dep in ('nsubj','nsubjpass') and t.head==roots[0][0] for t in ts) and not any(c in text for c in '“”"—…:?!'):
                    emit('missing_period',len(text),len(text),'.','The finalized prose has a parsed finite predicate and subject.',True)
            for i,t in enumerate(ts):
                if t.text==';' and i+1<len(ts):
                    left=ts[:i]; right=ts[i+1:]
                    if len([x for x in ts if x.text==';'])==1 and not any(x.text==',' for x in ts) and ts[i+1].text.lower()=='because' and clause(left) and clause(right):
                        emit('semicolon_dependent',t.start,t.end,'','Both sides have predicates, but because makes the second clause dependent.')
                    if ts[i+1].text.lower() in ('however','therefore','nevertheless') and i+2<len(ts) and ts[i+2].text not in (',',';') and clause(right):
                        emit('semicolon_transition',ts[i+1].end,ts[i+1].end,',','A conjunctive transition follows this semicolon.',True)
                if t.text==':' and i and i+1<len(ts) and ts[i-1].pos=='VERB' and ts[i-1].lemma not in ('say','ask','write'):
                    if clause(ts[:i]) and any(x.text==',' for x in ts[i+1:]) and not clause(ts[i+1:]):
                        emit('colon_object',t.start,t.end,'','The verb immediately precedes a list without an independent lead-in.',True)
        # A duplicate abbreviation period is not simultaneously a malformed ellipsis.
        abbreviation = [(f.start,f.end) for f in result if f.rule_id=='punctuation.period_abbreviation']
        return [f for f in result if f.rule_id!='punctuation.ellipsis_count' or
                not any(a<f.end and b>f.start for a,b in abbreviation)]
