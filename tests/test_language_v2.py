import pytest
from engine import interpret_guided, assess
from app import BY_ID


@pytest.mark.parametrize('text',[
    'I do not need help. One sixth is bigger because fewer equal pieces make a bigger piece.',
    'I solved without help. One sixth is bigger because fewer equal pieces make a bigger piece.',
    'मदद नहीं चाहिए। एक बटा छह बड़ा है क्योंकि कम हिस्से में हर हिस्सा बड़ा होता है।',
])
def test_declining_help_does_not_invalidate_independent_attempt(text):
    data=interpret_guided(text,BY_ID['U01'])
    assert not data['request_help']
    assert data['answer']=='gt'


def test_hindi_mistaken_denominator_gets_probe_not_valid_reason():
    data=interpret_guided('एक बटा आठ बड़ा है क्योंकि आठ बड़ा है।',BY_ID['U01'])
    assert data['answer']=='lt'
    assert data['reason_tag']=='larger_denominator'
    assert assess(BY_ID['U01'],data)=='incorrect'


@pytest.mark.parametrize('text',[
    'One sixth is bigger. One sixth is smaller.',
    'One sixth is bigger but one eighth is bigger too.',
])
def test_competing_unresolved_comparisons_remain_ambiguous(text):
    data=interpret_guided(text,BY_ID['U01'])
    assert data['ambiguous']
    assert assess(BY_ID['U01'],data)=='uncertain'


def test_tapped_answer_disagrees_with_spoken_answer():
    data=interpret_guided('One eighth is bigger because eight is bigger.',BY_ID['U01'],selected='gt')
    assert data['ambiguous']
    assert assess(BY_ID['U01'],data)=='uncertain'
