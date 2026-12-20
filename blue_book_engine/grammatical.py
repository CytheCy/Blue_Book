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

    def nominal_number(self, index):
        """Trust common-noun tags only with local evidence and a clear head."""
        t = self.tokens[index]
        word = t.text.casefold()
        known = self.number(index)
        # Explicit "both" distinguishes two people from a single coordinated unit.
        predicate = self.tokens[t.head]
        if (predicate.text.lower() in ('was', 'is', 'has') and
                any(self.tokens[j].text.lower() == 'both' for j in self.children[t.head]) and
                any(self.tokens[j].text.lower() == 'and' for j in self.children[index]) and
                any(self.tokens[j].dep == 'conj' for j in self.children[index])):
            return 2
        if known or any(self.tokens[j].dep == 'conj' for j in self.children[index]):
            return known
        modifiers = [self.tokens[j] for j in self.children[index]]
        determiners = {x.text.lower() for x in modifiers if x.dep in ('det', 'poss', 'nummod')}
        if word == 'one' and (determiners or self.of_object(index) is not None):
            return 1
        if word == 'some':
            obj = self.of_object(index)
            if obj is not None and self.tokens[obj].tag == 'NNS':
                return 2
        if word == 'number' and self.of_object(index) is not None:
            return 2 if 'a' in determiners else 1 if 'the' in determiners else None
        if word in VARIABLE_NUMBER or t.pos != 'NOUN' or t.text[:1].isupper():
            return None
        if not determiners and word not in ('mice', 'men', 'women', 'teeth', 'feet'):
            return None
        if t.tag == 'NNS' and (word in COUNT_PLURALS or any(x.dep == 'nummod' for x in modifiers)):
            return 2
        if t.tag == 'NN' and not word.endswith('s'):
            return 1
        return None

    def of_object(self, index):
        for j in self.children[index]:
            if self.tokens[j].text.lower() == 'of':
                return next((k for k in self.children[j] if self.tokens[k].dep == 'pobj'), None)
        return None

    def finite_verb(self, index):
        """Return the tense carrier, excluding modals and infinitive frames."""
        auxiliaries = [self.tokens[j] for j in self.children[index]
                       if self.tokens[j].dep in ('aux', 'auxpass')]
        if any(t.tag in ('MD', 'TO') for t in auxiliaries):
            return None
        if auxiliaries:
            if any(t.tag in ('VBP','VBZ') and t.text.lower() not in
                   ("'ve","’ve","'s","’s","'m","’m","'re","’re","is","am","are","have","has","do","does")
                   for t in auxiliaries):
                return None
            return next((t for t in auxiliaries if t.tag in ('VBD', 'VBZ', 'VBP')), None)
        return self.tokens[index]


COUNT_PLURALS = frozenset("""mice men women teeth boots shoes trees branches apples pears
oranges eggs yolks birds cats dogs bells jars umbrellas citizens keepers houses cars tables chairs
ships stars planets moons lamps flowers papers letters soldiers officers watches motors
processors scanners cables towers buildings children workers passengers pilots""".split())

# Collective agreement, units read as totals, and plural-looking singulars.
VARIABLE_NUMBER = frozenset("""family crew public government police company team army
committee board staff council crowd group band couple majority minority rest lot
series species fish sheep deer means jury audience class faculty community party
population press military administration management union data media headquarters
dollars pounds euros cents hours minutes seconds days weeks months years miles
kilometers feet inches percent half dozen hundred thousand million""".split())

# Present-tense pairs only. Do not use them to infer irregular past forms.
PRESENT = {f: row[:2] for f, row in MORPH.items()}
for pair in """carry/carries process/processes require/requires give/gives play/plays
ring/rings pay/pays hang/hangs raise/raises look/looks lie/lies need/needs
fall/falls keep/keeps make/makes live/lives hold/holds remain/remains
turn/turns wear/wears fit/fits want/wants come/comes sit/sits""".split():
    forms = pair.split('/')
    PRESENT.update(dict.fromkeys(forms, forms))
