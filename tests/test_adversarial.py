"""Conservative assessment regressions: uncertainty must beat a false pass.

These are authored development cases, not a held-out educational benchmark.
"""
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

import app as application
from engine import assess, interpret_guided, validate_interpretation


@pytest.mark.parametrize("text,selected", [
    ("One sixth isn't bigger. Fewer equal pieces make a bigger piece.", None),
    ("One sixth is bigger. One eighth is bigger too. Fewer equal pieces make a bigger piece.", None),
    ("One sixth is bigger because more equal pieces make a bigger piece.", "gt"),
    ("One sixth is bigger because I used a common denominator.", None),
    ("One eighth is bigger because eight is bigger.", "gt"),
])
def test_contradictory_or_unsupported_unit_reasoning_cannot_pass(text, selected):
    item = application.BY_ID["U01"]
    interpretation = interpret_guided(text, item, selected)
    assert assess(item, interpretation) != "correct", interpretation


def test_equal_parts_word_is_not_an_equality_answer():
    result = interpret_guided("Fewer equal pieces make each piece bigger.", application.BY_ID["U01"])
    assert result["answer"] is None or result.get("ambiguous"), result


def test_hindi_smaller_is_not_inferred_as_larger():
    result = interpret_guided("एक बटा छह छोटा है।", application.BY_ID["U01"])
    assert result["answer"] in {"lt", None} or result.get("ambiguous"), result


def test_right_smaller_means_left_larger():
    result = interpret_guided("The right is smaller because fewer equal pieces make a bigger piece.", application.BY_ID["U01"])
    assert result["answer"] == "gt", result


def test_final_self_correction_preserves_wrong_answer_instead_of_fixing_it():
    result = interpret_guided("One sixth—no, one eighth is bigger because eight is bigger.", application.BY_ID["U01"])
    assert result["answer"] == "lt", result
    assert assess(application.BY_ID["U01"], result) != "correct"


def test_negated_area_numbers_are_not_valid_reasoning():
    item = application.BY_ID["P02"]
    result = interpret_guided("The selected area is not 1 unit out of total 8.", item, "1/8")
    assert assess(item, result) != "correct", result


def test_negated_mass_numbers_are_not_valid_reasoning():
    item = application.BY_ID["W01"]
    result = interpret_guided("The portions are not 50 grams and not 100 grams.", item, "lt")
    assert assess(item, result) != "correct", result


def test_unknown_wholes_can_be_a_correct_substantive_answer():
    item = application.BY_ID["W06"]
    result = interpret_guided("We need the whole masses; they are not given.", item)
    assert result["answer"] == "need_sizes", result
    assert assess(item, result) == "correct", result


def test_model_cannot_upgrade_an_explicit_guess_to_supported_reasoning():
    item = application.BY_ID["U01"]
    text = "One sixth. I guessed."
    claimed = {"item_id": "U01", "answer": "gt", "reason_tag": "valid",
               "evidence_quote": "I guessed.", "ambiguous": False,
               "out_of_scope": False, "request_help": False}
    try:
        checked = validate_interpretation(claimed, text, item)
    except ValueError:
        return
    assert assess(item, checked) != "correct", checked


@pytest.fixture
def api(tmp_path, monkeypatch):
    monkeypatch.setattr(application, "DB", str(tmp_path / "adversarial.sqlite3"))
    for name in ("INTERPRETER_API_URL", "INTERPRETER_API_KEY", "INTERPRETER_MODEL", "SARVAM_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    application.LIMITS.clear()
    with TestClient(application.app) as client:
        yield client


def start(api):
    result = api.post("/api/sessions", json={"objective": "U", "language": "en"})
    assert result.status_code == 200
    state = result.json()
    return state, {"Authorization": "Bearer " + state["token"]}


def control(api, state, headers, action):
    result = api.post(f"/api/sessions/{state['id']}/{action}", headers=headers,
                      json={"revision": state["revision"]})
    assert result.status_code == 200, result.text
    return {"id": state["id"], "token": state["token"], **result.json()}


def test_repeated_help_stops_with_partial_evidence_instead_of_infinite_retry(api):
    state, headers = start(api)
    seen = set()
    for help_number in range(1, 4):
        if state["phase"] == "evidence":
            break
        seen.add(state["item"]["id"])
        state = control(api, state, headers, "help")
        if help_number == 3:
            # Two supported repair cycles are the product limit. A third request
            # must end safely, not expose a third repair/independent loop.
            assert state["phase"] == "evidence", state
            break
        assert state["phase"] == "repair"
        state = control(api, state, headers, "continue")
        if state["phase"] != "evidence":
            assert state["item"]["id"] not in seen
    assert state["phase"] == "evidence", state
    assert state["evidence"]["status"] != "independent_checks_passed"


def test_confirm_retry_after_state_changes_does_not_duplicate_answer(api):
    state, headers = start(api)
    draft = api.post(f"/api/sessions/{state['id']}/interpretations", headers=headers,
                     json={"text": "One sixth is bigger because fewer equal pieces make a bigger piece.",
                           "revision": state["revision"]}).json()
    payload = {"revision": state["revision"], "draft_id": draft["draft_id"], "event_id": uuid4().hex}
    first = api.post(f"/api/sessions/{state['id']}/answers", headers=headers, json=payload)
    assert first.status_code == 200
    state = {"id": state["id"], "token": state["token"], **first.json()}
    state = control(api, state, headers, "finish")
    retry = api.post(f"/api/sessions/{state['id']}/answers", headers=headers, json=payload)
    assert retry.status_code == 200
    assert len(retry.json()["evidence"]["events"]) == 1
    assert retry.json()["revision"] == state["revision"]


def test_final_record_preserves_typed_mode_and_exact_words(api):
    state, headers = start(api)
    text = "One sixth is bigger because fewer equal pieces make a bigger piece."
    draft = api.post(f"/api/sessions/{state['id']}/interpretations", headers=headers,
                     json={"text": text, "revision": 0, "input_mode": "typed"}).json()
    result = api.post(f"/api/sessions/{state['id']}/answers", headers=headers,
                      json={"revision": 0, "draft_id": draft["draft_id"], "event_id": uuid4().hex})
    state = {"id": state["id"], "token": state["token"], **result.json()}
    state = control(api, state, headers, "finish")
    event = state["evidence"]["events"][0]
    assert event["text"] == text
    assert event["input_mode"] == "typed"
    assert state["evidence"]["status"] != "independent_checks_passed"
