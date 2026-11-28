"""Offline reference policies, not a complete application or language model."""
from fractions import Fraction

RELATIONS = {"lt", "eq", "gt", "need_sizes"}
REASONS = {"valid", "larger_denominator", "piece_count", "ignores_whole", "unclear", "not_provided"}


def fraction(value):
    if not isinstance(value, str) or len(value) > 30:
        raise ValueError("fraction must be a short string")
    result = Fraction(value)
    if result < 0:
        raise ValueError("this module supports nonnegative fractions only")
    return result


def compare(left, right):
    return "lt" if left < right else "gt" if left > right else "eq"


def expected_answer(item):
    kind = item["kind"]
    if kind == "compare_number":
        return compare(fraction(item["left"]), fraction(item["right"]))
    if kind == "compare_quantity":
        left, right = fraction(item["left"]), fraction(item["right"])
        a, b = item["whole_left"], item["whole_right"]
        if any(v is not None and (type(v) is not int or v <= 0) for v in (a, b)):
            raise ValueError("provided whole sizes must be positive integer grams")
        if a is None or b is None:
            return "need_sizes"
        return compare(left * a, right * b)
    if kind == "selected_fraction":
        parts, selected = item["areas"], item["selected"]
        if not parts or any(type(a) is not int or a <= 0 for a in parts):
            raise ValueError("areas must be positive integers")
        if len(set(selected)) != len(selected):
            raise ValueError("duplicate selected areas")
        if any(type(i) is not int or not 0 <= i < len(parts) for i in selected):
            raise ValueError("invalid selected area")
        return str(Fraction(sum(parts[i] for i in selected), sum(parts)))
    raise ValueError("unknown item kind")


def normalize_answer(item, value):
    if item["kind"] == "selected_fraction":
        return str(fraction(value))
    if value not in RELATIONS:
        raise ValueError("unknown relation")
    return value


def route(item, event):
    """Policy applied AFTER interpretation; no natural-language parsing here."""
    independent = event.get("phase") == "independent"
    if event.get("out_of_scope"):
        return "record_uncertain" if independent else "redirect"
    if event.get("item_id") != item["id"] or not event.get("confirmed"):
        return "clarify"
    if event.get("ambiguous"):
        return "clarify"
    if event.get("request_help"):
        return "support_and_mark_assisted"
    reason = event.get("reason_tag")
    if reason not in REASONS:
        return "clarify"
    try:
        answer = normalize_answer(item, event.get("answer"))
    except (ValueError, TypeError, ZeroDivisionError):
        return "clarify"
    correct = answer == expected_answer(item)
    if independent:
        # No feedback/repair in this block; these are internal-only results.
        if reason in {"unclear", "not_provided"}:
            return "record_uncertain"
        if correct and reason == "valid":
            return "record_correct"
        if correct or reason == "valid":
            return "record_mixed_evidence"
        return "record_incorrect"
    if reason in {"unclear", "not_provided"} or (not correct and reason == "valid"):
        return "clarify"
    return "start_independent" if correct and reason == "valid" else "probe"


def summarize_independent(bank, objective, block, seen_before=()):
    """Summarize exactly one independent block; no ability/mastery inference."""
    by_id = {item["id"]: item for item in bank}
    ids, events = set(), set()
    invalid, correct, uncertain = [], 0, 0
    for row in block:
        item_id, event_id = row.get("item_id"), row.get("event_id")
        item = by_id.get(item_id)
        reasons = []
        if not event_id or event_id in events:
            reasons.append("duplicate_or_missing_event")
        if item_id in ids or item_id in seen_before:
            reasons.append("not_unseen_unique_item")
        if not item or item["objective_id"] != objective or item["stage"] != "transfer":
            reasons.append("wrong_item_or_objective")
        if row.get("assisted") or row.get("hint_exposed"):
            reasons.append("assisted")
        if row.get("phase") != "independent":
            reasons.append("wrong_phase")
        if not row.get("confirmed"):
            reasons.append("unconfirmed")
        ids.add(item_id)
        events.add(event_id)
        if reasons:
            invalid.extend(reasons)
            continue
        outcome = route(item, row)
        if outcome == "record_correct":
            correct += 1
        elif outcome in {"record_uncertain", "record_mixed_evidence", "clarify"}:
            uncertain += 1
    count = len(block)
    if count != 2 or invalid or uncertain:
        status = "not_enough_independent_evidence"
    elif correct == 2:
        status = "independent_checks_passed"
    else:
        status = "more_practice_needed"
    return {"objective_id": objective, "status": status, "correct": correct,
            "attempted": count, "uncertain": uncertain, "invalid_reasons": sorted(set(invalid)),
            "claim": "Results on these items today; retention and broader mastery not established."}
