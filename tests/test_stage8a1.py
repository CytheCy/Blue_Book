"""Stage 8A.1 development controls. No access to the v1 holdout."""
from dataclasses import replace

import pytest

from blue_book_engine import Category, CheckConfig
from blue_book_engine.commas import CommaAnalyzer
from blue_book_engine.dictionary import Hunspell
from blue_book_engine.editorial import CustomRule, built_in_profiles
from blue_book_engine.grammar import GrammarAnalyzer
from blue_book_engine.parser import SpacyParser
from blue_book_engine.personal import PersonalDictionary
from blue_book_engine.punctuation import PunctuationAnalyzer
from blue_book_engine.spelling import SpellingAnalyzer, one_edit, ranked_suggestions


@pytest.fixture(scope='module')
def analyzers():
    parser = SpacyParser()
    dictionary = Hunspell()
    yield dict(grammar=GrammarAnalyzer(parser), commas=CommaAnalyzer(parser),
               punctuation=PunctuationAnalyzer(parser), spelling=SpellingAnalyzer(dictionary))
    dictionary.close()


# Each edit is applied to the full original. Every other character must survive.
PAIRS = [
    ('grammar.agreement', 'The collection of damaged processors are expensive.', 'are', 'is'),
    ('grammar.agreement', 'Each of the maintenance robots carry a scanner.', 'carry', 'carries'),
    ('grammar.agreement', 'The machine that processes the batteries require maintenance.', 'require', 'requires'),
    ('grammar.agreement', 'Along the corridor stands three security robots.', 'stands', 'stand'),
    ('grammar.agreement', 'One of them have a secret.', 'have', 'has'),
    ('grammar.agreement', 'The number of robots are increasing.', 'are', 'is'),
    ('grammar.agreement', 'A number of robots is missing.', 'is ', 'are '),
    ('grammar.agreement', 'Over the threshold hangs two silver bells.', 'hangs', 'hang'),
    ('grammar.agreement', 'Inside the shed are a nest of straw.', 'are', 'is'),
    ('grammar.agreement', 'Behind the wall was three black cats.', 'was', 'were'),
    ('grammar.agreement', 'Some of the children has left.', 'has', 'have'),
    ('grammar.agreement', 'A fox with white ears were sleeping.', 'were', 'was'),
    ('grammar.agreement', 'The bride and groom was both late.', 'was', 'were'),
    ('grammar.agreement', 'The mice has already escaped.', 'has', 'have'),
    ('grammar.agreement', 'The trees near my home is tall.', 'is', 'are'),
    ('grammar.agreement', 'The younger one play a flute.', 'play', 'plays'),
    ('grammar.agreement', 'Nobody in the city were prepared.', 'were', 'was'),
    ('grammar.agreement', 'Her letter have been sent.', 'have', 'has'),
    ('grammar.agreement', 'A stranger with three cats do not look up.', 'do', 'does'),
    ('grammar.agreement', 'The jars is empty, the room is full of light.', 'is empty', 'are empty'),
    ('grammar.participle', 'I’ve broke only two of them.', 'broke', 'broken'),
    ('grammar.participle', 'She had came to ask about Crem.', 'came', 'come'),
    ('grammar.modal_base', 'I must makes a choice.', 'makes', 'make'),
    ('grammar.could_have', 'She could of danced until dawn.', 'of', 'have'),
    ('grammar.should_have', 'We should of sold only three.', 'of', 'have'),
    ('grammar.would_have', 'He would of liked that.', 'of', 'have'),
    ('grammar.article', 'I bought an wooden spoon.', 'an', 'a'),
    ('grammar.article', 'A enormous kite floated past.', 'A ', 'An '),
    ('grammar.then_than', 'The tower was brighter then the moon.', 'then', 'than'),
    ('grammar.then_than', 'Ice is more expensive then gold.', 'then', 'than'),
    ('grammar.to_too', 'I spent two much on repairs.', 'two', 'too'),
    ('grammar.passed', 'The bubble rises passed the window.', 'passed', 'past'),
    ('punctuation.its_possessive', 'The owl lowers it’s head.', 'it’s', 'its'),
    ('punctuation.its_possessive', "We painted it's doors green.", "it's", 'its'),
    ('commas.intro_clause', 'As I reached across him a loose coin fell.', 'him a', 'him, a'),
    ('commas.intro_clause', 'By the time I reach the pier the boat is empty.', 'pier the', 'pier, the'),
    ('commas.intro_clause', 'As soon as I lifted the lid the noise stopped.', 'lid the', 'lid, the'),
    ('commas.intro_clause', "If it's raining take the picture outside.", 'raining take', 'raining, take'),
    ('commas.appositive', 'My aunt, a gifted liar denied everything.', 'liar denied', 'liar, denied'),
    ('commas.tag_before', '“Do you hear me” the pilot asks.', 'me”', 'me?”'),
    ('commas.tag_before', '"Tell me where you found it" I say.', 'it"', 'it,"'),
    ('commas.splice', 'It blinks, I drop my keys.', ',', ';'),
]


@pytest.mark.parametrize('rid,text,bad,good', PAIRS)
def test_exact_and_rescan(analyzers, rid, text, bad, good):
    config = built_in_profiles()[1].config()
    provider = analyzers[rid.split('.')[0]]
    expected = text.replace(bad, good, 1)
    hits = [f for f in provider.check(text, config) if f.rule_id == rid]
    assert len(hits) == 1
    assert hits[0].corrections[0].apply(text) == expected
    assert not [f for f in provider.check(expected, config) if f.rule_id == rid]
    off = replace(config, rule_overrides={rid:False})
    assert not [f for f in provider.check(text, off) if f.rule_id == rid]


@pytest.mark.parametrize('text', [
    'I saw a little red spark go drifting across the sky.',
    'I watched the captain walk away.',
    'If you see her father, don’t tell him I said so.',
    'I wish the captain were here.',
    'If the child were older, I would send her.',
    'A number of robots are missing.',
    'The number of robots is increasing.',
    'The machines that require maintenance are downstairs.',
    'The staff are waiting. The family is here.',
    'Five miles is a long way.',
    'Some of the rice is cold.',
    'The file may lie open on the desk.',
    '“He should of sold it,” I say.',
    'The bed and breakfast is closed.',
    'The captain demands that the woman give it back.',
    'The room was darker then.',
    'She could of course have left.',
    'She has come home. I’ve broken a cup.',
    'The plane flew past an old tower.',
    'The maintenance robot needs a replacement processor.',
    'The robots’ batteries are empty.',
    'The children’s equipment is missing.',
    'It’s a trap. It lowers its head.',
    'I wonder how much it’s worth.',
    'A small red maintenance robot.',
    'Three large metal containers.',
    'A heavily damaged replacement processor.',
    'My only brother, who lives in Seattle, is visiting.',
    'Jill, who repaired the machine yesterday, enters the room.',
    'The robot that repaired the container is missing.',
    'The file which contains the address is here.',
    'The old captain gave the order and walked away.',
    'She stared as if she had never seen me.',
    'I took up the envelope and saw scrawled in red ink the letter K.',
    'By degrees, I remember, a stronger light pressed upon my nerves.',
    '“Did you call?” the pilot asks.',
    '“Stop.” The boy looks away.',
])
def test_editorial_restraint(analyzers, text):
    for name in ('grammar','punctuation','commas'):
        assert not analyzers[name].check(text)


def test_affect_review(analyzers):
    result = analyzers['grammar'].check('This may effect your income.')
    assert len(result) == 1 and result[0].rule_id == 'grammar.affect'
    assert not result[0].corrections
    assert not analyzers['grammar'].check('She may effect a change.')


def test_term_portability(tmp_path, analyzers):
    terms = 'Fem Fems Crem Tray RB Fab-all Humes Fertal Nursery Colony'.split()
    d = PersonalDictionary(tmp_path/'private.json')
    for term in terms:
        d.add(term)
    d.export_words(tmp_path/'export.txt')
    imported = PersonalDictionary(tmp_path/'imported.json')
    imported.import_words(tmp_path/'export.txt')
    spelling = analyzers['spelling']
    assert not spelling.check(' '.join(terms) + ' Crem’s Fems’ FAB-ALL', personal=imported.words)
    text = '😀 Cerm Nursrey Colony Fab-al'
    results = spelling.check(text, personal=imported.words)
    assert [f.suggestions[0] for f in results] == ['Crem','Nursery','Fab-all']
    assert spelling.check('Cerm')[0].suggestions[0] != 'Crem'
    assert imported.words == d.words
    custom = CustomRule.create('forge', replacement='Fab-all')
    config = CheckConfig(enabled_categories={Category.SPELLING, Category.STYLE}, custom_rules=(custom,))
    assert not spelling.check('Fab-all',config)
    assert spelling.check('Fab-al',config)[0].suggestions[0]=='Fab-all'
    disabled=replace(config,rule_overrides={custom.identifier:False})
    # The stock lexicon accepts both halves of Fab-all separately.
    assert spelling.check('Fab-al',disabled)[0].suggestions[0] != 'Fab-all'
    name=CustomRule.create('foundry',replacement='Crem')
    names=replace(config,custom_rules=(name,))
    assert not spelling.check('Crem',names)
    assert spelling.check('Crem',replace(names,rule_overrides={name.identifier:False}))
    assert spelling.check('Zzarblox', config)


@pytest.mark.parametrize('word,expected', [('do’nt','don’t'),('dont',"don't"),('didnt',"didn't"),
                                           ('peice','piece'),('teh','the'),('alot','a lot')])
def test_popup_and_engine_rank_match(analyzers,word,expected):
    spelling=analyzers['spelling']
    choices=spelling.check(word)[0].suggestions
    assert choices==ranked_suggestions(spelling.dictionary,word)
    assert choices[0]==expected


def test_one_edit():
    assert all(one_edit('word', w) for w in ('wrod','wold','wor','words'))
    assert not any(one_edit('word', w) for w in ('word','wardrobe','wormy'))


def test_independent_adjacent(analyzers):
    text='😀 The jars is empty, the room is full of light.'
    for category, rid in ((Category.GRAMMAR,'grammar.agreement'),(Category.COMMAS,'commas.splice')):
        provider = analyzers[category.value]
        hits = provider.check(text, CheckConfig(enabled_categories={category}))
        assert rid in {f.rule_id for f in hits}
        assert not provider.check(text, CheckConfig(enabled_categories=set()))


def test_imperative_after_opening(analyzers):
    text = 'If you see her father don’t tell him I said so.'
    assert not analyzers['grammar'].check(text)
    comma, = analyzers['commas'].check(text)
    assert comma.corrections[0].apply(text) == 'If you see her father, don’t tell him I said so.'


@pytest.mark.parametrize('rid,text', [
    ('grammar.fused', "The bird opens it's wings."),
    ('grammar.object_case', 'As the train rolled by he waved to his friends.'),
    ('commas.compound', '“I need more time,” I said, “but I can do it.”'),
    ('commas.splice', 'I saw the mountains, the slopes of which glittered in the sun.'),
    ('commas.modifier', '“You are a little early, Hope,” he said.'),
    ('commas.subject', 'O brother, think of us.'),
    ('commas.intro_clause', 'When she found her family again she was happy.'),
    ('spelling.dictionary', "Yesterday’s tickets and tomorrow's paper."),
])
def test_review_guards(analyzers,rid,text):
    assert not [f for f in analyzers[rid.split('.')[0]].check(text) if f.rule_id == rid]


def test_pronoun_directly_attached_to_auxiliary(analyzers):
    text = 'This account of you we has from all quarters received.'
    finding, = analyzers['grammar'].check(text)
    assert finding.corrections[0].apply(text) == text.replace('has','have')
