"""Conservative comma patterns. All offsets are original Python code points."""
import re
import unicodedata
from . import Finding, CheckConfig, Category, Correction, TextEdit
from .rules import Severity
from .catalog import COMMA_RULES, COMMA_METADATA
from .parser import SpacyParser
from .regions import attributed_question

SPEECH = r"(?:said|says?|asked|asks|whispered|whispers|replied|replies|shouted|shouts|murmured|murmurs)"
ITEMS = frozenset("batteries tools wires cables lamps bolts screws nails nuts washers keys maps books pens pencils knives ropes coins apples oranges pears bottles cups plates forks spoons blankets towels boxes bags".split())
PERSON = r"(?:he|she|they|it|I|we|[A-Z][a-z]+)"
MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
PARSED = {"appositive", "series", "predicate", "compound", "splice", "intro_clause", "intro_phrase", "serial", "supplement", "address", "subject", "verb_object", "preposition_object", "modifier"}
RULE_MAP = {r.identifier: r for r in COMMA_RULES}

def closing_aside(tail):
    """A short reporting clause may comment on the preceding proposition."""
    return re.match(r'\s*(?:I|you|he|she|they|we)\s+(?:think|believe|suppose|guess|hope|say|reckon|imagine|fear|suspect|thought|said|supposed|believed|hoped|guessed)s?\s*(?:[.!?]|$)', tail, re.I)

def quoted_ranges(text, continuation=False):
    """Conservative quote state; unmatched opening extends to paragraph end."""
    # Legacy callers pass a boolean. The editor supplies the actual delimiter.
    opener=continuation
    if opener is True:
        close=re.search('[”"]',text)
        opener='“' if close and close[0]=='”' else '"'
    ranges, start, curly = [], 0 if opener else None, opener=='“'
    first=len(text)-len(text.lstrip())
    for i, c in enumerate(text):
        if i==first and c==opener:continue
        if c == '“' and start is None:
            start, curly = i, True
        elif c == '”' and start is not None and curly:
            ranges.append((start, i+1)); start = None; curly=False
        elif c == '"' and not curly:
            if start is None: start = i
            else: ranges.append((start, i+1)); start = None
    if start is not None: ranges.append((start, len(text)))
    return ranges

class CommaAnalyzer:
    def __init__(self, parser=None):
        self.parser = parser if parser is not None else SpacyParser()

    def check(self, text, config=None, *, revision=0, cancelled=lambda: False, continuation=False):
        config = config or CheckConfig()
        enabled = {r.identifier.split(".")[1] for r in COMMA_RULES if config.is_enabled(r)}
        if not enabled or not text or cancelled(): return []
        result = []
        quotes = quoted_ranges(text,continuation)
        def emit(key, start, end, replacement, why, classification="probable", edits=None):
            if key not in enabled or cancelled(): return
            if key == "compound" and any(lo < start < hi and not text[lo+1:start].strip()
                                         for lo, hi in quotes):
                # A resumed quotation can begin with its own conjunction.
                return
            if key == "splice" and re.match(r'\s*(?:the\s+)?(?:\w+\s+){1,3}of\s+(?:which|whom)\b',text[end:],re.I):
                # A relative supplement cannot stand alone after a semicolon.
                return
            if start == end and replacement == ",":
                # A boundary semicolon can attach to either side of the opening.
                # Other rules (especially serial commas) may see valid semicolons.
                if key in ("intro_clause", "intro_phrase"):
                    if text.startswith(";", start):
                        end += 1
                    elif start and text[start-1] == ";":
                        start -= 1
                if (start and text[start-1] in ",;") or (end < len(text) and text[end] in ",;"):
                    return
            dialogue = any(a <= start < b for a,b in quotes) or key.startswith("tag_") and key != "tag_question"
            if dialogue and not config.check_dialogue or not dialogue and not config.check_narration: return
            if classification == "optional" and not config.show_optional: return
            if classification == "low" and config.suppress_low_confidence: return
            rid = "commas."+key
            if any(f.rule_id==rid and f.start==start for f in result): return
            rule, meta = RULE_MAP[rid], COMMA_METADATA[rid]
            label = ("add date commas" if edits and len(edits)>1 else
                     "replace semicolon with comma" if text[start:end]==";" and replacement=="," else
                     "insert question mark" if replacement=="?" and start==end else "insert comma" if start==end else "remove comma" if not replacement else
                     "replace punctuation with "+replacement)
            corrections = (Correction("Apply: "+label, tuple(edits) if edits else
                (TextEdit(start,end,text[start:end],replacement),)),)
            if key == "splice":
                corrections = (Correction("Replace with semicolon", (TextEdit(start,end,",",";"),)),)
            ds, de = (start,end) if start != end else (max(0,start-1), max(1,start))
            # Display the adjacent word as well as the punctuation. The actual
            # correction range remains the comma/insertion boundary.
            word_start = start
            while word_start > 0:
                char = text[word_start-1]
                if char.isalnum() or unicodedata.category(char).startswith("M") or char in "’'-":
                    word_start -= 1
                else:
                    break
            if word_start < start:
                ds = word_start
            result.append(Finding(rid,start,end,rule.description+" "+why,
                severity=Severity.SUGGESTION if classification=="optional" else Severity.WARNING,
                definite=classification=="definite", category=Category.COMMAS, rule_name=rule.name,
                original_text=text[start:end],
                source_reference=meta["source_title"]+" — "+meta["source_section"],
                revision=revision, classification=classification, corrections=corrections,
                display_start=ds,display_end=de))
        # Lexical rules do not need the parser.
        if "intro_clause" in enabled:
            for m in re.finditer(r'(?:^|[“"\n]|[.!?]\s+)If\s+(?:we|you|they|he|she|I|it)\s+(?:had|(?:would|could) (?:of|have))\s+\w+\s+(?:the|a|an|my|your|our)\s+(\w+)\s+(?:we|you|they|he|she|I|it)\s+(?:could|would|might)\b',text):
                at=m.end(1)
                emit("intro_clause",at,at,",",f"The condition beginning with If ends at “{m[1]}”. Separate it from the result.")
        if "address" in enabled:
            for m in re.finditer(r'(?:^|[.!?]\s+|[“"\n])([A-Z][a-z]{2,})\s+(?:come|go)\s+(?:look|see|help|get|find|check|take)\b',text):
                if m[1].lower() not in ('they','you','please','never','always','then','now','just','often','sometimes','people','men','women','children','boys','girls','dogs','cats','robots','everyone','all','both') and not m[1].endswith('s'):
                    emit("address",m.end(1),m.end(1),",",f"Separate “{m[1]}” from the command if this names the listener.")
        if "response" in enabled:
            for m in re.finditer(r'(?:^|[.!?]\s+|[“"])\s*(Yes|No|Oh|Hey|Well)\s+(?=(?:I|we|you|he|she|they|it)\b)',text,re.I):
                a,b=m.span(1)
                emit("response",b,b,",",f"‘{m[1]}’ opens a response before a pronoun-led statement.")
        if "transition" in enabled:
            for m in re.finditer(r'(?:^|[.!?]\s+|[“"])\s*(However|Nevertheless|Moreover|Meanwhile|For instance|On the other hand)\s+(?=(?:I|we|you|he|she|they|it|the|a)\b)',text,re.I):
                emit("transition",m.end(1),m.end(1),",",f"‘{m[1]}’ introduces the next statement.")
        if "tag_before" in enabled:
            for m in re.finditer(r'([“"])([^“”"\n]+)([”"])\s+('+PERSON+r'|the [a-z]+)\s+('+SPEECH+r')\b',text):
                if (m[1],m[3]) not in [('“','”'),('"','"')]: continue
                body=m[2]
                if re.match(r'\s+(?:a|an|the|for|nothing|everything|that)\b',text[m.end():],re.I): continue
                if any(c in body for c in '“”"') or body[-1:] in ",?!:;—–…": continue
                if body.endswith("..."): continue
                at=m.end(2)
                if m[4].startswith('the ') and (m[5] not in ('asked', 'asks') or not attributed_question(body, m[5])):
                    continue
                if attributed_question(body, m[5]):
                    emit("tag_before",at-1 if body.endswith(".") else at,at,"?",
                         f"The inverted question before ‘{m[4]} {m[5]}’ takes a question mark.")
                    continue
                if body.endswith(".") and m[4].lower() in ("it","he","she","they","we") and m[4][0].isupper():
                    continue
                emit("tag_before",at-1 if body.endswith(".") else at,at,",",
                     f"‘{m[4]} {m[5]}’ attributes the preceding quotation.", "definite")
        if "tag_after" in enabled:
            for m in re.finditer(r'\b('+PERSON+r')\s+('+SPEECH+r')\s+([“"])([^“”"\n]+)([”"])',text):
                if len(m[4].split())<2: continue
                emit("tag_after",m.end(2),m.end(2),",",f"‘{m[1]} {m[2]}’ introduces a direct quotation.","definite")
        if "date" in enabled:
            for m in re.finditer(r'\b'+MONTH+r'\s+\d{1,2}(,?)\s+(\d{4})(,?)(?=\s|[.!?;:]|$)', text):
                changes=[]
                if not m[1]: changes.append(TextEdit(m.start(1),m.end(1),"",","))
                tail=text[m.end():]
                if not m[3] and re.match(r'\s+[a-z]',tail):
                    changes.append(TextEdit(m.end(2),m.end(2),"",","))
                if changes:
                    emit("date",changes[0].start,changes[0].end,",","This is a month-day-year date.","definite",changes)
        if "suffix" in enabled:
            for m in re.finditer(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s+(?:Jr|Sr)\.(?!,)\s+(?=(?:is|was|has|had|will|arrived|entered|left)\b)',text):
                at=m.start()+len(m[0].rstrip())
                emit("suffix",at,at,",","An opening suffix comma is present and the sentence continues.","definite")
        if "tag_question" in enabled:
            for m in re.finditer(r'\s+((?:isn[’\x27]t|aren[’\x27]t|wasn[’\x27]t|don[’\x27]t|didn[’\x27]t|can[’\x27]t|won[’\x27]t)\s+(?:I|you|he|she|it|we|they))\?',text,re.I):
                at=m.start()
                if at and text[at-1] not in ',;:—?!':
                    emit("tag_question",at,at,",","A short confirmation question follows the statement.")
        needed = enabled & PARSED
        if config.serial_comma=="either":
            needed.discard("serial")
        if needed and not cancelled():
            parsed = self.parser.parse(text)
            ts = parsed.tokens
            children = {i:[] for i in range(len(ts))}
            for i,t in enumerate(ts):
                if i != t.head: children[t.head].append(i)
            def subject(i): return [j for j in children[i] if ts[j].dep in ("nsubj","nsubjpass")]
            def finite(i): return ts[i].tag in ("VBD","VBP","VBZ","MD") or any(ts[j].dep.startswith("aux") for j in children[i])
            def subtree(i):
                todo,seen=[i],set()
                while todo:
                    j=todo.pop()
                    if j in seen: continue
                    seen.add(j); todo.extend(children[j])
                return sorted(seen)
            for lo,hi in parsed.sentences:
                if cancelled(): break
                sent=ts[lo:hi]
                if any(t.text in ('—','…','...') for t in sent): continue
                if "intro_clause" in needed and hi-lo>=6 and not any(x.text in (",",";",":") for x in sent):
                    lead = tuple(x.text.lower() for x in sent[:3])
                    if lead in (("by","the","time"), ("as","soon","as")):
                        for j in range(lo+3, hi):
                            if ts[j].dep!="ROOT" or not finite(j) or len(subject(j))!=1:
                                continue
                            boundary=min(subtree(subject(j)[0]))
                            if boundary<j and any(ts[k].dep in ("relcl","advcl") and subject(k)
                                                  and finite(k) for k in range(lo+3,boundary)):
                                at=ts[boundary-1].end
                                emit("intro_clause",at,at,",",f"The time clause beginning “{' '.join(lead)}” ends after “{ts[boundary-1].text}”, before the subject of “{ts[j].text}”.")
                # Local clause evidence survives a bad attachment elsewhere in the paragraph.
                def explicit_subject(j):
                    subjects=subject(j)
                    if subjects:
                        return all(ts[k].tag not in ('WP','WDT','WP$', 'VB', 'VBD', 'VBZ', 'VBP') for k in subjects)
                    # Some name + verb pairs are attached as nominal compounds.
                    return (j>lo and ts[j].tag=='VBZ' and ts[j-1].tag=='NNP'
                            and ts[j-1].head==j and ts[j-1].dep=='compound')

                if "splice" in needed and not any(a<=ts[lo].start<b for a,b in quotes) and sum(t.text==',' for t in sent)==1 and not any(
                        t.pos=='SCONJ' or t.text in (';',':','“','”','"') or t.dep in ('relcl','mark') for t in sent):
                    comma=next(j for j in range(lo,hi) if ts[j].text==',')
                    def statement(start,stop):
                        return any((ts[j].dep in ('ROOT','ccomp','conj') or (ts[j].dep=='parataxis' and ts[j].tag in ('VBZ','VBP') and ts[j].text.lower() not in ('says','say','think','thinks','suppose','believe','know'))) and finite(j)
                                   and explicit_subject(j) and all(start<=k<j for k in subject(j))
                                   for j in range(start,stop))
                    inverted=(ts[lo].text.lower() in ("behind","beside","along","beneath","under","near","beyond","against")
                              and any(ts[j].text.lower() in ("stands","stand","lies","lie","sits","sit","hangs","hang")
                                      and ts[j+1].tag=="CD" for j in range(lo,comma-1))
                              and ts[comma-1].tag in ("NNS","NNPS"))
                    if (lo<comma<hi-1 and ts[comma+1].pos not in ('CCONJ','SPACE')
                            and not closing_aside(text[ts[comma].end:ts[hi-1].end])
                            and ts[comma+1].text.lower() not in ('and','or','nor','yet','but','so','for','had','were','should')
                            and ts[lo].tag not in ('VBG','VBN','WRB','WP')
                            and (inverted or statement(lo,comma)) and statement(comma+1,hi)):
                        emit("splice",ts[comma].start,ts[comma].end,";",
                             "Each side has its own subject and verb. Use a semicolon unless the rhythm is deliberate.")
                for i in range(lo,hi):
                    t=ts[i]
                    # Separate plural objects before a quantified list item. Require
                    # concrete inventory nouns to avoid guessing noun compounds.
                    if ("series" in needed and i>=lo+1 and i+3<hi and t.tag=="NNS"
                            and ts[i-1].text.lower() in ("find","finds","found","pack","packs","packed","carry","carries","carried","bring","brings","brought","contains","held")
                            and ts[i+1].tag=="NNS" and ts[i+2].tag=="CD"
                            and all(x.text.lower() in ITEMS for x in ts[i:i+2])
                            and any(ts[j].tag=="NNS" and ts[j+1].text.lower() in ("and","or")
                                    for j in range(i+3,min(i+6,hi-1)))):
                        for item in ts[i:i+2]:
                            emit("series",item.end,item.end,",",f"“{item.text}” appears to be a separate item before the numbered group. Separate items with commas.")
                    if ("predicate" in needed and i>=lo+3 and t.dep=="conj" and t.tag in ("VBZ","VBD","VBP")
                            and ts[i-1].text.lower()=="and" and ts[i-2].text=="," and not subject(i)
                            and subject(t.head) and ts[t.head].tag==t.tag and 1<i-t.head<=7
                            and hi-lo<=15 and ts[t.head].dep=="ROOT"
                            and any(ts[k].dep=="dobj" for k in children[t.head])
                            and any(ts[k].dep=="dobj" for k in children[i])
                            and not any(x.text in (",",";","“","”",'"') for x in ts[t.head:i-2]+ts[i+1:hi])):
                        emit("predicate",ts[i-2].start,ts[i-2].end,"",
                             f"“{ts[t.head].text}” and “{t.text}” share a subject. Omit the comma unless it marks a pause.")
                    if ("appositive" in needed and i==lo+2 and t.text=="," and ts[lo].tag in ("DT","PRP$")
                            and ts[i-1].tag=="NN" and i+4<hi and ts[i+1].text.lower() in ("a","an")
                            and ts[i+2].tag in ("JJ","VBN") and ts[i+3].tag=="NN"
                            and ts[i+4].tag in ("VBZ","VBD") and ts[i+4].dep=="ROOT"
                            and ts[i-1].head==i+4 and ts[i+3].head==i+4):
                        at=ts[i+3].end
                        emit("appositive",at,at,",",f"“{text[ts[i+1].start:at]}” renames “{ts[i-1].text}”. Close the aside before “{ts[i+4].text}”.")
                    if ("appositive" in needed and i==lo+2 and t.text=="," and ts[lo].tag=="DT"
                            and ts[i-1].tag=="NN" and i+5<hi and ts[i+1].tag=="NNP"
                            and ts[i+2].tag=="POS" and ts[i+3].text.lower() in ("only","sole","last","first")
                            and ts[i+4].tag=="NN" and ts[i+5].tag in ("VBZ","VBD")):
                        at=ts[i+4].end
                        emit("appositive",at,at,",",f"Close the description of “{ts[i-1].text}” before “{ts[i+5].text}”.")
                    if ("compound" in needed and t.dep=="conj" and finite(i) and explicit_subject(i)
                            and ts[t.head].dep=="dobj" and subject(ts[t.head].head)
                            and i-lo>=6 and ts[i-2].text.lower() in ("and","but")
                            and ts[i-1].tag=="NNP" and ts[i-3].text!=","
                            and ts[ts[t.head].head].dep=="ROOT" and ts[t.head].head<t.head<i-2):
                        # The parser sometimes attaches a name-led clause to the previous object.
                        at=ts[i-3].end
                        emit("compound",at,at,",",f"“{ts[i-1].text}” supplies a separate subject for “{t.text}”.")
                    if ("compound" in needed and t.dep in ("conj","ccomp") and t.pos in ("VERB","AUX")
                            and finite(i) and explicit_subject(i) and subject(t.head)):
                        # A transitive particle verb can acquire a spurious
                        # complement when the conjunction attaches to its object.
                        if t.dep=="ccomp" and not (ts[t.head].text.lower() in ("turn","turned","turns","switch","switched","switches")
                                and any(ts[k].dep=="prt" and ts[k].text.lower() in ("on","off") for k in children[t.head])):
                            continue
                        # A semicolon or a reporting verb can make the first
                        # finite predicate a complement of the sentence root.
                        if ts[t.head].dep!="ROOT" and not (
                                ts[t.head].dep=="ccomp" and finite(t.head)
                                and any(ts[k].tag=="PRP" for k in subject(i))):
                            continue
                        coords=[j for j in range(t.head+1,i) if ts[j].pos=="CCONJ" and ts[j].text.lower() in ("and","but","or","nor","yet","so")]
                        if coords and all(coords[-1]<k<i for k in subject(i)):
                            j=coords[-1]; at=ts[j].start
                            # The coordinator can be misattached to a direct object
                            # even when the two finite verbs are conjoined.
                            link=ts[j].head
                            if (link!=t.head or t.dep=="ccomp") and not (
                                    link==j-1 and ts[link].dep=='dobj' and ts[link].head==t.head
                                    and ts[t.head].dep=='ROOT' and ts[j+1].tag=='DT'
                                    and any(ts[k].tag in ('NN','NNS') and ts[j+1].head==k for k in subject(i))):
                                continue
                            # “And that …” can introduce a second subordinate
                            # complement. The pronoun alone cannot prove independence.
                            if ts[j+1].text.lower() in ('that','whether','if') and ts[j+1].tag!='DT':
                                continue
                            before=text[ts[lo].start:at].rstrip()
                            right=text[at:ts[hi-1].end]
                            if before and before[-1] not in ',;:—' and len(before.split())>=4 and len(right.split())>=4:
                                emit("compound",len(text[:at].rstrip()),len(text[:at].rstrip()),",",
                                    f"“{ts[t.head].text}” and “{t.text}” have separate subjects. Insert a comma before “{ts[j].text}”.")
                    if "intro_clause" in needed and t.dep=="advcl" and t.head>i and subject(i):
                        nodes=subtree(i)
                        first = lo+1 if ts[lo].text in ('“', '"') else lo
                        opener = ts[first].text.lower()
                        if (min(nodes) <= first and opener in ("as","when","while","if","although","though","because","unless","after","before","since","whenever","once")
                                and not (opener=="as" and ts[first+1].text.lower() in ("if","though"))):
                            end=max(nodes)
                            if ts[end].text==",": continue
                            main=subject(t.head)
                            # A following negative command can be misread as an
                            # indicative with the opener's object as subject.
                            if (t.head>=i+3 and ts[t.head].tag=='VB'
                                    and (not main or (main==[t.head-3] and ts[t.head-3].tag in ('NN','NNP')))
                                    and ts[t.head-2].text.lower()=='do'
                                    and ts[t.head-1].text.lower() in ("n't","n’t","not")
                                    and not any(x.text==',' for x in ts[i:t.head])):
                                obj=t.head-3
                                if (opener in ('when','if','whenever')
                                        and ts[first+1].text.lower()=='you'
                                        and t.text.lower() in ('see','find','meet','visit','hear','spot','catch')
                                        and obj>i and ts[obj].tag in ('NN','NNP')
                                        and (not main or main==[obj])):
                                    at=ts[obj].end
                                    emit('intro_clause',at,at,',',f'The condition ends after “{ts[obj].text}”. Separate it from the following command.')
                                continue
                            # A following contracted relative can still belong to
                            # the opener (“if it’s work you’re looking for”).
                            if (not main and end+1==t.head and ts[t.head].tag=="VB" and ts[t.head].dep=="ROOT"
                                    and opener in ("if","when","unless") and ts[end].tag=="VBG"):
                                emit("intro_clause",ts[end].end,ts[end].end,",",f"The condition ending in “{ts[end].text}” precedes the command “{ts[t.head].text}”.")
                            if (main and end < min(main) and finite(t.head)
                                    and ts[t.head].text.lower() not in ("'re","’re","'m","’m")
                                    and ts[end+1].text.lower() not in ("again","too","either")
                                    and ts[end].text != "--"
                                    and not any(x.text in ("--",";") for x in ts[i:end])):
                                at=ts[end].end
                                emit("intro_clause",at,at,",",f"The opening clause beginning with ‘{ts[first].text}’ cannot stand alone. Use a comma before the main clause.")
                    if "intro_phrase" in needed and t.tag in ("VBG","VBN") and t.dep in ("advcl","csubj") and (i==lo or i==lo+1 and ts[lo].pos=="ADV") and min(subtree(i))==lo and t.head>i and finite(t.head):
                        nodes=subtree(i); end=max(nodes)
                        if end-lo>=4 and ts[end].text!="," and subject(t.head) and end+1==min(subject(t.head)) and ts[end+1].tag in ("NNP","PRP"):
                            emit("intro_phrase",ts[end].end,ts[end].end,",","A substantial participial opening precedes the main subject.")
                    if t.text == "," and lo < i < hi-1:
                        left, right = ts[i-1], ts[i+1]
                        if "subject" in needed and left.dep in ("nsubj", "nsubjpass"):
                            predicate = left.head
                            connected = (predicate == i+1 or
                                right.head == predicate and right.dep.startswith("aux"))
                            modifiers = [j for j in subtree(i-1) if ts[j].pos != "PUNCT"]
                            simple = all(j < i and ts[j].dep in (
                                "nsubj", "nsubjpass", "det", "amod", "compound",
                                "poss", "case", "nummod", "quantmod") for j in modifiers)
                            if connected and finite(predicate) and simple and ts[lo].tag!="UH" and not (
                                    right.tag in ('VBN','VBG') and any(x.text==',' for x in ts[i+1:predicate])):
                                emit("subject", t.start, t.end, "",
                                     f"‘{left.text}’ is the parsed subject of ‘{ts[predicate].text}’; no intervening supplement explains this comma.")
                        if "verb_object" in needed and left.pos in ("VERB", "AUX"):
                            speech = {"said","says","asked","asks","whispered","whispers",
                                      "replied","replies","shouted","shouts","murmured","murmurs",
                                      "wrote","writes","answered","answers","reported","reports"}
                            objects = [j for j in children[i-1] if j > i and
                                       ts[j].dep in ("dobj","attr") and ts[j].pos in ("NOUN","PROPN","PRON")]
                            aside = i >= lo+3 and ts[i-3].text == "," and ts[i-2].tag == "PRP" and left.text.lower() in ("remember","think","believe","suppose")
                            if not aside and left.text.lower() not in speech and any(min(k for k in subtree(j) if ts[k].pos != "PUNCT") == i+1 for j in objects):
                                emit("verb_object", t.start, t.end, "",
                                     f"The noun phrase after this comma is the parsed object or complement of ‘{left.text}’.")
                        if "preposition_object" in needed and left.pos == "ADP" and left.dep in ("prep","agent"):
                            objects = [j for j in children[i-1] if j > i and ts[j].dep == "pobj"]
                            attached = any(min(k for k in subtree(j) if ts[k].pos != "PUNCT") == i+1 for j in objects)
                            # A comma often detaches the object in the faulty parse.
                            # Verify the punctuation-only repair for clear noun-phrase openings.
                            next_comma = next((j for j in range(i+1,hi) if ts[j].text==","),hi)
                            parenthetical_subject = any(ts[j].dep in ("nsubj","nsubjpass")
                                for j in range(i+1,next_comma))
                            if (not attached and not parenthetical_subject
                                    and right.dep in ("det","poss","amod") and not cancelled()):
                                base = ts[lo].start
                                proposal = text[base:t.start] + text[t.end:ts[hi-1].end]
                                repaired = self.parser.parse(proposal).tokens
                                prep = next((j for j,x in enumerate(repaired)
                                    if x.start == left.start-base and x.pos == "ADP"), None)
                                if prep is not None:
                                    for j,x in enumerate(repaired):
                                        if x.head != prep or x.dep != "pobj":
                                            continue
                                        nodes, todo = set(), [j]
                                        while todo:
                                            k = todo.pop()
                                            if k in nodes:
                                                continue
                                            nodes.add(k)
                                            todo.extend(v for v,y in enumerate(repaired) if y.head==k and v!=k)
                                        beginning = min(repaired[k].start for k in nodes if repaired[k].pos!="PUNCT")
                                        if beginning == right.start-base-1:
                                            attached = True
                            if attached:
                                emit("preposition_object", t.start, t.end, "",
                                     f"‘{left.text}’ is directly followed by its parsed object phrase.")
                        if ("modifier" in needed and left.pos == "ADJ" and left.dep == "amod"
                                and left.head == i+1 and right.pos in ("NOUN","PROPN")):
                            paired_modifier = any(ts[j].text=="," and j>lo
                                and ts[j-1].pos=="ADJ" and ts[j-1].head==i+1
                                and all(ts[k].pos in ("ADJ","ADV","CCONJ") for k in range(j+1,i))
                                for j in range(lo,i))
                            address = (right.pos=="PROPN" and i+2<hi and ts[i+2].text in (",","!","?",".")
                                       and any(a<=t.start<b for a,b in quotes))
                            if not paired_modifier and not address:
                                emit("modifier", t.start, t.end, "",
                                     f"‘{left.text}’ directly modifies ‘{right.text}’; this comma splits the modifier from its noun.")
                    if "address" in needed and t.pos=="PROPN" and t.dep=="npadvmod" and i==hi-2 and ts[lo].tag=="VB" and ts[lo].dep=="ROOT" and not subject(lo):
                        if i>lo and ts[i-1].text!=",":
                            emit("address",ts[i-1].end,ts[i-1].end,",","A terminal name follows a parsed imperative; it may be direct address.","optional")
                    if "address" in needed and t.dep=="vocative":
                        at=t.start
                        if i==lo and i+1<hi and ts[i+1].text!=",":
                            emit("address",t.end,t.end,",","The parser identifies an opening vocative.","optional")
                        elif i>lo and ts[i-1].text!=",":
                            emit("address",at-1,at-1,",","The parser identifies a direct-address expression.","optional")
                    if "supplement" in needed and t.dep=="relcl":
                        nodes=subtree(i); a,b=min(nodes),max(nodes)
                        if a>lo and ts[a-1].text=="," and ts[a].text.lower() in ("which","who") and ts[b].text!="," and b+1<hi and ts[b+1].pos in ("VERB","AUX"):
                            emit("supplement",ts[b].end,ts[b].end,",","An existing opening comma marks this relative clause as supplementary.")
                # Recover a missing boundary only for intransitive event predicates.
                # A punctuation-only counterfactual must confirm the two clauses.
                if ("intro_clause" in needed
                        and ts[lo].text.lower() in ("when", "while", "if", "unless", "after", "before", "once", "whenever")
                        and not any(t.text in (",", ";", ":", "—") for t in sent)
                        and not any(f.rule_id == "commas.intro_clause" and ts[lo].start <= f.start < ts[hi-1].end for f in result)):
                    events = {"sounds", "sounded", "rings", "rang", "fails", "failed",
                              "arrives", "arrived", "returns", "returned", "ends", "ended", "stops", "stopped"}
                    roots = [i for i in range(lo, hi) if ts[i].dep == "ROOT"
                             and ts[i].text.lower() in events]
                    for root in roots:
                        for main in children[root]:
                            if ts[main].dep not in ("ccomp","relcl") or not subject(main) or not finite(main) or main <= root:
                                continue
                            boundary = min(subtree(subject(main)[0]))
                            if boundary <= root:
                                continue
                            at = ts[boundary-1].end
                            if cancelled():
                                break
                            prefix = self.parser.parse(text[ts[lo].start:at]).tokens
                            opening_offset = ts[root].start - ts[lo].start
                            prefix_root = next((j for j,t in enumerate(prefix)
                                if t.start == opening_offset and t.dep == "ROOT"
                                and t.tag in ("VBZ","VBD","VBP")), None)
                            if prefix_root is None or not any(t.head == prefix_root and
                                    t.dep in ("nsubj","nsubjpass") for t in prefix):
                                continue
                            proposal = text[ts[lo].start:at] + "," + text[at:ts[hi-1].end]
                            verified = self.parser.parse(proposal).tokens
                            opening_offset = ts[root].start - ts[lo].start
                            main_offset = ts[main].start - ts[lo].start + 1
                            opening = next((t for t in verified if t.start == opening_offset), None)
                            closing = next((t for t in verified if t.start == main_offset), None)
                            if (opening and closing and opening.dep == "advcl" and closing.dep == "ROOT"
                                    and verified[opening.head].start == main_offset):
                                emit("intro_clause", at, at, ",",
                                     f"The opening ‘{ts[lo].text}’ event clause precedes a separate subject and predicate; adding a comma confirms that parse.")
                if "serial" in needed and config.serial_comma!="either":
                    for i in range(lo+2,hi-1):
                        if ts[i].text.lower() not in ("and","or") or ts[i].pos!="CCONJ": continue
                        # Require a comma-separated noun coordination, never verbs.
                        nouns=[t for t in ts[lo:i] if t.dep=="conj" and t.pos in ("NOUN","PROPN")]
                        if not nouns or ts[i+1].pos not in ("NOUN","PROPN") or not any(t.text=="," for t in ts[lo:i-1]): continue
                        prev=ts[i-1]
                        if config.serial_comma=="require" and prev.text!=",":
                            emit("serial",prev.end,prev.end,",","The configured convention requests a serial comma.","optional")
                        elif config.serial_comma=="omit" and prev.text==",":
                            emit("serial",prev.start,prev.end,"","Omission is an optional convention; retain this comma if grouping needs it.","optional")
            if "splice" in needed and config.show_optional:
                for m in re.finditer(",",text):
                    if any(f.rule_id=="commas.splice" and f.start==m.start() for f in result): continue
                    a=text[:m.start()].strip(); b=text[m.end():].strip()
                    if any(c in a+b for c in ',;:“”"') or not a or not b: continue
                    if closing_aside(b) or re.match(r'(?:had|were|should|so|and|but|or|yet|for|nor)\b',b,re.I): continue
                    parts=[self.parser.parse(x) for x in (a,b)]
                    def independent(p):
                        roots=[i for i,t in enumerate(p.tokens) if t.dep=="ROOT" and t.pos in ("VERB","AUX")]
                        return any(any(t.head==i and t.dep in ("nsubj","nsubjpass") for t in p.tokens) and
                            not any(t.pos in ("SCONJ","CCONJ") for t in p.tokens) for i in roots)
                    if all(independent(p) for p in parts):
                        emit("splice",m.start(),m.end(),";","Both sides parse as independent statements; a deliberate rhythmic splice may be intentional.","optional")
        return result
