"""Original development examples. Holdout data is not imported here."""
import pytest
from dataclasses import replace
from blue_book_engine import CheckConfig, Category, Correction, TextEdit
from blue_book_engine.catalog import COMMA_RULES, COMMA_METADATA
from blue_book_engine.commas import CommaAnalyzer
from blue_book_engine.parser import SpacyParser, ParserUnavailable

CASES = [
("compound","The sentinel opens the heavy gate and the children run into the courtyard.",
 "The sentinel opens the heavy gate and walks into the courtyard."),
("splice","The guard was tired, he was hungry.","The guard was tired, but he kept walking."),
("intro_clause","When the lights fail we light candles.","We light candles when the lights fail."),
("intro_phrase","Smiling at the nervous children he opened the gate.","Smiling at the nervous children, he opened the gate."),
("serial","She gathers copper, silver and gold.","She gathers copper, silver, and gold."),
("supplement","The machine, which was damaged stopped.","The machine that was damaged stopped."),
("address","Listen carefully Mara.","Mara listens carefully."),
("response","Yes I can hear you.","No lantern survived."),
("transition","However the guard was awake.","However hard she tried, it stayed shut."),
("tag_before","“I found the key” she said.","“I found the key.” She smiled."),
("tag_after",'She said “We can leave now.”','She said that “we can leave now.”'),
("subject","The robot, stops beside the hatch.","The robot, which was broken, stopped."),
("date","On March 12 2140 the ship vanished.","In March 2140 the ship vanished."),
("suffix","Dorian Vale, Jr. arrived.","Dorian Vale Jr. arrived."),
("tag_question","He is ready isn’t he?","He is ready, isn’t he?"),
]
@pytest.fixture(scope="module")
def analyzer(): return CommaAnalyzer()

def config(key):
    return CheckConfig(frozenset({Category.COMMAS}), {r.identifier: r.identifier=="commas."+key for r in COMMA_RULES},
        show_optional=True,serial_comma="require")

@pytest.mark.parametrize("key,bad,good",CASES)
def test_rule_positive_negative_correction_source(analyzer,key,bad,good):
    c=config(key)
    fs=analyzer.check(bad,c,revision=7)
    assert fs, (key,bad)
    f=fs[0]
    assert f.revision==7 and f.source_reference and f.classification in ("definite","probable","optional")
    corrected=f.corrections[0].apply(bad)
    assert corrected != bad
    assert not analyzer.check(corrected,c), (key,corrected)
    assert not analyzer.check(good,c), (key,good)
    meta=COMMA_METADATA[f.rule_id]
    assert meta["source_verified"]=="2026-12-06"
    assert meta["source_url"].startswith("https://")
    assert meta["source_section"]

@pytest.mark.parametrize("key,bad,good",CASES)
def test_rule_unicode_dialogue_and_settings(analyzer,key,bad,good):
    c=config(key)
    # Astral and curly punctuation around a separate sentence preserve offsets.
    text="😀 The zyralon slept. "+bad
    for f in analyzer.check(text,c):
        assert text[f.start:f.end]==f.original_text
        assert f.corrections[0].apply(text)!=text
    assert not analyzer.check(bad,replace(c,enabled_categories=frozenset()))
    assert not analyzer.check(bad,replace(c,rule_overrides={"commas."+key:False}))
    assert not analyzer.check('“'+bad+'”',replace(c,check_dialogue=False))
    assert not analyzer.check(good,c)

@pytest.mark.parametrize("text",["I wait and she waits.","Cold dark iron.","Three small glass vessels.",
    "The pilot Mara waits.","The vessel which returned was damaged.","Well made tools last.",
    "Oh-so-clever machines.","“No.”","“Will you come?” she asked.",'He said "Run."',
    "The blue lamp. A knock. Silence…","“I ain’t going—”","She watched him, silent and alert."])
def test_ambiguities(analyzer,text):
    assert not analyzer.check(text,CheckConfig(frozenset({Category.COMMAS})))

def test_lazy_failure_cancellation_cache():
    p=SpacyParser("missing_blue_book_model")
    a=CommaAnalyzer(p)
    assert not a.check("hello",CheckConfig(frozenset()))
    assert not a.check("hello",cancelled=lambda:True)
    assert p.nlp is None
    with pytest.raises(ParserUnavailable): a.check("The machine runs.")
    p=SpacyParser()
    one=p.parse("The blue ship returned.")
    assert p.parse("The blue ship returned.")==one and p.hits==1

def test_structured_validation():
    c=Correction("two", (TextEdit(1,1,"",","),TextEdit(3,4,"d",";")))
    assert c.apply("abcde")=="a,bc;e"
    with pytest.raises(ValueError): c.apply("abcXe")
    with pytest.raises(ValueError):
        Correction("bad",(TextEdit(0,3,"abc",""),TextEdit(1,2,"b",""))).apply("abc")

def test_multiple_date_edits(analyzer):
    text="On April 9 2181 the bells rang."
    f=analyzer.check(text,config("date"))[0]
    assert len(f.corrections[0].edits)==2
    assert f.corrections[0].apply(text)=="On April 9, 2181, the bells rang."

def test_intro_clause_replaces_semicolon(analyzer):
    text = "My only goal; to nap. Although I tried; I failed."
    at = text.index(";", text.index("tried"))
    finding, = analyzer.check(text)
    assert finding.rule_id == "commas.intro_clause"
    assert (finding.start, finding.end, finding.original_text) == (at, at+1, ";")
    assert text[finding.display_start:finding.display_end] == "tried;"
    correction, = finding.corrections
    assert correction.edits == (TextEdit(at, at+1, ";", ","),)
    fixed = correction.apply(text)
    assert fixed == "My only goal; to nap. Although I tried, I failed."
    assert not analyzer.check(fixed)
    with pytest.raises(ValueError):
        correction.apply(fixed)

def test_comma_suggestions_respect_existing_separators(analyzer):
    assert not analyzer.check("I tried; I failed.")
    assert not analyzer.check("Although I tried, I failed.")
    assert not analyzer.check("She gathers copper, silver; and gold.", config("serial"))
    for pair in (",;", ";,"):
        assert not analyzer.check(f"Although I tried{pair} I failed.")

@pytest.mark.parametrize('text', ['“Although I tried; I failed.”', '"Though I tried; I failed."'])
def test_dependent_opener_in_dialogue(analyzer, text):
    finding, = analyzer.check(text)
    assert finding.corrections[0].apply(text) == text.replace(';', ',')
    assert not analyzer.check(text, CheckConfig(check_dialogue=False))

def test_process_parser_shutdown():
    from blue_book_engine.parser import ProcessParser
    parser=ProcessParser()
    assert parser.executor is None
    result=parser.parse("The scout returned.")
    assert result.tokens and parser.initialization_ms>0
    processes=list(parser.executor._processes.values())
    parser.close()
    assert all(not p.is_alive() for p in processes)

@pytest.mark.parametrize("text,corrected", [
    ("When the alarm sounds everyone leaves.", "When the alarm sounds, everyone leaves."),
    ("When the bell rings we run.", "When the bell rings, we run."),
    ("If the engine stops we wait.", "If the engine stops, we wait."),
])
def test_missing_boundary_parser_recovery(analyzer,text,corrected):
    fs=analyzer.check(text,config("intro_clause"))
    assert len(fs)==1
    assert fs[0].corrections[0].apply(text)==corrected
    assert not analyzer.check(corrected,config("intro_clause"))

@pytest.mark.parametrize("text", [
    "When I say he lies.",
    "When the guard sees the dog I rescued.",
    "When the bell rings.",
    "Everyone leaves when the alarm sounds.",
    "When the alarm sounds, everyone leaves.",
    "“When the alarm sounds…”",
])
def test_recovery_does_not_split_complements_or_fragments(analyzer,text):
    assert not analyzer.check(text,config("intro_clause"))
