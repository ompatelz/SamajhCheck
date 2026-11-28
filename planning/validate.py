"""Executable specification checks. No speech/model/learner evaluation."""
import json
from pathlib import Path
from reference_engine import expected_answer, normalize_answer, route, summarize_independent

ROOT = Path(__file__).resolve().parent
bank = json.loads((ROOT / "content_bank.json").read_text(encoding="utf-8"))
fixtures = json.loads((ROOT / "learner_fixtures.json").read_text(encoding="utf-8"))
by_id = {item["id"]: item for item in bank}
groups = {}


def check(group, condition, message):
    if not condition:
        raise AssertionError(f"{group}: {message}")
    groups[group] = groups.get(group, 0) + 1


check("bank_structure", len(by_id) == len(bank) == 24, "unique 24 items")
for objective in ("U", "P", "W"):
    subset = [i for i in bank if i["objective_id"] == objective]
    check("bank_structure", len(subset) == 8, f"eight {objective} items")
    check("bank_structure", len([i for i in subset if i["stage"] == "transfer"]) >= 4, "fresh transfer capacity")
for item in bank:
    check("authored_answer_keys", expected_answer(item) == item["expected"], item["id"])
    check("bank_structure", bool(item["prompt_hi"] and item["prompt_en"] and item["visual_rule"]), "bilingual prompt and visual instructions")

# Independent cross-multiplication oracle across positive unit fractions.
for a in range(2, 31):
    for b in range(2, 31):
        item = {"kind": "compare_number", "left": f"1/{a}", "right": f"1/{b}"}
        oracle = "gt" if b > a else "lt" if b < a else "eq"
        check("unit_fraction_comparisons", expected_answer(item) == oracle, f"1/{a} vs 1/{b}")

# Whole-size scaling changes physical amounts, never the abstract ordering.
check("math_edge_cases", expected_answer(by_id["U01"]) == "gt", "abstract fraction order")
check("math_edge_cases", expected_answer(by_id["W01"]) == "lt", "physical amount reversal")
check("math_edge_cases", expected_answer(by_id["W02"]) == "eq", "different fractions same mass")
check("math_edge_cases", expected_answer(by_id["W06"]) == "need_sizes", "unknown whole is intellectually insufficient data")
check("math_edge_cases", expected_answer(by_id["P02"]) == "1/8", "unequal partition not piece counting")
check("math_edge_cases", expected_answer(by_id["P03"]) == "1/4", "unequal piece can be one quarter")
check("math_edge_cases", normalize_answer(by_id["P03"], "2/8") == "1/4", "equivalent answer accepted")
for left, right, result in [("2/3", "3/4", "lt"), ("3/4", "2/8", "gt"), ("0/1", "1/9", "lt")]:
    check("math_edge_cases", expected_answer({"kind": "compare_number", "left": left, "right": right}) == result, "no arbitrary-denominator shortcut")

invalid_items = [
    {"kind": "compare_number", "left": "1/0", "right": "1/2"},
    {"kind": "selected_fraction", "areas": [1,2], "selected": [0,0]},
    {"kind": "selected_fraction", "areas": [1,0], "selected": [0]},
    {"kind": "selected_fraction", "areas": [1,2], "selected": [4]},
    {"kind": "compare_quantity", "left": "1/2", "right": "1/3", "whole_left": -1, "whole_right": 10},
    {"kind": "compare_quantity", "left": "1/2", "right": "1/3", "whole_left": -1, "whole_right": None},
]
for item in invalid_items:
    try:
        expected_answer(item)
    except (ValueError, ZeroDivisionError):
        check("invalid_math_rejected", True, "invalid content rejected")
    else:
        check("invalid_math_rejected", False, repr(item))

for fixture in fixtures:
    event = fixture["annotation"]
    check("structured_routing_fixtures", route(by_id[event["item_id"]], event) == fixture["expected_route"], fixture["id"])


def row(item_id, event_id, **changes):
    return {"item_id": item_id, "event_id": event_id, "phase": "independent",
            "answer": by_id[item_id]["expected"], "confirmed": True,
            "reason_tag": "valid", "assisted": False, **changes}


good = [row("U07", "evt1"), row("U08", "evt2")]
receipt = summarize_independent(bank, "U", good)
check("evidence_policy", receipt["status"] == "independent_checks_passed" and receipt["correct"] == 2, "two clean unseen items")
mutations = [
    ("duplicate event", [good[0], row("U08", "evt1")]),
    ("duplicate item", [good[0], row("U07", "evt2")]),
    ("wrong objective", [good[0], row("W07", "evt2")]),
    ("assistance", [good[0], row("U08", "evt2", assisted=True)]),
    ("hint exposure", [good[0], row("U08", "evt2", hint_exposed=True)]),
    ("unconfirmed", [good[0], row("U08", "evt2", confirmed=False)]),
    ("one answer only", [good[0]]),
    ("none", []),
    ("three answers", good + [row("U04", "evt3")]),
    ("wrong phase", [good[0], row("U08", "evt2", phase="probe")]),
    ("initial item reused", [good[0], row("U01", "evt2")]),
]
for label, block in mutations:
    check("evidence_policy", summarize_independent(bank, "U", block)["status"] == "not_enough_independent_evidence", label)
check("evidence_policy", summarize_independent(bank, "U", good, seen_before=["U07"])["status"] == "not_enough_independent_evidence", "seen earlier")
wrong = [good[0], row("U08", "evt2", answer="lt", reason_tag="larger_denominator")]
check("evidence_policy", summarize_independent(bank, "U", wrong)["status"] == "more_practice_needed", "incorrect independent answer")
mixed = [good[0], row("U08", "evt2", reason_tag="larger_denominator")]
check("evidence_policy", summarize_independent(bank, "U", mixed)["status"] == "not_enough_independent_evidence", "inconsistent reasoning needs review rather than a failure label")
unknown = [good[0], row("U08", "evt2", reason_tag="unclear")]
check("evidence_policy", summarize_independent(bank, "U", unknown)["status"] == "not_enough_independent_evidence", "uncertainty is not mathematical failure")
check("evidence_policy", "mastery" not in receipt["status"] and "not established" in receipt["claim"], "no mastery inference")

result = {"status": "passed", "check_groups": groups, "total_assertions": sum(groups.values()),
          "content_items": len(bank), "synthetic_annotation_fixtures": len(fixtures),
          "scope": "Offline exact math, content structure, structured routing and evidence aggregation only.",
          "not_tested": ["live speech recognition", "LLM semantic interpretation", "full persistent session state machine", "browser UI", "real users", "educator review", "learning efficacy", "event eligibility"]}
(ROOT / "validation_results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, indent=2))
