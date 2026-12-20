"""Offset-preserving, conservative prose regions; uncertain quotes are explicit."""
import re
from dataclasses import dataclass
from .delimiters import DelimiterState, advance
from .tokenization import EXCLUDED

SPEECH = r'(?:says?|said|asks?|asked|repl(?:y|ies|ied)|answers?|answered|whispers?|whispered|shouts?|shouted|mutters?|muttered|murmurs?|murmured|calls?|called|yells?|yelled)'
SUBJECT = r'(?:[Hh]e|[Ss]he|[Tt]hey|[Ii]t|[Ii]|[Ww]e|[Yy]ou|[A-Z][\w’\x27-]+)'
TAG = re.compile(r'\s*('+SUBJECT+r')\s+('+SPEECH+r')\b')

def attributed_question(body, verb):
    """Only the last sentence of a quotation governs its terminal mark."""
    last = re.split(r'[.!?]\s+', body)[-1]
    if re.match(r'(?:Where|When|Why|How|What)\s+(?:is|are|was|were|do|does|did|can|will|would|could)\s+(?:I|we|she|he|they|it|you|the|my|your|our|this|that)\b', last):
        return True
    return verb in ('asks', 'asked') and bool(re.match(
        r'(?:Have|Has|Had|Will|Would|Did|Do|Does|Are|Is|Can|Could|Should|Were|Was)\s+(?:you|we|they|she|he|it|I|there)\b', last))

@dataclass(frozen=True)
class Region:
    start: int
    end: int
    kind: str
    certain: bool = True
    role: str = ""

@dataclass(frozen=True)
class RegionMap:
    regions: tuple[Region, ...]
    outgoing: DelimiterState

    def at(self, offset):
        matches = [r for r in self.regions if r.start <= offset < r.end]
        priority={'narration':0,'emphasis':1,'quoted':2,'dialogue':2,'nested':3,'tag':3,'action':3,'monologue':4,'nonprose':5}
        return max(matches,key=lambda r:priority.get(r.kind,0)) if matches else Region(offset, offset, 'narration')


def classify(text, incoming=DelimiterState()):
    regions = [Region(0, len(text), 'narration')]
    opened = 0 if incoming.quote else None
    quote = incoming.quote
    first = len(text)-len(text.lstrip())
    for i,c in enumerate(text):
        if c not in '“”"': continue
        if opened is None and c in '“"':
            opened=i; quote=c
        elif opened is not None:
            if i == first and c == quote: continue
            if c == ('”' if quote=='“' else '"'):
                tag=TAG.match(text,i+1)
                if tag and re.match(r'\s+(?:a|an|the|for|nothing|everything)\b',text[tag.end():],re.I):tag=None
                before=text[max(0,opened-100):opened]
                attributed=bool(tag or re.search(SPEECH+r'\s*[, :]\s*$',before,re.I))
                regions.append(Region(opened,i+1,'dialogue' if attributed else 'quoted',attributed,'interrupted_speech' if text[max(opened,i-1):i] in ('—','…') else 'spoken' if attributed else 'uncertain_quotation'))
                if tag: regions.append(Region(i+1,tag.end(),'tag'))
                opened=None;quote=''
    if opened is not None: regions.append(Region(opened,len(text),'quoted',False))
    for m in re.finditer(r'‘[^’]+’',text):
        if any(r.kind in ('quoted','dialogue') and r.start<m.start()<r.end for r in regions): regions.append(Region(*m.span(),'nested',False))
    for m in re.finditer(r'[”"]\s+('+SUBJECT+r'\s+(?:opens?|opened|closes?|closed|turns?|turned|reaches?|reached)\b[^.!?]*[.!?]?)',text):
        regions.append(Region(*m.span(1),'action',False))
    # Formatting never implies internal monologue. Explicit thought markers only.
    for m in re.finditer(r'<!-- thought -->(.*?)<!-- /thought -->',text,re.S):
        regions.append(Region(*m.span(1),'monologue'))
    for m in re.finditer(r'(?<!\*)\*[^*\n]+\*(?!\*)|_[^_\n]+_',text):
        regions.append(Region(*m.span(),'emphasis',False))
    for m in EXCLUDED.finditer(text): regions.append(Region(*m.span(),'nonprose'))
    if text.lstrip().startswith(('# ', '---', '***', '```', '~~~')):
        regions.append(Region(0,len(text),'nonprose'))
    return RegionMap(tuple(regions),advance(text,incoming))
