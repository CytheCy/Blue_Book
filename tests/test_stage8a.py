"""Catalog execution probes use development examples only."""
import json
from dataclasses import replace
from pathlib import Path

import pytest
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication
from blue_book.gui.sidebar import Sidebar
from blue_book.settings import Settings
from blue_book_engine import RULES, CheckConfig, check
from blue_book_engine.commas import CommaAnalyzer
from blue_book_engine.dictionary import Hunspell
from blue_book_engine.editorial import built_in_profiles
from blue_book_engine.fiction import FictionAnalyzer
from blue_book_engine.grammar import GrammarAnalyzer
from blue_book_engine.parser import SpacyParser
from blue_book_engine.punctuation import PunctuationAnalyzer
from blue_book_engine.spelling import SpellingAnalyzer
from test_comma_gui import settle

ROOT = Path(__file__).parents[1]/'stage8a'


def examples():
    import test_commas, test_unnecessary_commas, test_grammar, test_punctuation, test_fiction
    values={'commas.appositive':'The harp, Mae’s only treasure falls.', 'commas.series':'She found keys coins two lamps and a coat.', 'spelling.dictionary':'The mispelled word.', 'commas.predicate':'She opened the door, and closed it.'}
    for prefix, module in [('commas',test_commas),('commas',test_unnecessary_commas),
                           ('grammar',test_grammar),('punctuation',test_punctuation)]:
        for key,bad,good in module.CASES:
            values[prefix+'.'+key]=bad
    values.update(test_fiction.CASES)
    return values


def controls(sidebar):
    return {'spelling.dictionary':sidebar.spelling_rule, **sidebar.comma_rules,
            **sidebar.punctuation_rules, **sidebar.grammar_rules,
            **sidebar.dialogue_rules, **sidebar.style_rules}


@pytest.fixture(scope='module')
def providers():
    p=SpacyParser()
    d=Hunspell()
    fiction=FictionAnalyzer(p)
    yield dict(spelling=SpellingAnalyzer(d),commas=CommaAnalyzer(p),
               grammar=GrammarAnalyzer(p),punctuation=PunctuationAnalyzer(p),
               style=fiction,dialogue=fiction)
    d.close()


def test_every_switch(qtbot,tmp_path,providers):
    def reopen():
        return Settings(QSettings(str(tmp_path/'rules.ini'),QSettings.IniFormat))
    settings=reopen()
    panel=Sidebar(settings)
    qtbot.addWidget(panel)
    boxes=controls(panel)
    cases=examples()
    assert set(boxes)==set(cases)=={r.identifier for r in RULES}
    for r in RULES:
        rid=r.identifier
        switch=panel.controls[r.category].switch
        switch.setChecked(True)
        box=boxes[rid]
        assert box.isChecked()==r.enabled
        def run(cfg):
            opts={} if r.category in ('commas','spelling') else {'completed':True}
            c=replace(cfg,serial_comma='require',show_optional=True,punctuation_optional=True,
                      em_dash_spacing='closed',ellipsis_representation='unicode',
                      grammar_optional=True,grammar_probable=True,grammar_suppress_uncertain=False,style_observations=True,style_dialogue=True,
                      narration_tense='present',max_sentence_words=6)
            return any(f.rule_id==rid for f in providers[r.category].check(cases[rid],c,**opts))
        for state in (True,False,True):
            box.setChecked(state)
            settings.store.sync()
            c=reopen().engine_config()
            assert run(c)==state,rid
            other='commas.response' if rid=='spelling.dictionary' else 'spelling.dictionary'
            category=other.split('.')[0]
            assert any(f.rule_id==other for f in providers[category].check(cases[other],c))
        switch.setChecked(False)
        assert not run(settings.engine_config()) and box.isChecked()
        switch.setChecked(True)
        assert run(settings.engine_config())
    for box in boxes.values():
        box.setChecked(False)
    settings.store.sync()
    fresh=Sidebar(reopen())
    qtbot.addWidget(fresh)
    assert not any(box.isChecked() for box in controls(fresh).values())


@pytest.mark.parametrize('bad,good,rid',[
    ('Nora opens the gate and Tom steps inside.','Nora opens the gate and steps inside.','commas.compound'),
    ('Tara opens the door, John steps inside.','Tara opens the door, and John steps inside.','commas.splice'),
    ('She opened the door, and closed it.','She opened the door, and he closed it.','commas.predicate'),
    ('“Rowan come see this.”','“Please come see this.”','commas.address'),
    ('The harp, Mae’s only treasure falls.','The harp, Mae’s only treasure, falls.','commas.appositive'),
    ('When the alarm sounds everyone leaves.','When the alarm sounds, everyone leaves.','commas.intro_clause'),
    ('“Have you been here before” Ada asks.','“Have you been here before?” Ada asks.','commas.tag_before'),
    ('The robots that moves along the rail are broken.','The robot which Jill repaired yesterday stops moving.','grammar.agreement'),
    ('The lights flickers twice.','The lights flicker twice.','grammar.agreement'),
    ('One of the connections appear loose.','One of the connections appears loose.','grammar.agreement'),
    ('Behind the gate stands six guards.','Behind the gate stands a guard.','grammar.agreement'),
    ('The collection of stamps are valuable.','The group of robots moves toward the door.','grammar.agreement'),
    ('Neither the courier nor the mechanics knows.','Neither the courier nor the mechanics know.','grammar.agreement'),
    ('The printers is jammed.','The printers are jammed.','grammar.agreement'),
    ('The floor is cleaner then mine.','The floor was cleaner then.','grammar.then_than'),
    ('It folds it’s wings.','It folds its wings.','punctuation.its_possessive'),
    ('Its covered in soot.','Its covered porch is quiet.','punctuation.its_contraction'),
    ('“Wait....?”','“Wait...?”','punctuation.ellipsis_count'),
    ('“Fine.” It says.','“Fine,” it says.','dialogue.tag_punctuation'),
    ('He saw a small little hut.','He saw a little hut.','style.redundancy'),
    ('Deep silence.','She sleeps.','style.fragment'),
])
def test_refinements(providers,bad,good,rid):
    provider=providers[rid.split('.')[0]]
    c=CheckConfig(rule_overrides={rid:True},punctuation_optional=True,style_observations=True)
    opts={} if rid.startswith('commas.') else {'completed':True}
    fs=[f for f in provider.check(bad,c,**opts) if f.rule_id==rid]
    assert fs
    assert not any(f.rule_id==rid for f in provider.check(good,c,**opts))
    for f in fs:
        assert f.original_text==bad[f.start:f.end]
        for fix in f.corrections:
            assert fix.apply(bad)!=bad


def test_multiple_errors_and_policy(providers):
    t="The machine stops near Ada, it's metal fingers opens and closes repeatedly."
    findings=[f for k in ('grammar','punctuation','commas') for f in providers[k].check(t)]
    assert sorted(f.original_text for f in findings)==[',','closes',"it's",'opens']
    t='“Your going to need help. We could of tested it. We would of brought it.”'
    assert not providers['grammar'].check(t)
    cfg=CheckConfig(grammar_dialogue=True,grammar_probable=True,grammar_suppress_uncertain=False)
    assert {f.rule_id for f in providers['grammar'].check(t,cfg)}=={'grammar.your','grammar.could_have','grammar.would_have'}
    assert not providers['grammar'].check(t,replace(cfg,dialogue_policy='conservative'))


def test_diagnostic_editor(window,qtbot):
    w=window
    c=w.checking
    general,strict,author=built_in_profiles()[:3]
    w.settings.apply_profile(general)
    c.configure()
    w.show_statistics()
    original=(ROOT/'original.txt').read_text()
    clipboard=QApplication.clipboard()
    previous=clipboard.text()
    try:
        clipboard.setText(original)
        w.editor.paste()
    finally:
        clipboard.setText(previous)
    settle(qtbot,w)
    assert w.editor.snapshot()==original
    qtbot.waitUntil(lambda:'words' in w.statistics_panel.result.toPlainText(),timeout=30000)
    # The GUI merges identical comma and speech-tag corrections under Dialogue.
    expected=check(original,general.config())
    raw={(f.rule_id,f.start,f.end) for f in expected}
    visible={(f.rule_id,b.position()+f.start,b.position()+f.end) for b,f in c.findings()}
    duplicate={('commas.tag_before',a,b) for rid,a,b in raw if rid=='dialogue.tag_punctuation'}
    assert raw-duplicate==visible
    def find(rid):
        return [(b,f) for b,f in c.findings() if f.rule_id==rid]
    b,f=find('commas.address')[0]
    assert b.text()[f.start:].startswith(' come') and f.start==f.end and f.display_start<f.start
    assert b.layout().formats()
    cursor=c.anchor(b,f)
    generation=c.generation
    c.correct(cursor,f,f.corrections[0],generation)
    settle(qtbot,w)
    assert '“Jeffrey, come' in w.editor.snapshot() and find('grammar.agreement')
    w.editor.undo()
    settle(qtbot,w)
    assert w.editor.snapshot()==original
    w.editor.redo()
    settle(qtbot,w)
    b,f=find('grammar.agreement')[0]
    n=len(find(f.rule_id))
    c.ignore(c.anchor(b,f),f)
    settle(qtbot,w)
    assert len(find(f.rule_id))==n-1
    c.disable_rule(f.rule_id)
    settle(qtbot,w)
    assert not find(f.rule_id) and find('punctuation.its_possessive')
    for profile,rid in [(strict,'style.duplicate'),(author,'custom.author.woman')]:
        w.settings.apply_profile(profile)
        c.configure()
        settle(qtbot,w)
        assert find(rid)
    assert find("style.fragment")


@pytest.mark.parametrize('text',[
    'My uncle let us stay.', 'A noise made him jump.', 'You would have fallen, had I moved.',
    'She might survive, should the storm pass.', 'We saw them leaving.',
    'He runs faster than I.', 'When the horn stops, she runs.',
    'The water is cold,  but the beach is warm.', 'The ground is wet, so I wait.',
    'She bought keys and coins for her bag.', 'She found keys, coins, two lamps and a coat.',
    'Your going to see him was unexpected.', 'The physician has a loose grip.',
    'The order will effect a change.', 'The lights near the window flicker.',
    'The group of robots moves toward the door.', 'The robots near the container move toward the door.',
    '“I am home,” she whispers.', '“Are we late?” He opens the gate.',
    '“Wait…” he says.', 'A six-legged drone.', 'Six armed guards enter.',
])
def test_accepted_readings(providers,text):
    for name in ('commas','punctuation','grammar','dialogue'):
        assert not providers[name].check(text),name


def test_clause_boundary_not_fused(providers):
    text='When the horn stops she runs.'
    assert not providers['grammar'].check(text)
    f,=providers['commas'].check(text)
    assert f.corrections[0].apply(text)=='When the horn stops, she runs.'


def test_prose_spaces(providers):
    p=providers['punctuation']
    t='She waits.  He  leaves.'
    f,=p.check(t)
    assert f.corrections[0].apply(t)=='She waits.  He leaves.'
    assert not p.check('Line  one | left  column')
    assert not p.check('  Indented text.')


def test_interrupted_quote_only_fix_tag(providers):
    t='“I thought.” she said, “that you knew.”'
    fs=providers['dialogue'].check(t)
    assert [f.rule_id for f in fs]==['dialogue.tag_punctuation']
    assert fs[0].corrections[0].apply(t)=='“I thought,” she said, “that you knew.”'


def test_all_executable_fixes_round_trip(window,providers):
    from blue_book.files import LoadedFile
    c=window.checking
    original_cases=examples()
    config=CheckConfig(rule_overrides={r.identifier:True for r in RULES},
        show_optional=True,serial_comma='require',grammar_dialogue=True,grammar_probable=True,
        grammar_suppress_uncertain=False,grammar_optional=True,grammar_dialogue_reviews=True,
        punctuation_optional=True,style_observations=True,style_dialogue=True,narration_tense='present',
        em_dash_spacing='closed',ellipsis_representation='unicode',max_sentence_words=6)
    paragraphs=(ROOT/'original.txt').read_text().splitlines()
    tested=set()
    for t in set(original_cases.values())|set(paragraphs):
        if not t:continue
        for name,analyzer in providers.items():
            if name=='style':continue  # same provider as dialogue
            options={} if name in ('spelling','commas') else {'completed':True}
            for f in analyzer.check(t,config,**options):
                for fix in f.corrections or f.suggestions:
                    expected=fix.apply(t) if f.corrections else t[:f.start]+fix+t[f.end:]
                    window.editor.load(LoadedFile('😀\n'+t,()))
                    block=window.editor.document().lastBlock()
                    anchor=c.anchor(block,f)
                    generation=c.generation
                    c.correct(anchor,f,fix,generation)
                    assert window.editor.snapshot()=='😀\n'+expected
                    window.editor.undo()
                    assert window.editor.snapshot()=='😀\n'+t
                    c.correct(anchor,f,fix,generation)
                    assert window.editor.snapshot()=='😀\n'+t
                    window.editor.redo()
                    assert window.editor.snapshot()=='😀\n'+expected
                    tested.add(f.rule_id)
    assert {'grammar.fused','commas.date','spelling.dictionary','dialogue.beat_punctuation',
            'punctuation.hyphen_compound','style.duplicate'}<=tested


def test_archive_negative_controls(providers):
    # The archive contains the same text under different profiles.
    archive=ROOT.parent/'tools/stage7a/data/holdout-v1.jsonl'
    cases={r['id']:r for r in map(json.loads,archive.open())}
    profiles={p.name:p.config() for p in built_in_profiles()}
    ids='049 057 099 070 078-author 023 036 044 052 067 067-author 070-author 072 072-author 078'.split()
    for suffix in ids:
        row=cases['original-'+suffix]
        c=profiles[row['profile']]
        for category in ('grammar','commas','punctuation','dialogue'):
            for f in providers[category].check(row['text'],c):
                if f.category=='style' or f.classification in ('informational','preference','editorial'):
                    continue
                assert suffix=='099' and f.rule_id=='grammar.agreement', (suffix,f)


@pytest.mark.parametrize('rid,text',[
    ('style.repetition','An ember.\nAn ember.\nAn ember.'),
    ('style.openings','We took aim.\nWe took shelter.\nWe took turns.'),
    ('style.phrase_repetition','A soft voice called.\nA soft voice spoke.\nA soft voice replied.'),
])
def test_production_repetition_switches(rid,text):
    from blue_book_engine.fiction_document import FictionDocument
    doc=FictionDocument()
    for state in (True,False,True):
        doc.configure(CheckConfig(rule_overrides={rid:state},style_observations=True))
        assert any(f.rule_id==rid for f in doc.update(text))==state


def test_dictionary_exceptions(providers):
    words=frozenset(['tray','rb','crem','fem','fab-all','alot'])
    assert not providers['spelling'].check('Tray RB, Crem, Fem, fab-all, alot.',personal=words)
    assert providers['spelling'].check('Alot')[0].suggestions[0]=='A lot'


def test_coordinated_clause_before_semicolon(providers):
    t='The river rose above the wall and we fled to the hills; the mill was lost.'
    marks=[f for f in providers['commas'].check(t) if f.rule_id=='commas.compound']
    assert len(marks)==1 and marks[0].start==t.index(' and')
    assert not providers['commas'].check('The river rose above the wall and flooded the village; we fled.')


@pytest.mark.parametrize('text',[
    'He might do more than that.', 'She could have a pet.',
    'The person waited for a child to do the work.', '“Wait,” interrupted he.',
    'The captain went fishin’ because the people knows him.',
])
def test_no_unsafe_inflection(providers,text):
    assert not providers['grammar'].check(text)


def test_no_break_inside_contracted_relative(providers):
    assert not providers['commas'].check('If it’s gold you’re after I have none.')


@pytest.mark.parametrize('text',[
    'I never doubted but that she would return before dawn.',
    'He told me that I could stay and that he would take the first watch.',
])
def test_coordinated_complements(providers,text):
    assert not [f for f in providers['commas'].check(text) if f.rule_id=='commas.compound']


@pytest.mark.parametrize('text,expected',[
    ('“Do you remember.” she asked.', '“Do you remember?” she asked.'),
    ('"Please wait. Where are you going." he asks.', '"Please wait. Where are you going?" he asks.'),
    ('“Why did we stop.” it says.', '“Why did we stop?” it says.'),
    ('“You can leave.” he said.', '“You can leave,” he said.'),
])
def test_tag_repairs_agree(providers,text,expected):
    results={}
    for provider in ('dialogue','commas','punctuation'):
        for f in providers[provider].check(text,CheckConfig(punctuation_optional=True)):
            if f.rule_id in ('commas.tag_before','dialogue.tag_punctuation','punctuation.direct_question'):
                results[f.rule_id]=f.corrections[0].apply(text)
    assert {'commas.tag_before','dialogue.tag_punctuation'}<=results.keys()
    assert set(results.values())=={expected}


def test_no_question_repairs_on_attribution_or_beat(providers):
    for text in ('“Why did you leave,” he asked, “before dawn?”',
                 '“You can leave.” He says that every time.',
                 '“May I come in?” It opens the door.'):
        for name in ('dialogue','commas','punctuation'):
            assert not any(f.corrections for f in providers[name].check(text,CheckConfig(punctuation_optional=True)))


@pytest.mark.parametrize('text,expected',[
    ('She do not want to.', 'She does not want to.'),
    ('The children listen to him.', 'The children listen to him.'),
    ('A boy waited for him to do the work.', 'A boy waited for him to do the work.'),
])
def test_finite_auxiliary_not_stranded_infinitive(providers,text,expected):
    fs=providers['grammar'].check(text)
    assert len(fs)==int(text!=expected)
    for f in fs:
        assert f.corrections[0].apply(text)==expected


@pytest.mark.parametrize('text,expected',[
    ('When the bell rings I don’t move.', 'When the bell rings, I don’t move.'),
    ('If you see my brother don’t mention the accident.', 'If you see my brother, don’t mention the accident.'),
    ('We turn off the light and the last part of the show begins.', 'We turn off the light, and the last part of the show begins.'),
    ('“Are there enough tickets” he asked.', '“Are there enough tickets?” he asked.'),
    ('You know the answer, I suppose.', None),
    ('He still remembers, she thinks.', None),
    ('They turn off the lights and the fans.', None),
    ('If you see my brother, don’t say anything.', None),
])
def test_comment_and_clause_boundaries(providers,text,expected):
    for optional in (False,True):
        fs=providers['commas'].check(text,CheckConfig(show_optional=optional))
        assert [f.corrections[0].apply(text) for f in fs]==([expected] if expected else [])


def test_possible_finite_predicate(providers):
    assert not providers['style'].check('The lamp on the desk flickers.',
        CheckConfig(rule_overrides={'style.fragment':True}), completed=True)
