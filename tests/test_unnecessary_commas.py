"""Direct dependency comma checks, including the reported lighthouse passage."""
from pathlib import Path
import pytest
from blue_book_engine import Category,CheckConfig
from blue_book_engine.commas import CommaAnalyzer
from blue_book_engine.catalog import COMMA_METADATA

@pytest.fixture(scope="module")
def analyzer():return CommaAnalyzer()

CASES=[
 ("subject","The keeper, climbed the narrow stairs.","The keeper climbed the narrow stairs."),
 ("subject","Arthur's heart, skipped a beat.","Arthur's heart skipped a beat."),
 ("subject","The keeper, climbed the stairs, his boots echoing.","The keeper climbed the stairs, his boots echoing."),
 ("verb_object","She opened, the wooden box.","She opened the wooden box."),
 ("verb_object","He lifted, his heavy pack.","He lifted his heavy pack."),
 ("preposition_object","She walked with, a heavy pack.","She walked with a heavy pack."),
 ("preposition_object","A wave crashed against, the tower.","A wave crashed against the tower."),
 ("modifier","He moved with frantic, energy.","He moved with frantic energy."),
 ("modifier","She wore a heavy, coat.","She wore a heavy coat."),
]
@pytest.mark.parametrize("key,bad,good",CASES)
def test_connections(analyzer,key,bad,good):
 cfg=CheckConfig(frozenset({Category.COMMAS}))
 fs=[f for f in analyzer.check(bad,cfg) if f.rule_id=="commas."+key]
 assert len(fs)==1
 assert fs[0].corrections[0].apply(bad)==good
 assert not [f for f in analyzer.check(good,cfg) if f.rule_id=="commas."+key]
 meta=COMMA_METADATA["commas."+key]
 assert meta["default_enabled"]
 assert "supplementary reference" in meta["source_title"]
 assert meta["source_verified"]=="2026-12-06"
 assert meta["source_section"] and meta["source_url"].startswith("https://")

@pytest.mark.parametrize("text",[
 "The captain, exhausted, waited.",
 "Arthur, the keeper, adjusted his spectacles.",
 "The lighthouse, which was old, stood above the sea.",
 "She offered, reluctantly, a warning.",
 "She spoke to, among others, the captain.",
 "She said, ‘The sea is rising.’",
 "She opened the box, a gift from her sister.",
 "On the small wooden desk, beside the brass controls, lay his logbook.",
 "She watched the ship, her hands trembling.",
 "A cold, dark room waited.",
 "“No, captain, I won't.”",
 "With a final glance, she left.",
 "She struck with great, almost terrifying, force.",
 "She wrote with, a celebrated critic recalled, sharp wit.",
 "He lifted, his hands shaking, the heavy lid.",
])
def test_legitimate_boundaries(analyzer,text):
 assert not [f for f in analyzer.check(text) if f.rule_id.split(".")[1] in
  {"subject","verb_object","preposition_object","modifier"}]

@pytest.mark.parametrize("key,bad,good",CASES)
def test_dialogue_unicode_and_switches(analyzer,key,bad,good):
 cfg=CheckConfig(frozenset({Category.COMMAS}))
 text='“'+bad+'” 😀'
 fs=[f for f in analyzer.check(text,cfg) if f.rule_id=="commas."+key]
 assert fs and fs[0].corrections[0].apply(text)=='“'+good+'” 😀'
 assert not analyzer.check(text,CheckConfig(frozenset({Category.COMMAS}),
   { "commas."+k:False for k in ("subject","verb_object","preposition_object","modifier")},check_dialogue=False))

def test_lighthouse_regression(analyzer):
 text=Path("tests/corpus/lighthouse-regression.txt").read_text()
 fs=[f for line in text.splitlines() for f in analyzer.check(line)]
 assert any(f.rule_id=="commas.subject" for f in fs)
 assert any(f.rule_id=="commas.modifier" for f in fs)
 assert len(fs)>=7
 # These locations are manually verified broken connections, not every comma.
 for excerpt in ("keeper, trudged", "Arthur, adjusted", "storm, was", "heart, skipped",
                 "Arthur, gripped", "violent, moods", "frantic, energy"):
  assert excerpt in text
