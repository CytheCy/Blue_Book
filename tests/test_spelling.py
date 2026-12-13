import json
import subprocess
import sys
import pytest
from blue_book_engine import CheckConfig, Category, Finding
from blue_book_engine.dictionary import Hunspell
from blue_book_engine.spelling import SpellingAnalyzer, SpellingOptions
from blue_book_engine.tokenization import tokens, key
from blue_book_engine.personal import PersonalDictionary

@pytest.fixture(scope='module')
def analyzer():
    dictionary = Hunspell()
    yield SpellingAnalyzer(dictionary)
    dictionary.close()

@pytest.mark.parametrize('text', ["The quiet writer watched the rain.", "Don't isn't can't writer's writers'", '“Hello,” she said—then… vanished.', 'well-known mother-in-law', "don’t isn’t writer’s"])
def test_correct(analyzer, text):
    assert analyzer.check(text) == []

@pytest.mark.parametrize('text', ['teh', 'recieve', 'mispelled', 'Zorblax', 'Mispelled', '😀 mispelled'])
def test_errors(analyzer, text):
    findings = analyzer.check(text, revision=12)
    assert findings
    for finding in findings:
        assert text[finding.start:finding.end] == finding.original_text
        assert finding.revision == 12
        assert finding.category == Category.SPELLING
        assert finding.rule_name

def test_suggestions(analyzer):
    assert 'receive' in analyzer.check('recieve')[0].suggestions

def test_exclusions(analyzer):
    assert not analyzer.check('https://mispelled.example/foo a@mispelled.example `mispelled` [hello](mispelled.md) 123 ABC123')
    assert not analyzer.check('```python\nmispelled\n```')
    assert analyzer.check('**mispelled**')[0].original_text == 'mispelled'

def test_options(analyzer):
    assert not analyzer.check('Mispelled', options=SpellingOptions(capitalized=False))
    assert not analyzer.check('mispelled', options=SpellingOptions(ordinary=False))
    assert analyzer.check('abc123', options=SpellingOptions(numbers=True))
    assert not analyzer.check('badly-mispelled', options=SpellingOptions(hyphenated=False))
    assert not analyzer.check('mispelled', CheckConfig(rule_overrides={'spelling.dictionary': False}))
    assert not analyzer.check('mispelled', CheckConfig(frozenset()))
    assert not analyzer.check('Zorblax Zorblax’s', personal=frozenset({key('Zorblax')}))
    assert not analyzer.check('mispelled', cancelled=lambda: True)

def test_tokens():
    text = "😀 e\u0301lan—Zorblax’s…hello-world **hello**"
    found = list(tokens(text))
    assert [t.text for t in found] == ['e\u0301lan', 'Zorblax’s', 'hello-world', 'hello']
    assert all(text[t.start:t.end] == t.text for t in found)

def test_personal(tmp_path):
    path = tmp_path/'words.json'
    dictionary = PersonalDictionary(path)
    dictionary.add('Zorblax')
    dictionary.add('zorblax')
    dictionary.add('Éowyn')
    assert len(dictionary.words) == 2
    assert PersonalDictionary(path).words == dictionary.words
    exported = tmp_path/'export.txt'
    dictionary.export_words(exported)
    another = PersonalDictionary(tmp_path/'other.json')
    another.import_words(exported)
    assert another.words == dictionary.words
    dictionary.remove('ZORBLAX')
    assert len(PersonalDictionary(path).words) == 1
    with pytest.raises(ValueError):
        dictionary.add('two words')
    exported.write_text('valid\ntwo words\n')
    with pytest.raises(ValueError):
        dictionary.import_words(exported)
    assert len(dictionary.words) == 1

@pytest.mark.parametrize('contents', [b'broken', b'{}', b'[123]', b'\xff'])
def test_corruption(tmp_path, contents):
    path = tmp_path/'words.json'
    path.write_bytes(contents)
    dictionary = PersonalDictionary(path)
    assert dictionary.error and not dictionary.words
    dictionary.add('Zorblax')
    assert path.with_name('words.json.damaged').read_bytes() == contents
    assert PersonalDictionary(path).words

def test_future_contract():
    f = Finding('commas.future', 3, 3, 'Insert punctuation', (',',), category=Category.COMMAS,
        rule_name='Future', original_text='', source_reference='Book reference', definite=False, confidence=.5)
    assert f.start == f.end and not f.definite
    subprocess.run([sys.executable, '-c', "from blue_book_engine.spelling import SpellingAnalyzer; from blue_book_engine.personal import PersonalDictionary; import sys; assert not any(n.startswith('PySide6') for n in sys.modules)"], check=True)


def test_accented_dictionary_policy(analyzer):
    # Dictionary editions differ in their loanwords; preserve Unicode and allow personal entries.
    assert not analyzer.check('café naïve résumé', personal=frozenset(map(key, ['café', 'naïve', 'résumé'])))


def test_rule_dispatch():
    from blue_book_engine.rules import RuleDefinition, execute_rules
    class Future:
        definition = RuleDefinition('future.test', Category.COMMAS, 'Test provider', 'Contract test')
        def check(self, text):
            return [Finding('future.test', 0, 0, 'Insertion'), Finding('future.test', 0, len(text), 'Overlap')]
    assert len(execute_rules('hello', CheckConfig(), [Future()])) == 2
    assert not execute_rules('hello', CheckConfig(rule_overrides={'future.test': False}), [Future()])
