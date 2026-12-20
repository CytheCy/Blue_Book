"""Join registered definitions, executable test vectors, reviewed paths and evaluation evidence."""
from pathlib import Path
from collections import Counter
import json
import re
from blue_book_engine import RULES
from blue_book_engine.catalog import METADATA
from test_stage8a import examples

root=Path(__file__).parent
def read(file):
    return json.loads((root/file).read_text())

notes={
'punctuation.direct_question':'Question word plus auxiliary and a period inside the same quotation. A declarative heading can share this form.',
'spelling.dictionary':'Hunspell en_US with personal entries and supported compound parts. Named entities, historical spellings and British variants dominate unmatched alerts. The spacing candidate for alot is ranked first.',
'commas.compound':'Distinct subjects and finite heads, including guarded attachments to objects. Nested clauses and auxiliaries still confuse the parser.',
'commas.address':'Opening name before a paired motion command, or optional vocative evidence. Plural names and non-name salutations can be missed.',
'commas.intro_clause':'Dependency subtree, event predicate fallback and selected modal conditions or negative commands. Intervening modifiers can obscure the boundary.',
'commas.splice':'One local comma with two subjects and finite heads, or a counted inversion. Short closing speech and thought asides have a lexical guard. Optional independent parse fallback.',
'commas.supplement':'Explicitly opened relative only. Bare which does not establish nonrestrictiveness.',
'commas.serial':'Convention requires explicit selection and optional visibility. Complex final list members are easily missed.',
'commas.predicate':'Short transitive pairs, matching finite tags and shared subject. Intentional emphatic pauses may trigger.',
'commas.tag_before':'Declarative attribution, wh-question or inverted question plus asks. Interruption, ellipsis and independent follow-up statements can require judgment.',
'grammar.agreement':'Known number and finite morphology, auxiliary versus infinitive checks, explicit one of, direct relative subject, proximity coordination and plural positional inversion. Collective, conditional, compound and unknown readings can remain uncertain.',
'grammar.subject_case':'Excludes nonfinite subject-like objects of causative and perception verbs. Embedded finite misparses remain possible.',
'grammar.object_case':'Excludes comparison objects after than/as. Coordinated ellipsis remains uncertain.',
'grammar.fused':'Pronoun-led complements after a short intransitive list. Excludes event dependencies such as when. Noun-led boundary recovery remains open.',
'grammar.your':'Also opening Your going to + selected infinitives. A gerund subject must be distinguished from progressive speech.',
'grammar.then_than':'Bounded comparative and noun or possessive target. Temporal then without a target remains acceptable.',
'grammar.to_too':'Includes two in the excess adjective plus infinitive frame. Quantities and direction remain unaltered.',
'grammar.their':'Progressive destination frame including quotation openings. Gerund subjects remain valid.',
'punctuation.its_contraction':'Also opening state with covered or progressive plus determiner. Follow-on finite verbs may block detection.',
'punctuation.its_possessive':'Known body parts, folding verbs, spatial prepositions or corroborating plural predicates. Unknown possessions are missed.',
'punctuation.ellipsis_count':'Two, five or more or four before a question mark. Four elsewhere can include a sentence period.',
'punctuation.spacing':'Internal double spaces between letters. Post-punctuation spacing is optional. Tabs and table-like prose are excluded from the word check.',
}
fiction={
'tag_punctuation':'Period plus explicit speaker and speech verb. Preserve question force for supported direct questions and repair pronoun case in the same command. Embedded and elliptical questions need review.',
'tag_capitalization':'Capitalized pronoun after question, exclamation or comma and speech verb. Names retain capitals.',
'beat_punctuation':'Comma before recognized physical action. Convert to a sentence boundary and capitalize the pronoun.',
'beat_capitalization':'Lowercase pronoun before independent physical action after terminal punctuation.',
'opening':'Lowercase opening after attribution and comma. Suppress potential interruptions even with a misplaced period.',
'resumption':'Limited capitalized pronouns following a comma-delimited attribution. Names and I excluded.',
'tags_after':'Known speech verb following a closed quote. Conventional usage may be intentional.',
'tags_before':'Explicit speaker and speech verb before a comma and quotation.',
'tags_interrupt':'Following tag plus comma and reopened quotation. Speaker continuity is inferred.',
'repeated_tags':'Three or more apparent attributions in a paragraph. Ambiguous verbs can overcount.',
'beats_before':'Following speech attribution. No missing action is inferred.',
'speakers':'Two or more distinct capitalized tag subjects unless recognized pronouns. Aliases and attribution ambiguity remain.',
'filter':'Configured perception or cognition verb plus complement or participial object in context mode. Literal perception may be essential.',
'weasel':'Configured hedge phrase, excluding configured exceptions. Uncertainty can be meaningful.',
'filler':'Configured phrase and contextual intensity subset, or strict matching. Temporal just is guarded.',
'passive':'Passive auxiliary and participle. Selected states and supposed to are suppressed. State versus action remains ambiguous.',
'speech_adverb':'Parsed adverb attached to a speech verb. Lexical ambiguity remains.',
'action_adverb':'Parsed adverb attached to a non-speech verb. Includes locative and temporal adverbs.',
'ly_adverb':'Adverb tag plus ly ending. Other adverbs are outside this pattern.',
'stacked_adverbs':'Adjacent parsed adverbs. Fixed phrases may also match.',
'intensifier':'Small lexical degree list. Context can justify the degree.',
'redundant_adverb':'Selected fixed verb-adverb pairs. Inflected variants can escape.',
'redundancy':'Configured repeated meanings, including small little. Emphasis may be intentional.',
'duplicate':'Adjacent equal tokens except had and that. Repeated qualifiers and negatives can be review-only.',
'repetition':'Single word, frequency and distance thresholds. Excludes short, ignored or protected terms.',
'phrase_repetition':'Three-token groups or configured expressions in the document window. Single-paragraph provider uses local counts.',
'openings':'Two-token sentence starts clustered over configured windows. Deliberate parallelism is valid.',
'weak':'Selected onset, ability and attempt phrases. Removing modality can change events.',
'length':'Completed sentence exceeding word, clause or dependency-depth limits. Parsing errors can distort counts.',
'fragment':'Completed narration with preposition or short adjective-noun shape and no finite main clause. Excludes detected imperatives and some possible noun or verb ambiguities.',
'contractions':'Explicit mapping before a following word. Emphasis and stranded forms require judgment.',
'avoid_contractions':'Inverse contraction mapping. Ambiguous abbreviations and dialect need review.',
'tense':'Coordinated finite verbs with different tenses under an explicit target. Earlier-event markers suppress some candidates.',
'emotion':'Third-person pronoun plus selected linking verb and emotion adjective. No action is fabricated.',
'cliche':'Fixed familiar expressions. Original or literal readings can be valid.',
'wordiness':'Fixed indirect expressions. Some carry intentional emphasis.',
'exclamations':'Runs of at least two exclamation marks. Repetition may be expressive.'}
for k in ('could','would','should'):
    notes['grammar.'+k+'_have']='Modal of followed by known participle, including bounded irregular and regular additions. Unknown participles and protected dialogue can be missed.'
new=set('commas.series commas.predicate commas.appositive punctuation.hyphen_compound grammar.were grammar.affect grammar.lose grammar.whose grammar.supposed grammar.passed'.split())
changed=(set(notes)-new-{'commas.serial','commas.supplement'})|set('commas.intro_phrase dialogue.tag_punctuation dialogue.tag_capitalization dialogue.beat_punctuation dialogue.beat_capitalization dialogue.opening punctuation.direct_question style.redundancy style.duplicate style.passive style.fragment'.split())
evidence={}
for filename in ('comma-evaluation-v1-latest','grammar-evaluation-v1','punctuation-evaluation-v1','fiction-evaluation-v1'):
    data=read('frozen/records/'+filename+'.json')
    for group in ([data] if 'by_rule' in data else data.values()):
        for k,v in group['by_rule'].items():
            if sum(v.get(a,0) for a in ('tp','fp','fn')):evidence[k]=v
cases=examples()
controls=read('controls.json')
replays=[read(file)['after'] for file in ('accuracy.json','reserve-scores.json','final-scores.json','independent-scores.json')]
all_scores=[replay['Strict Copy Editing']['scores'] for replay in replays]
seen={profile:sum((Counter(run[profile]['raw_alerts']) for run in replays),Counter()) for profile in replays[0]}
def prose(s):
    return re.sub(r'; (.)',lambda m:'. '+m[1].upper(),s).replace('Accepted example: ', 'An accepted form is ')

assert set(cases)=={r.identifier for r in RULES}
totals=Counter(r.category.value for r in RULES)
print(totals,len(new),len(changed))
unmeasured=[]
with (root/'rules.md').open('w') as out:
    def line(s):print(s.rstrip(),file=out)
    line('# Executable rule audit\n')
    line(f'{len(cases)} built-ins passed positive execution and switch probes. {len(new)} newly executable IDs include two formerly deferred entries. {len(changed)} existing IDs changed by direct detection, correction or control work. Shared morphology can also affect other paths.\n')
    line('Each entry ran through [test_every_switch](../tests/test_stage8a.py) and the [paired negative probes](controls.json). The legacy fiction suite shared one generic negative across many rules, so controls.py adds contrasting examples. Passing one pair is limited evidence of semantic precision. The three repetition rules also run through FictionDocument. Source sections are catalog labels. Original editorial conventions have no attributed book rule.\n')
    line('Scores are TP / FP / FN for the legacy category evaluator and for the four Stage 8A sets in Strict, respectively. A dash indicates no scored events. Tests and development triggers do not count as evaluation positives. Preference observations without independent labels are unscored. See accuracy.json, reserve-scores.json, final-scores.json and independent-scores.json for other profiles, misses and review candidates.\n')
    for cat,total in totals.items():
        line(f'## {cat.title()} ({total})\n')
        module='fiction' if cat in ('style','dialogue') else cat
        for r in RULES:
            if r.category!=cat:continue
            rid=r.identifier
            m=METADATA.get(rid,{})
            file='repetition' if rid in ('style.repetition','style.openings','style.phrase_repetition') else module
            tag='new' if rid in new else 'refined' if rid in changed else 'existing'
            line(f'### {rid} · {r.name}\n')
            line(f'{tag}, default {"on" if r.enabled else "off"}. [{file}.py](../blue_book_engine/{file}.py) · [tests](../tests/test_{module}.py) · '+(f'[{m["source_section"]}]({r.reference})' if r.reference else 'dictionary or editorial convention')+'\n')
            description=notes.get(rid,fiction.get(rid.split('.')[1],' '.join(r.conditions)))
            exceptions=' '.join(r.exceptions).replace('Intentional voice, quoted language, ambiguous parser output and unknown fictional vocabulary are suppressed.', 'Spoken grammar follows the dialogue policy. Dialect and uncertain parses still need review.')
            line(prose(description+' '+exceptions)+'\n')
            scores=[evidence.get(rid,{})]+[s.get(rid,{}) for s in all_scores]
            if not any(s.get('tp') for s in scores):unmeasured.append(rid)
            def show(s):
                values=[s.get(k,0) for k in ('tp','fp','fn')]
                return '/'.join(map(str,values)) if any(values) else '—'
            line('Trigger `'+cases[rid]+'` · Negative `'+controls[rid]['negative']+'` · '+' · '.join(map(show,scores))+'\n')
    line('## Execution frequency across 2,020 passages')
    line('Raw replay alerts count every provider finding before duplicate coordination and objective scoring. Profiles differ in applicability gates and enabled defaults. Rare here means one to three alerts across the three profile runs combined. Repetition uses a separate document window and does not see adjacent test records. A zero can mean sparse coverage, a closed gate or limited detection.\n')
    line('|Rule|General|Strict|Custom|Observation|')
    line('|---|---:|---:|---:|---|')
    for r in RULES:
        values=[counts[r.identifier] for counts in seen.values()]
        label='none' if not sum(values) else 'rare' if sum(values)<=3 else ''
        line('|'+r.identifier+'|'+'|'.join(map(str,values))+'|'+label+'|')
    line('## No measured TP in these columns\n')
    line(', '.join(unmeasured))
    line('\n## Deferred metadata without switches\n')
    for k,m in METADATA.items():
        if m.get('implementation_status')=='deferred':line('- '+k+' · '+m['name'])
