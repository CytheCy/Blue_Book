"""Small immutable paragraph boundary state. Recompute until outgoing state stabilizes."""
from dataclasses import dataclass

@dataclass(frozen=True)
class DelimiterState:
    quote: str = ''
    brackets: tuple[str, ...] = ()

def advance(text, incoming=DelimiterState()):
    quote=incoming.quote
    stack=list(incoming.brackets)
    first=len(text)-len(text.lstrip())
    for i,c in enumerate(text):
        if c=='“':
            # Repeated opening at a paragraph boundary continues the same speaker.
            if not (i==first and quote=='“'): quote='“'
        elif c=='”' and quote=='“': quote=''
        elif c=='"':
            if i==first and quote=='"': continue
            quote='' if quote=='"' else '"'
        elif c in '([': stack.append(c)
        elif c in ')]' and stack and stack[-1]=={')':'(',']':'['}[c]: stack.pop()
    return DelimiterState(quote,tuple(stack[-64:]))
