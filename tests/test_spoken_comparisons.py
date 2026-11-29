from language import interpret

UNIT = {"kind":"compare_unit","objective_id":"U","left":"1/6","right":"1/8"}
AREA = {"kind":"selected_fraction","objective_id":"P","areas":[1,1,2],"selected":[0]}

def test_spoken_comparison_checks_both_fractions():
    assert interpret("ek bata aath ek bata chhe se chota hai", UNIT)["answer"] == "gt"
    assert interpret("ek bata aath ek bata chhe se bada hai", UNIT)["answer"] == "lt"
    assert interpret("1/8 1/7 se bada hai", UNIT)["answer"] is None

def test_spoken_area_and_alternative_answers():
    assert interpret("one out of four", AREA)["answer"] == "1/4"
    assert interpret("one fourth or one half", AREA)["ambiguous"]
    assert interpret("one fourth because 1/2 is too much", AREA)["answer"] == "1/4"


def test_formatted_fraction_from_dictation():
    assert interpret("\u00bc", AREA)["answer"] == "1/4"
    assert interpret("1\u00bc", AREA)["answer"] is None
