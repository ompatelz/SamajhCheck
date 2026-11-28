"""Exact math, conservative language interpretation and evidence aggregation."""
from fractions import Fraction
import re
import unicodedata

REASONS = {'valid','larger_denominator','piece_count','ignores_whole','unclear','not_provided'}


def fraction(value):
    if not isinstance(value, str) or len(value) > 24:
        raise ValueError('Invalid fraction')
    f = Fraction(value)
    if f < 0 or f > 100:
        raise ValueError('Outside the supported range')
    return f


def compare(a, b):
    return 'gt' if a > b else 'lt' if a < b else 'eq'


def answer_key(item):
    kind = item['kind']
    if kind == 'compare_number':
        return compare(fraction(item['left']), fraction(item['right']))
    if kind == 'compare_quantity':
        sizes = [item['whole_left'], item['whole_right']]
        if any(s is not None and (type(s) is not int or s <= 0) for s in sizes):
            raise ValueError('Invalid whole size')
        if None in sizes:
            return 'need_sizes'
        return compare(fraction(item['left'])*sizes[0], fraction(item['right'])*sizes[1])
    if kind == 'selected_fraction':
        areas, selected = item['areas'], item['selected']
        if not areas or any(type(x) is not int or x <= 0 for x in areas):
            raise ValueError('Invalid areas')
        if len(set(selected)) != len(selected) or any(type(i) is not int or i < 0 or i >= len(areas) for i in selected):
            raise ValueError('Invalid selection')
        return str(Fraction(sum(areas[i] for i in selected),sum(areas)))
    raise ValueError('Unknown question')


def normalize_answer(item, value):
    if item['kind'] == 'selected_fraction':
        return str(fraction(value))
    if value not in {'lt','eq','gt','need_sizes'}:
        raise ValueError('Choose or explain a comparison')
    return value


def normalized_text(text):
    from language import normalize
    return normalize(text)


def interpret_guided(text, item, selected=None):
    from language import interpret
    return interpret(text, item, selected)


def validate_interpretation(data, text, item):
    if not isinstance(data,dict) or data.get('reason_tag') not in REASONS:
        raise ValueError('Interpreter returned an unsupported result')
    if data.get('item_id',item['id'])!=item['id']:
        raise ValueError('Wrong item in interpretation')
    quote=data.get('evidence_quote','')
    if not isinstance(quote,str) or (quote and quote not in text):
        raise ValueError('Evidence was not spoken by the learner')
    if data['reason_tag']=='valid' and not quote.strip():
        raise ValueError('Valid reasoning needs an actual evidence quote')
    if data['reason_tag']=='valid' and re.fullmatch(r"(?:i\s+)?(?:just\s+)?(?:guess(?:ed)?|don.t know|not sure|पता नहीं|बस अंदाज़ा)[.!\s]*",quote.strip(),re.I):
        raise ValueError('An explicit guess is not evidence of reasoning')
    if data.get('answer') is not None:
        data['answer']=normalize_answer(item,data['answer'])
    for flag in ['ambiguous','request_help','out_of_scope']:
        if type(data.get(flag,False)) is not bool:raise ValueError('Invalid interpreter flag')
    return data


def assess(item, interpretation):
    if interpretation.get('ambiguous') or interpretation.get('out_of_scope') or interpretation.get('answer') is None:
        return 'uncertain'
    try:correct=normalize_answer(item,interpretation['answer'])==answer_key(item)
    except (ValueError,ZeroDivisionError):return 'uncertain'
    reason=interpretation['reason_tag']
    if reason in {'unclear','not_provided'}:return 'uncertain'
    if correct and reason=='valid':return 'correct'
    if correct or reason=='valid':return 'mixed'
    return 'incorrect'


def receipt(state,bank):
    by_id={i['id']:i for i in bank}
    events=state['events']
    block=[e for e in events if e.get('block')==state['block'] and e['phase']=='independent']
    seen=set();good=0;invalid=False;uncertain=False
    for e in block:
        eligible=not (e['item_id'] in seen or e['assisted'] or not e['confirmed'] or e['item_id'] in state['seen_before_block'])
        if not eligible:
            invalid=True
        seen.add(e['item_id'])
        verdict=assess(by_id[e['item_id']],e['interpretation'])
        good+=eligible and verdict=='correct'
        uncertain|=verdict in {'uncertain','mixed'}
    status='not_enough_independent_evidence'
    if len(block)==2 and not invalid and not uncertain:
        status='independent_checks_passed' if good==2 else 'more_practice_needed'
    return {'status':status,'correct':good,'attempted':len(block),'objective_id':state['objective'],
            'events':events,'assistance_count':state['assistance_count'],
            'next_activity':{'U':'Compare 1/4 and 1/7 using equal-length strips. Explain why the size of each share changes.',
                             'P':'Use unit squares to compare selected area with total area. Counting uneven pieces alone is not enough.',
                             'W':'Calculate both portion masses before comparing. If whole masses are missing, explain what you need.'}[state['objective']],
            'limitation':'These results describe this session only. Retention, broader understanding and learning benefit have not been established.'}
