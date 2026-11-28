"""Post-session, inspectable educational feedback.

This module must only be called when a session has ended. It does not interpret
speech, infer ability, or validate the pedagogical quality of a model's label.
"""
from copy import deepcopy
from fractions import Fraction

from engine import answer_key, assess, normalize_answer


def _calculation(item):
    """Return a concise English/Hindi explanation from mathematical item data."""
    key = answer_key(item)
    relation = {"lt": "<", "eq": "=", "gt": ">"}
    kind = item["kind"]
    if kind == "compare_number":
        left, right = item["left"], item["right"]
        comparison = f"{left} {relation[key]} {right}"
        if key == "eq":
            return (
                f"{comparison}. These fractions represent the same number.",
                f"{comparison}। ये भिन्न एक ही संख्या को दर्शाते हैं।",
            )
        # This objective's bank uses positive unit fractions. Avoid a shortcut
        # that would be mathematically wrong for arbitrary numerators.
        if Fraction(left).numerator == Fraction(right).numerator == 1:
            return (
                f"{comparison}. For the same whole, more equal shares make each share smaller. This comparison rule applies to positive unit fractions.",
                f"{comparison}। एक ही पूरी चीज़ को ज़्यादा बराबर हिस्सों में बाँटने पर हर हिस्सा छोटा होता है। यह नियम धनात्मक इकाई भिन्नों के लिए है।",
            )
        return (
            f"{comparison}. Compare the fraction values; a denominator alone is not enough when the numerators differ.",
            f"{comparison}। भिन्नों के मान की तुलना करो। अलग अंश होने पर केवल हर देखकर निर्णय नहीं कर सकते।",
        )
    if kind == "selected_fraction":
        selected = sum(item["areas"][i] for i in item["selected"])
        total = sum(item["areas"])
        unequal = len(set(item["areas"])) > 1
        en = f"Selected area / total area = {selected}/{total} = {key}. Count equal area units, rather than arbitrary pieces."
        hi = f"चुने हुए हिस्से का क्षेत्रफल / पूरे का क्षेत्रफल = {selected}/{total} = {key}। मनमाने टुकड़े नहीं, बराबर क्षेत्रफल की इकाइयाँ गिनो।"
        if unequal:
            en += " A piece in an uneven partition can still be one-quarter if its area is one-quarter of the total."
            hi += " असमान टुकड़ों में भी कोई हिस्सा एक-चौथाई हो सकता है, अगर उसका क्षेत्रफल पूरे का एक-चौथाई हो।"
        return en, hi
    if key == "need_sizes":
        return (
            "The whole roti masses are missing, so the portions' masses cannot be ordered from the fraction numbers alone. Ask for both whole masses. As numbers, 1/2 is still greater than 1/3.",
            "पूरी रोटियों का वज़न नहीं दिया है, इसलिए केवल भिन्नों से हिस्सों के वज़न की तुलना तय नहीं हो सकती। दोनों पूरी रोटियों का वज़न पूछो। संख्या के रूप में 1/2 फिर भी 1/3 से बड़ा है।",
        )
    a = Fraction(item["left"]) * item["whole_left"]
    b = Fraction(item["right"]) * item["whole_right"]
    return (
        f"Left portion: {item['left']} × {item['whole_left']} g = {a} g. Right portion: {item['right']} × {item['whole_right']} g = {b} g. Therefore {a} g {relation[key]} {b} g. Fraction-number order alone does not compare portions of different wholes.",
        f"बायाँ हिस्सा: {item['left']} × {item['whole_left']} ग्राम = {a} ग्राम। दायाँ हिस्सा: {item['right']} × {item['whole_right']} ग्राम = {b} ग्राम। इसलिए {a} ग्राम {relation[key]} {b} ग्राम। अलग पूरी चीज़ों के हिस्सों की तुलना के लिए केवल भिन्नों का क्रम काफ़ी नहीं है।",
    )


def _feedback(item, event):
    interpretation = dict(event.get("interpretation") or {})
    interpretation.setdefault("reason_tag", "unclear")
    if event.get("phase") in {"help", "repair"}:
        if event.get("phase") == "repair":
            return None, "help", (
                "This explanation was shown by the app. It records assistance received, not a learner answer or an independent result.",
                "यह समझाने वाला पाठ ऐप ने दिखाया था। यह मिली हुई मदद का रिकॉर्ड है, विद्यार्थी का जवाब या अपने आप किया गया प्रयास नहीं।",
            )
        return None, "help", (
            "Help was requested. This is an assisted learning moment, not an independent wrong answer.",
            "मदद माँगी गई थी। यह मदद के साथ सीखने का अवसर है, अपने आप दिया गया गलत जवाब नहीं।",
        )
    if not event.get("confirmed"):
        return None, "uncertain", (
            "This interpretation was not confirmed. Check what was heard before judging the mathematics.",
            "इस अर्थ की पुष्टि नहीं हुई थी। गणित पर निर्णय लेने से पहले जाँचो कि क्या सुना गया था।",
        )
    if interpretation.get("ambiguous") or interpretation.get("out_of_scope"):
        return None, "uncertain", (
            "We did not capture a clear mathematical answer. This is uncertainty, not evidence of a mathematical mistake.",
            "स्पष्ट गणितीय जवाब रिकॉर्ड नहीं हुआ। यह अनिश्चितता है, गणित की गलती का प्रमाण नहीं।",
        )
    try:
        correct = normalize_answer(item, interpretation.get("answer")) == answer_key(item)
    except (ValueError, TypeError, ZeroDivisionError):
        return None, "uncertain", (
            "The recorded answer could not be interpreted reliably. Review the transcript or try again later.",
            "रिकॉर्ड किए गए जवाब का अर्थ भरोसे से तय नहीं हुआ। लिखे हुए शब्द जाँचो या बाद में फिर कोशिश करो।",
        )
    verdict = assess(item, interpretation)
    explanation_en, explanation_hi = _calculation(item)
    if verdict == "correct":
        intro = (
            "Your answer matches the calculation and the recorded reasoning is consistent with it. ",
            "तुम्हारा जवाब गणना से मिलता है और रिकॉर्ड किया गया कारण उससे मेल खाता है। ",
        )
    elif verdict == "mixed" and correct:
        intro = (
            "Your chosen answer matches the calculation, but the recorded explanation needs another look. A correct choice alone does not establish the reasoning. ",
            "तुम्हारा चुना हुआ जवाब गणना से मिलता है, लेकिन रिकॉर्ड किए गए कारण को फिर देखना चाहिए। केवल सही विकल्प से कारण स्पष्ट नहीं होता। ",
        )
    elif verdict == "mixed":
        intro = (
            "The recorded choice and explanation do not agree. Check for a slip or interpretation error before treating this as a conceptual mistake. ",
            "रिकॉर्ड किया गया विकल्प और कारण मेल नहीं खाते। इसे समझ की गलती मानने से पहले छोटी चूक या सुनने-समझने की गलती जाँचो। ",
        )
    elif verdict == "incorrect":
        intro = (
            "The confirmed answer differs from the calculation, and the recorded reason suggests this rule is worth revisiting. ",
            "पुष्टि किया गया जवाब गणना से अलग है। रिकॉर्ड किए गए कारण के आधार पर इस नियम को फिर देखना उपयोगी होगा। ",
        )
    elif correct:
        intro = (
            "Your chosen answer matches the calculation, but we did not capture enough clear reasoning. This is not a failure judgement. ",
            "तुम्हारा चुना हुआ जवाब गणना से मिलता है, लेकिन पर्याप्त स्पष्ट कारण रिकॉर्ड नहीं हुआ। यह असफलता का निर्णय नहीं है। ",
        )
    else:
        intro = (
            "The recorded choice differs from the calculation, but the reasoning is unclear. Review the record before drawing a conclusion about understanding. ",
            "रिकॉर्ड किया गया विकल्प गणना से अलग है, लेकिन कारण स्पष्ट नहीं है। समझ के बारे में निर्णय लेने से पहले रिकॉर्ड जाँचो। ",
        )
    return correct, verdict, (intro[0] + explanation_en, intro[1] + explanation_hi)


def _next_activity(state, events):
    """Choose one actionable next step from the most relevant evidence."""
    independent = [e for e in events if e.get("phase") == "independent"]
    current_block = [e for e in independent if e.get("block") == state.get("block")]
    relevant = current_block or [e for e in events if e.get("phase") != "help"]
    unclear = any(e.get("verdict") in {"uncertain", "mixed"} for e in relevant)
    if not relevant or unclear:
        return (
            "First review the transcript and confirmed answer together. Then explain one fresh example in your own words or show it on a picture; ask for clarification if needed.",
            "पहले लिखे हुए शब्द और पुष्टि किया गया जवाब साथ में जाँचो। फिर एक नया उदाहरण अपने शब्दों में समझाओ या चित्र पर दिखाओ। ज़रूरत हो तो स्पष्टीकरण माँगो।",
        )
    obj = state.get("objective")
    if obj == "U":
        return (
            "Draw two equal-length strips for 1/4 and 1/7. Compare one equal share from each and explain why more equal divisions change the share size. Then try a fresh pair without the strips.",
            "1/4 और 1/7 के लिए बराबर लंबाई की दो पट्टियाँ बनाओ। दोनों का एक-एक बराबर हिस्सा तुलना करो और बताओ कि ज़्यादा हिस्सों से हर हिस्से का आकार कैसे बदलता है। फिर बिना पट्टियों के नई जोड़ी करो।",
        )
    if obj == "P":
        return (
            "On a fresh uneven partition, count selected unit-square area and total area before writing the fraction. Explain why counting arbitrary pieces alone can mislead.",
            "एक नए असमान बँटवारे में भिन्न लिखने से पहले चुने हुए इकाई वर्गों और पूरे क्षेत्रफल को गिनो। बताओ कि केवल मनमाने टुकड़े गिनना क्यों गुमराह कर सकता है।",
        )
    return (
        "Try a fresh pair of roti portions: write each whole mass, calculate each portion's mass, then compare. Also practise saying what information is missing when whole masses are not given.",
        "रोटी के हिस्सों की नई जोड़ी लो। हर पूरी रोटी का वज़न लिखो, हर हिस्से का वज़न निकालो, फिर तुलना करो। पूरी रोटियों का वज़न न दिया हो तो कौन-सी जानकारी चाहिए, यह भी बताओ।",
    )


def enrich_receipt(state, bank, base_receipt):
    """Add feedback only to an ended session, without mutating stored evidence.

    Integration: in app.public(), call this only in the ``phase == 'evidence'``
    branch, wrapping the existing engine.receipt(state, BANK) result. Never use
    this function for an active question or intermediate API response.
    """
    if state.get("phase") != "evidence":
        raise ValueError("Feedback and answer keys are available only after the session ends")
    result = deepcopy(base_receipt)
    by_id = {i["id"]: i for i in bank}
    enriched = []
    for original in result.get("events", []):
        event = deepcopy(original)
        item = by_id.get(event.get("item_id"))
        if item is None:
            event.update(prompt_en="Question unavailable", prompt_hi="सवाल उपलब्ध नहीं है",
                         expected_answer=None, answer_correct=None, verdict="uncertain",
                         feedback_en="This question is unavailable. Review the record rather than grading this event.",
                         feedback_hi="यह सवाल उपलब्ध नहीं है। इस प्रयास को अंक देने के बजाय रिकॉर्ड जाँचो।")
        else:
            correct, verdict, feedback = _feedback(item, event)
            event.update(prompt_en=item.get("prompt_en", ""), prompt_hi=item.get("prompt_hi", ""),
                         expected_answer=answer_key(item), answer_correct=correct, verdict=verdict,
                         feedback_en=feedback[0], feedback_hi=feedback[1])
        enriched.append(event)
    result["events"] = enriched
    result["next_activity"], result["next_activity_hi"] = _next_activity(state, enriched)
    result["feedback_limit_en"] = "Reason labels reflect the current interpreter and may be wrong. Review the quoted words. This record does not establish broader mastery or retention."
    result["feedback_limit_hi"] = "कारण के लेबल वर्तमान इंटरप्रेटर के हैं और गलत हो सकते हैं। रिकॉर्ड किए गए शब्द जाँचो। इससे व्यापक समझ या लंबे समय तक याद रहने का प्रमाण नहीं मिलता।"
    return result
