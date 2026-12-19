"""Shared conservative morphology and dependency views, independent of Qt/spaCy."""
# Explicit vocabulary is evidence, never a claim about unfamiliar fictional words.
NOUNS = dict(pair.split(':') for pair in 'machine:machines robot:robots container:containers battery:batteries door:doors window:windows engine:engines lantern:lanterns key:keys guard:guards sailor:sailors book:books signal:signals lamp:lamps child:children person:people box:boxes light:lights finger:fingers printer:printers mechanic:mechanics courier:couriers connection:connections collection:collections'.split())
NUMBER = {**{s:1 for s in NOUNS}, **{p:2 for p in NOUNS.values()},
          'i':1,'he':1,'she':1,'it':1,'we':2,'they':2,'you':2,
          **{x:1 for x in ('everyone','everybody','someone','somebody','anyone','anybody','nobody','each','either','neither')}}
# base, present third person, past, perfect participle, progressive
FORMS = [x.split('/') for x in ('flicker/flickers/flickered/flickered/flickering stand/stands/stood/stood/standing close/closes/closed/closed/closing appear/appears/appeared/appeared/appearing know/knows/knew/known/knowing go/goes/went/gone/going see/sees/saw/seen/seeing run/runs/ran/run/running swim/swims/swam/swum/swimming write/writes/wrote/written/writing take/takes/took/taken/taking eat/eats/ate/eaten/eating speak/speaks/spoke/spoken/speaking break/breaks/broke/broken/breaking walk/walks/walked/walked/walking move/moves/moved/moved/moving open/opens/opened/opened/opening repair/repairs/repaired/repaired/repairing enter/enters/entered/entered/entering wait/waits/waited/waited/waiting work/works/worked/worked/working have/has/had/had/having do/does/did/done/doing be/is/was/been/being').split()]
MORPH = {form:row for row in FORMS for form in row}

class GrammarView:
    def __init__(self, parsed):
        self.tokens = parsed.tokens
        self.sentences = parsed.sentences
        self.children = [[] for _ in self.tokens]
        for i,t in enumerate(self.tokens):
            if 0 <= t.head < len(self.tokens) and i != t.head:
                self.children[t.head].append(i)

    def subject(self, index):
        return [i for i in self.children[index] if self.tokens[i].dep in ('nsubj','nsubjpass')]

    def case_role(self, index):
        seen=set()
        while index not in seen:
            seen.add(index);t=self.tokens[index]
            if t.dep != 'conj': return t.dep
            index=t.head
        return ''

    def number(self, index):
        t=self.tokens[index];word=t.text.lower()
        # Coordination requires corroborated members; do not infer name number.
        coords=[i for i in self.children[index] if self.tokens[i].dep=='conj']
        if coords:
            links=[self.tokens[i].text.lower() for i in self.children[index] if self.tokens[i].dep=='cc']
            members=[index,*coords]
            if any(NUMBER.get(self.tokens[i].text.lower()) is None and self.tokens[i].pos!='PROPN' for i in members): return None
            if 'and' in links: return 2
            if any(x in links for x in ('or','nor')):
                last=max(members)
                return NUMBER.get(self.tokens[last].text.lower())
            return None
        return NUMBER.get(word)
