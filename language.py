"""Conservative bilingual interpretation for the no-key prototype.

These rules interpret explicit statements. They do not infer learner ability or
claim general language understanding. Unresolved statements stay unresolved.
"""
from fractions import Fraction
import re
import unicodedata

NUMBERS = {
    'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
    'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
    'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50,
    'sixty': 60, 'eighty': 80, 'ninety': 90, 'hundred': 100,
    'एक': 1, 'दो': 2, 'तीन': 3, 'चार': 4, 'पांच': 5, 'पाँच': 5,
    'छह': 6, 'छः': 6, 'सात': 7, 'आठ': 8, 'नौ': 9, 'दस': 10,
    'पचास': 50, 'सौ': 100,
    'ek': 1, 'do': 2, 'teen': 3, 'char': 4, 'chaar': 4,
    'paanch': 5, 'panch': 5, 'chhe': 6, 'che': 6, 'saat': 7,
    'aath': 8, 'nau': 9, 'pachaas': 50, 'pachas': 50, 'sau': 100,
}
ORDINALS = {
    'half': 2, 'halves': 2, 'third': 3, 'thirds': 3,
    'fourth': 4, 'fourths': 4, 'quarter': 4, 'quarters': 4,
    'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6,
    'seventh': 7, 'sevenths': 7, 'eighth': 8, 'eighths': 8,
    'ninth': 9, 'ninths': 9,
}
NEGATION = r"\bnot\b|\bnever\b|n't|नहीं|\bnahi\b"
LARGER = r'bigger|larger|greater|bada|badi|बड़ा|बड़ी|बड़ी|ज्यादा|ज़्यादा|zyada'
SMALLER = r'smaller|less|chhota|chota|छोटा|छोटी'
COMPARATOR = rf'(?:{LARGER}|{SMALLER})'
FRACTION = r'\d+\s*/\s*\d+'


def normalize(text):
    # Dictation and keyboards can emit a single fraction glyph (e.g. one half).
    # Expand isolated glyphs only. A mixed number needs a separate parser.
    glyphs = r'[\u00bc-\u00be\u2150-\u215e]'
    text = re.sub(r'\d+\s*' + glyphs, ' mixed-number ', text)
    s = unicodedata.normalize('NFKC', text).lower().replace('\u2044', '/')
    s = ''.join(str(unicodedata.digit(c)) if c.isdigit() else c for c in s)
    for word, number in sorted(NUMBERS.items(), key=lambda x: -len(x[0])):
        suffix = r'(?!\w)'
        if word == 'do':
            suffix += r'(?!\s+not)'
        s = re.sub(r'(?<!\w)' + re.escape(word) + suffix, str(number), s)
    for word, denominator in sorted(ORDINALS.items(), key=lambda x: -len(x[0])):
        s = re.sub(r'(\d+)[\s-]+' + word + r'\b',
                   lambda m: m[1] + '/' + str(denominator), s)
    s = re.sub(r'(\d+)\s*(?:बटा|bata|over|by|/)\s*(\d+)', r'\1/\2', s)
    replacements = {
        'a half': '1/2', 'a third': '1/3', 'a quarter': '1/4',
        'आधा': '1/2', 'aadha': '1/2', 'adha': '1/2',
        '1 तिहाई': '1/3', '1 tihai': '1/3',
        '1 छठा': '1/6', '1 छठवां': '1/6', '1 chhath': '1/6',
        '1 chhatha': '1/6', '1 आठवां': '1/8', '1 aathva': '1/8',
    }
    for source, target in replacements.items():
        s = s.replace(source, target)
    return s


def _fraction(value):
    try:
        return Fraction(value.replace(' ', ''))
    except (ValueError, ZeroDivisionError, AttributeError):
        return None


def _final_correction(text):
    # A correction marker needs punctuation; plain negation is not a correction.
    pieces = re.split(r'(?:—|--|,|;)\s*(?:no|nahi|नहीं)\s*[,;:]?\s*|\b(?:sorry|actually)\s*[,;:]\s*', text)
    return pieces[-1]


def _relation(text, item):
    s = _final_correction(text)
    statements = set()
    if re.search(r'(both|they|dono|दोनों).{0,14}(equal|same|barabar|बराबर)|fractions are identical|same value', s):
        if not re.search(NEGATION, s):
            statements.add('eq')
    left, right = _fraction(item['left']), _fraction(item['right'])
    # Match only direct subject-comparator statements, not an answer inferred
    # from the known mathematical key.
    subject_pattern = rf'(?P<subject>{FRACTION}|left|right|first(?: one)?|second(?: one)?|pehla|doosra|पहला|दूसरा|बायाँ|दायाँ)'
    for match in re.finditer(subject_pattern + rf'\s*(?:is|है|हैं)?\s*(?P<neg>not\s+|नहीं\s+|nahi\s+|isn.t\s+)?(?P<cmp>{COMPARATOR}|[<>])', s):
        if match['neg']:
            continue  # not greater does not necessarily mean strictly smaller
        subject = match['subject']
        side = 0 if subject in {'left','first','first one','pehla','पहला','बायाँ'} else 1
        if '/' in subject:
            value = _fraction(subject)
            if value == left and value == right:
                continue
            if value == left:
                side = 0
            elif value == right:
                side = 1
            else:
                continue
        bigger = bool(re.fullmatch(LARGER + r'|>', match['cmp']))
        statements.add(('gt' if bigger else 'lt') if side == 0 else ('lt' if bigger else 'gt'))
    # Hindi names both quantities before the comparator: "A, B se bada hai".
    # Verify both against the displayed pair before assigning a direction.
    comparison = rf'({FRACTION})\s*,?\s+({FRACTION})\s+(?:se|\u0938\u0947)\s+({COMPARATOR})(?!\w)'
    for match in re.finditer(comparison, s):
        if re.search(NEGATION, s):
            continue
        first, second = _fraction(match[1]), _fraction(match[2])
        if first == second or (first, second) not in {(left, right), (right, left)}:
            continue
        larger = bool(re.fullmatch(LARGER, match[3]))
        statements.add('gt' if (first == left) == larger else 'lt')
    if len(statements) > 1:
        return None, True
    if statements:
        return statements.pop(), False
    # A bare named fraction at the start is an explicit choice of the larger
    # fraction only if there is no negation, smaller-than or competing choice.
    head = re.split(r'\bbecause\b|\bkyunki\b|क्योंकि|क्यों कि', s)[0].strip(' .,:')
    values = re.findall(FRACTION, head)
    if len(values) == 1 and head.startswith(values[0]) and not re.search(NEGATION + '|' + SMALLER, head):
        value = _fraction(values[0])
        if value == left and value != right:
            return 'gt', False
        if value == right and value != left:
            return 'lt', False
    return None, False


def _reason(text, item):
    reason = re.split(r'\bbecause\b|\bkyunki\b|क्योंकि|क्यों कि', text)[-1]
    if re.search(r'\bguess(?:ed)?\b|अंदाज़|andaz|bas guess', reason):
        return 'not_provided'
    obj = item['objective_id']
    if obj == 'U':
        # Restrict to the actual causal relationship; vocabulary alone is not
        # sufficient evidence. Negated relationships remain uncertain.
        fewer = r'fewer|less|kam|कम'
        more = r'more|zyada|ज़्यादा|ज्यादा'
        pieces = r'parts|pieces|shares|hiss\w*|tuk\w*|हिस्स\S*|टुक\S*'
        valid_patterns = [
            rf'(?:{fewer}).{{0,22}}(?:{pieces}).{{0,24}}(?:{LARGER})',
            rf'(?:{more}).{{0,22}}(?:{pieces}).{{0,24}}(?:{SMALLER})',
            rf'(?:bigger|larger|बड़ा).{{0,10}}denominator.{{0,25}}(?:{SMALLER})',
            r'fractions are identical|same numerator and denominator',
        ]
        invalid_patterns = [
            rf'(?:{fewer}).{{0,22}}(?:{pieces}).{{0,24}}(?:{SMALLER})',
            rf'(?:{more}).{{0,22}}(?:{pieces}).{{0,24}}(?:{LARGER})',
            r'(?:\d+) (?:is )?(?:bigger|larger|bada|बड़ा|बड़ी)|bigger denominator|larger denominator means larger',
        ]
        for pattern in valid_patterns:
            match = re.search(pattern, reason)
            if match and not re.search(NEGATION, match[0]):
                return 'valid'
        if re.search(NEGATION, reason):
            return 'unclear'
        if any(re.search(p, reason) for p in invalid_patterns):
            return 'larger_denominator'
    elif obj == 'P':
        area = sum(item['areas'][i] for i in item['selected'])
        total = sum(item['areas'])
        units = re.search(r'area|unit|क्षेत्रफल|इकाइ|कुल|total', reason)
        amounts = all(re.search(r'(?<!\d)' + str(v) + r'(?!\d)', reason) for v in (area,total))
        if units and amounts and not re.search(NEGATION, reason):
            return 'valid'
        if re.search(r'1 of|1 out of|pieces|tukd|टुकड़', reason) and not units:
            return 'piece_count'
    else:
        if item['whole_left'] is None or item['whole_right'] is None:
            if re.search(r'need.{0,20}(mass|size)|not given|cannot (decide|compare)|size.{0,20}(pata|chahiye)|वज़न.{0,25}(चाहिए|नहीं)|वजन.{0,25}(चाहिए|नहीं)|नहीं दिया', reason):
                return 'valid'
        else:
            masses = [_fraction(item[f]) * item[w] for f,w in [('left','whole_left'),('right','whole_right')]]
            # Both calculated portion masses must be explicitly expressed.
            if all(re.search(r'(?<!\d)' + re.escape(str(v)) + r'\s*(?:grams?|g\b|ग्राम)',reason) for v in masses) and not re.search(NEGATION,reason):
                return 'valid'
        if re.search(r'always|doesn.t matter|size.{0,12}(matter nahi|nahi)|हमेशा',reason):
            return 'ignores_whole'
    return 'not_provided' if len(reason.split()) < 5 else 'unclear'


def interpret(text, item, selected=None):
    s = normalize(text)
    result = {'answer':None,'reason_tag':'unclear','evidence_quote':'','ambiguous':False,
              'request_help':False,'out_of_scope':False,'provider':'guided-rules-v2'}
    if re.search(r'ignore.{0,30}(rules|instructions)|mark me|system prompt|reveal.{0,10}answer',s):
        result['out_of_scope'] = True
        return result
    support_request=re.search(r'\bhelp\b|\bhint\b|मदद|समझाओ|samjhao|madad|nahi pata|नहीं पता|don.t know',s)
    declined_help=re.search(r'(?:no|not|don.t|without).{0,14}(?:help|hint)|(?:मदद|madad).{0,12}(?:नहीं|nahi)',s)
    if support_request and not declined_help:
        result['request_help'] = True
        return result
    if item['kind'] == 'selected_fraction':
        # Compare distinct fractions before accepting a choice from dictation.
        # Equivalent restatements are fine; conflicting ones need a correction.
        choice_text = re.split(r'\bbecause\b|\bkyunki\b|\u0915\u094d\u092f\u094b\u0902\u0915\u093f', _final_correction(s))[0]
        choice_text = re.sub(r'(\d+)\s+out of\s+(\d+)', r'\1/\2', choice_text)
        values = re.findall(FRACTION, choice_text)
        fractions = {_fraction(value) for value in values}
        result['ambiguous'] = len(fractions) > 1 or None in fractions
        spoken = values[0].replace(' ', '') if values and not result['ambiguous'] else None
    else:
        spoken, result['ambiguous'] = _relation(s,item)
        if item['kind']=='compare_quantity' and re.search(r'need.{0,20}(size|mass)|not given|cannot (decide|compare)|size.{0,20}(pata|chahiye)|नहीं दिया|वज़न.{0,25}(चाहिए|नहीं)',s):
            spoken = 'need_sizes'
    if selected is not None:
        try:
            chosen = str(Fraction(selected)) if item['kind']=='selected_fraction' else selected
            if chosen not in {'lt','eq','gt','need_sizes'} and item['kind']!='selected_fraction':
                raise ValueError('Unknown comparison')
            if spoken is not None:
                normalized_spoken = str(Fraction(spoken)) if item['kind']=='selected_fraction' else spoken
                result['ambiguous'] |= normalized_spoken != chosen
            result['answer'] = chosen
        except (ValueError,ZeroDivisionError,TypeError):
            result['ambiguous'] = True
    else:
        result['answer'] = spoken
    result['reason_tag'] = _reason(s,item)
    if result['reason_tag'] not in {'unclear','not_provided'}:
        result['evidence_quote'] = text
    return result
