"""Post-session feedback is independently checkable and never leaks mid-block."""
from copy import deepcopy
import json
from pathlib import Path

import pytest

from feedback import enrich_receipt

BANK=json.loads((Path(__file__).resolve().parents[1]/'planning/content_bank.json').read_text(encoding='utf-8'))


def event(item_id, answer=None, reason='valid', **updates):
    e={'item_id':item_id,'phase':'independent','block':1,'text':'My original words.',
       'confirmed':True,'assisted':False,
       'interpretation':{'answer':answer,'reason_tag':reason,'evidence_quote':'My original words.'}}
    e.update(updates)
    return e


def enrich(events,objective='U'):
    state={'phase':'evidence','objective':objective,'block':1,'events':events}
    base={'events':events,'status':'not_enough_independent_evidence','correct':0}
    return enrich_receipt(state,BANK,base)


def test_correct_unit_fraction_with_explanation():
    r=enrich([event('U01','gt')])['events'][0]
    assert r['answer_correct'] is True and r['verdict']=='correct'
    assert r['expected_answer']=='gt'
    assert '1/6 > 1/8' in r['feedback_en']
    assert 'positive unit fractions' in r['feedback_en']
    assert r['prompt_hi'] and r['feedback_hi']


def test_valid_reason_label_does_not_override_wrong_numeric_answer():
    r=enrich([event('U01','lt')])['events'][0]
    assert r['answer_correct'] is False and r['verdict']=='mixed'
    assert 'slip or interpretation error' in r['feedback_en']


def test_correct_choice_with_wrong_reason_remains_mixed():
    r=enrich([event('U01','gt','larger_denominator')])['events'][0]
    assert r['answer_correct'] is True and r['verdict']=='mixed'
    assert 'correct choice alone' in r['feedback_en']


def test_confirmed_mistaken_rule_is_not_a_mastery_diagnosis():
    r=enrich([event('U01','lt','larger_denominator')])['events'][0]
    assert r['answer_correct'] is False and r['verdict']=='incorrect'
    assert 'worth revisiting' in r['feedback_en']


def test_correct_choice_without_reason_is_uncertain():
    r=enrich([event('U01','gt','not_provided')])['events'][0]
    assert r['answer_correct'] is True and r['verdict']=='uncertain'
    assert 'not a failure judgement' in r['feedback_en']


def test_ambiguous_transcription_is_not_an_error():
    e=event('U01','lt');e['interpretation']['ambiguous']=True
    r=enrich([e])['events'][0]
    assert r['answer_correct'] is None and r['verdict']=='uncertain'
    assert 'not evidence of a mathematical mistake' in r['feedback_en']


def test_help_is_not_an_independent_error():
    r=enrich([event('U01',None,phase='help',assisted=True)])['events'][0]
    assert r['answer_correct'] is None and r['verdict']=='help'
    assert 'assisted learning moment' in r['feedback_en']


def test_app_repair_copy_is_assistance_not_learner_speech():
    e=event('U03',None,phase='repair',assisted=True,confirmed=False,input_mode='app')
    e['text']='This is the actual explanation that the app displayed.'
    e['interpretation']={}
    r=enrich([e])['events'][0]
    assert r['answer_correct'] is None and r['verdict']=='help'
    assert r['text']==e['text']
    assert 'shown by the app' in r['feedback_en']


def test_equivalent_area_answer_is_accepted():
    r=enrich([event('P03','2/8')],'P')['events'][0]
    assert r['answer_correct'] is True
    assert '2/8 = 1/4' in r['feedback_en']
    assert 'uneven partition can still be one-quarter' in r['feedback_en']


def test_unequal_piece_count_is_not_area_fraction():
    r=enrich([event('P02','1/4','piece_count')],'P')['events'][0]
    assert r['answer_correct'] is False
    assert '1/8 = 1/8' in r['feedback_en']
    assert 'equal area units' in r['feedback_en']


def test_whole_mass_calculation_uses_physical_portions():
    r=enrich([event('W01','lt')],'W')['events'][0]
    assert r['answer_correct'] is True
    assert '50 g < 100 g' in r['feedback_en']
    assert 'Fraction-number order alone' in r['feedback_en']


def test_missing_wholes_is_a_substantive_correct_answer():
    r=enrich([event('W06','need_sizes')],'W')['events'][0]
    assert r['answer_correct'] is True and r['verdict']=='correct'
    assert 'whole roti masses are missing' in r['feedback_en']
    assert 'As numbers, 1/2 is still greater than 1/3' in r['feedback_en']


def test_unconfirmed_response_has_no_correctness_claim():
    r=enrich([event('U01','gt',confirmed=False)])['events'][0]
    assert r['answer_correct'] is None


def test_no_mutation_of_original_state_receipt_or_quotes():
    events=[event('U01','gt')]
    state={'phase':'evidence','objective':'U','block':1,'events':events}
    base={'events':events,'correct':1,'status':'keep-this-exact-status'}
    before=deepcopy((state,base,BANK))
    result=enrich_receipt(state,BANK,base)
    assert (state,base,BANK)==before
    assert result['events'][0]['text']=='My original words.'
    assert result['correct']==1 and result['status']=='keep-this-exact-status'


@pytest.mark.parametrize('phase',['initial','probe','repair','independent'])
def test_never_reveal_feedback_or_keys_in_active_session(phase):
    with pytest.raises(ValueError):
        enrich_receipt({'phase':phase,'objective':'U'},BANK,{'events':[event('U01','gt')]})


def test_uncertain_record_recommends_review_before_more_practice():
    r=enrich([event('U01',None,'unclear')])
    assert 'review the transcript' in r['next_activity']
    assert r['next_activity_hi']


@pytest.mark.parametrize('objective,item,answer',[('U','U01','gt'),('P','P03','1/4'),('W','W06','need_sizes')])
def test_next_activity_relevant_to_topic(objective,item,answer):
    r=enrich([event(item,answer)],objective)
    assert {'U':'equal-length strips','P':'selected unit-square','W':'whole mass'}[objective] in r['next_activity']


def test_unknown_item_is_an_ungraded_record():
    r=enrich([event('missing','gt')])['events'][0]
    assert r['expected_answer'] is None and r['answer_correct'] is None
    assert r['verdict']=='uncertain'
