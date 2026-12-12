import pytest

from dirty_equals import (
    AnyThing,
    DirtyEquals,
    FunctionCheck,
    IsDict,
    IsFalseLike,
    IsIgnoreDict,
    IsInt,
    IsNegative,
    IsOneOf,
    IsPartialDict,
    IsPositive,
    IsPositiveInt,
    IsStr,
    IsStrictDict,
)
from dirty_equals._base import DirtyEqualsMeta


@pytest.mark.parametrize(
    'input_value,expected',
    [
        ({}, IsDict),
        ({}, IsDict()),
        ({'a': 1}, IsDict(a=1)),
        ({1: 2}, IsDict({1: 2})),
        ({'a': 1, 'b': 2}, IsDict(a=1, b=2)),
        ({'b': 2, 'a': 1}, IsDict(a=1, b=2)),
        ({'a': 1, 'b': None}, IsDict(a=1, b=None)),
        ({'a': 1, 'b': 3}, ~IsDict(a=1, b=2)),
        # partial dict
        ({1: 10, 2: 20}, IsPartialDict({1: 10})),
        ({1: 10}, IsPartialDict({1: 10})),
        ({1: 10, 2: 20}, IsPartialDict({1: 10})),
        ({1: 10, 2: 20}, IsDict({1: 10}).settings(partial=True)),
        ({1: 10}, ~IsPartialDict({1: 10, 2: 20})),
        ({1: 10, 2: None}, ~IsPartialDict({1: 10, 2: 20})),
        # ignore dict
        ({}, IsIgnoreDict()),
        ({'a': 1, 'b': 2}, IsIgnoreDict(a=1, b=2)),
        ({'a': 1, 'b': None}, IsIgnoreDict(a=1)),
        ({1: 10, 2: None}, IsIgnoreDict({1: 10})),
        ({'a': 1, 'b': 2}, ~IsIgnoreDict(a=1)),
        ({1: 10, 2: False}, ~IsIgnoreDict({1: 10})),
        ({1: 10, 2: False}, IsIgnoreDict({1: 10}).settings(ignore={False})),
        # strict dict
        ({}, IsStrictDict()),
        ({'a': 1, 'b': 2}, IsStrictDict(a=1, b=2)),
        ({'a': 1, 'b': 2}, ~IsStrictDict(b=2, a=1)),
        ({1: 10, 2: 20}, IsStrictDict({1: 10, 2: 20})),
        ({1: 10, 2: 20}, ~IsStrictDict({2: 20, 1: 10})),
        ({1: 10, 2: 20}, ~IsDict({2: 20, 1: 10}).settings(strict=True)),
        # combining types
        ({'a': 1, 'b': 2, 'c': 3}, IsStrictDict(a=1, c=3).settings(partial=True)),
        ({'a': 1, 'b': 2, 'c': 3}, IsStrictDict(a=1, b=2).settings(partial=True)),
        ({'a': 1, 'b': 2, 'c': 3}, IsStrictDict(b=2, c=3).settings(partial=True)),
        ({'a': 1, 'c': 3, 'b': 2}, ~IsStrictDict(b=2, c=3).settings(partial=True)),
    ],
)
def test_is_dict(input_value, expected):
    assert input_value == expected


def test_ne_repr_partial_dict():
    v = IsPartialDict({1: 10, 2: 20})

    with pytest.raises(AssertionError):
        assert 1 == v

    assert str(v) == 'IsPartialDict(1=10, 2=20)'


def test_ne_repr_strict_dict():
    v = IsStrictDict({1: 10, 2: 20})

    with pytest.raises(AssertionError):
        assert 1 == v

    assert str(v) == 'IsStrictDict(1=10, 2=20)'


def test_args_and_kwargs():
    with pytest.raises(TypeError, match='IsDict requires either a single argument or kwargs, not both'):
        IsDict(1, x=4)


def test_multiple_args():
    with pytest.raises(TypeError, match='IsDict expected at most 1 argument, got 2'):
        IsDict(1, 2)


def test_arg_not_dict():
    with pytest.raises(TypeError, match="expected_values must be a dict, got <class 'int'>"):
        IsDict(1)


def test_combine_partial_ignore():
    d = IsPartialDict(a=2, b=2, c=3)
    with pytest.raises(TypeError, match='partial and ignore cannot be used together'):
        d.settings(ignore={1})


def ignore_42(value):
    return value == 42


def test_callable_ignore():
    assert {'a': 1} == IsDict(a=1).settings(ignore=ignore_42)
    assert {'a': 1, 'b': 42} == IsDict(a=1).settings(ignore=ignore_42)
    assert {'a': 1, 'b': 43} != IsDict(a=1).settings(ignore=ignore_42)


@pytest.mark.parametrize(
    'd,expected_repr',
    [
        (IsDict, 'IsDict'),
        (IsDict(), 'IsDict()'),
        (IsPartialDict, 'IsPartialDict'),
        (IsPartialDict(), 'IsPartialDict()'),
        (IsDict().settings(partial=True), 'IsDict[partial=True]()'),
        (IsIgnoreDict(), 'IsIgnoreDict()'),
        (IsIgnoreDict().settings(ignore={7}), 'IsIgnoreDict[ignore={7}]()'),
        (IsIgnoreDict().settings(ignore={None}), 'IsIgnoreDict()'),
        (IsIgnoreDict().settings(ignore=None), 'IsIgnoreDict[ignore=None]()'),
        (IsDict().settings(ignore=ignore_42), 'IsDict[ignore=ignore_42]()'),
        (IsDict().settings(ignore={7}), 'IsDict[ignore={7}]()'),
        (IsDict().settings(ignore={None}), 'IsDict[ignore={None}]()'),
        (IsPartialDict().settings(partial=False), 'IsPartialDict[partial=False]()'),
        (IsStrictDict, 'IsStrictDict'),
        (IsStrictDict(), 'IsStrictDict()'),
        (IsDict().settings(strict=True), 'IsDict[strict=True]()'),
        (IsStrictDict().settings(strict=False), 'IsStrictDict[strict=False]()'),
    ],
)
def test_not_equals_repr(d, expected_repr):
    assert repr(d) == expected_repr


def test_ignore():
    def custom_ignore(v: int) -> bool:
        return v % 2 == 0

    assert {'a': 1, 'b': 2, 'c': 3, 'd': 4} == IsDict(a=1, c=3).settings(ignore=custom_ignore)


def test_ignore_with_is_str():
    api_data = {'id': 123, 'token': 't-abc123', 'dob': None, 'street_address': None}

    token_is_str = IsStr(regex=r't\-.+')
    assert api_data == IsIgnoreDict(id=IsPositiveInt, token=token_is_str)
    assert token_is_str.value == 't-abc123'


def test_unhashable_value():
    a = {'a': 1}
    api_data = {'b': a, 'c': None}
    assert api_data == IsIgnoreDict(b=a)


@pytest.mark.parametrize(
    'matcher',
    [
        IsPositiveInt(),
        IsInt(gt=0),
        IsOneOf(1, 3),
        IsInt | IsStr,
        IsInt & IsPositive,
        ~IsNegative,
    ],
)
def test_ignore_callable_with_dirty_equals_instances(matcher):
    seen = []

    def is_even(v: int) -> bool:
        seen.append(v)
        return v % 2 == 0

    assert {'a': 1, 'b': 2, 'c': 3, 'd': 4} == IsIgnoreDict(a=1, c=matcher).settings(ignore=is_even)
    assert {'a': 1, 'b': 2, 'd': 4} != IsIgnoreDict(a=1, c=matcher).settings(ignore=is_even)
    assert all(isinstance(v, int) for v in seen)


@pytest.mark.parametrize(
    'ignore,matcher,matching,missing_key',
    [
        ([''], IsStr(), {'a': 1, 'b': '', 'c': 'hi'}, {'a': 1, 'b': ''}),
        ([0], IsInt(), {'a': 1, 'b': 0, 'c': 5}, {'a': 1, 'b': 0}),
        ((0,), IsInt | IsStr, {'a': 1, 'b': 0, 'c': 'ok'}, {'a': 1, 'b': 0}),
        ([None], IsOneOf(None, 1), {'a': 1, 'b': None, 'c': 1}, {'a': 1, 'b': None}),
        ([0], IsFalseLike(), {'a': 1, 'b': 0, 'c': ''}, {'a': 1, 'b': 0}),
    ],
)
def test_ignore_container_with_dirty_equals_instances(ignore, matcher, matching, missing_key):
    expected = IsDict(a=1, c=matcher).settings(ignore=ignore)
    assert matching == expected
    assert missing_key != expected


def test_ignore_container_does_not_evaluate_dirty_equals_matcher():
    calls = []
    matcher = FunctionCheck(lambda v: (calls.append(v), v == 'ok')[1])
    expected = IsDict(a=1, b=matcher).settings(ignore=[None])
    assert {'a': 1, 'c': None} != expected
    assert calls == []
    with pytest.raises(AttributeError):
        _ = matcher.value
    assert {'a': 1, 'b': 'ok', 'c': None} == expected
    assert calls == ['ok']
    assert matcher.value == 'ok'


def test_ignore_custom_dirty_equals_metaclass_and_non_dirty_types():
    class CustomMeta(DirtyEqualsMeta):
        pass

    class CustomDirty(DirtyEquals[int], metaclass=CustomMeta):
        def equals(self, other: object) -> bool:
            return other == 3

    assert {'a': 1, 'b': 2, 'c': 3} == IsDict(a=1, c=CustomDirty).settings(ignore=lambda v: v % 2 == 0)
    assert {'a': 1, 'b': 2, 'c': 3} == IsDict(a=1, c=CustomDirty()).settings(ignore=lambda v: v % 2 == 0)
    assert {'a': 1, 'b': None, 'c': 'hi'} == IsDict(a=1, c=AnyThing()).settings(ignore=[None])
    assert {'a': 1, 'b': type(None)} == IsDict(a=1).settings(ignore=[type(None)])
    assert {'a': 1, 'b': int} == IsDict(a=1).settings(ignore={int})


def test_ignore_value_with_custom_metaclass_blocking_mro():
    class BlockingMroMeta(type):
        def __getattribute__(cls, name: str) -> object:
            if name == '__mro__':
                raise RuntimeError('blocked __mro__')
            return super().__getattribute__(name)

    class CustomValue(metaclass=BlockingMroMeta):
        pass

    ignored_value = CustomValue()
    assert {'a': 1, 'b': ignored_value} == IsDict(a=1).settings(ignore=[ignored_value])
    assert {'a': 1, 'b': ignored_value} != IsDict(a=1).settings(ignore=[None])
