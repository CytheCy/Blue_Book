import subprocess
import sys
import pytest
from blue_book_engine import (check, Finding, CheckConfig, Category, RuleDefinition,
                              to_qt_position, from_qt_position)


def test_stage_one():
    assert check("He go, she said.", CheckConfig(frozenset({Category.SPELLING}))) == []
    assert check("", CheckConfig(frozenset())) == []
    assert check("x") is not check("x")
    with pytest.raises(TypeError):
        check(b"x")


def test_metadata():
    rule = RuleDefinition("comma.future", Category.COMMAS, "Future", "Placeholder")
    assert CheckConfig().is_enabled(rule)
    assert not CheckConfig(frozenset({Category.SPELLING})).is_enabled(rule)
    assert not CheckConfig(rule_overrides={rule.identifier: False}).is_enabled(rule)
    with pytest.raises(ValueError):
        Finding("x", 4, 1, "bad")
    with pytest.raises(ValueError):
        Finding("x", 0, 1, "bad", confidence=1.1)


def test_offsets():
    text = "a😀e\u0301\n漢"
    for i in range(len(text) + 1):
        assert from_qt_position(text, to_qt_position(text, i)) == i
    for offset in (-1, 99):
        with pytest.raises(ValueError):
            to_qt_position(text, offset)
        with pytest.raises(ValueError):
            from_qt_position(text, offset)
    with pytest.raises(ValueError):
        from_qt_position(text, 2)


def test_no_gui_dependency():
    code = "import blue_book_engine, sys; assert not any(x.startswith(('PySide6', 'blue_book.')) for x in sys.modules); assert blue_book_engine.check('a') == []"
    subprocess.run([sys.executable, "-c", code], check=True)
