from collections import ChainMap, OrderedDict
from types import MappingProxyType

import pytest

from glom import glom, Glommer, Spec, T, S


def test_spec():
    assert glom(5, T) == 5  # check assumption about echo behavior
    echo = Spec(T)
    assert echo.glom(5) == 5
    assert glom(5, echo) == 5
    echo2 = Spec(echo)
    assert echo2.glom(5) == 5

    with pytest.raises(TypeError, match='expected spec to be'):
        glom({}, object())
    return

def test_scope_spec():
    scope_spec = Spec(S)
    assert scope_spec.glom(5, scope={'cat': 1})['cat'] == 1
    cat_scope_spec = Spec(scope_spec, scope={'cat': 1})
    assert 'cat' in repr(cat_scope_spec)
    assert cat_scope_spec.glom(5)['cat'] == 1

    # test that Spec overrides the scope for its sub-tree
    assert glom(5, cat_scope_spec, scope={'cat': 2})['cat'] == 1

    # custom Mapping subclasses and explicit None are accepted
    for valid_scope in (
        OrderedDict([('cat', 3)]),
        ChainMap({'cat': 3}),
        MappingProxyType({'cat': 3}),
    ):
        assert Spec(S, scope=valid_scope).glom(5)['cat'] == 3
        assert glom(5, S, scope=valid_scope)['cat'] == 3
        assert Glommer(scope=valid_scope).glom(5, S)['cat'] == 3

    for empty_scope in (None, {}):
        assert repr(Spec('a', scope=empty_scope)) == "Spec('a')"
        assert Spec(T, scope=empty_scope).glom(5) == 5
        assert Spec(T).glom(5, scope=empty_scope) == 5
        assert glom(5, T, scope=empty_scope) == 5
        assert Glommer(scope=empty_scope).glom(5, T) == 5


@pytest.mark.parametrize('bad_scope', [
    T['c']['d'][1],
    T.a,
    'b',
    '',
    [],
    [('a', 1)],
    0,
    False,
    object(),
])
def test_invalid_scope_rejected(bad_scope):
    with pytest.raises(TypeError, match='expected scope to be a mapping'):
        Spec(T['a'][1]['b'], bad_scope)

    with pytest.raises(TypeError, match='expected scope to be a mapping'):
        Spec(T).glom({}, scope=bad_scope)

    with pytest.raises(TypeError, match='expected scope to be a mapping'):
        glom({}, T, scope=bad_scope)

    with pytest.raises(TypeError, match='expected scope to be a mapping'):
        glom({}, T, scope=bad_scope, default='fallback')

    with pytest.raises(TypeError, match='expected scope to be a mapping'):
        Glommer(scope=bad_scope)
