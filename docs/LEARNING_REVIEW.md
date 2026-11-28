# Learning-feedback review

Implemented in `feedback.py`, with tests in `tests/test_feedback.py`.

## Improvements

- Every final evidence event includes its original question, exact mathematical answer key, separate answer correctness, interpretation verdict and bilingual explanatory feedback.
- A correct numeric answer with unclear reasoning stays uncertain. A `valid` reason label never overrides an incorrect numeric answer; that case is mixed evidence requiring review.
- Ambiguous or unconfirmed transcripts receive no correctness label. Help remains an assisted learning event, not a wrong independent answer.
- App-shown repair explanations are marked as assistance, preserving the displayed text without presenting it as learner speech or a scored response.
- Exact area ratios accept equivalent fractions. Unequal pieces are not automatically excluded from being one-quarter.
- Physical-portion feedback calculates both masses, distinguishes abstract fraction order and asks for missing whole masses where necessary.
- The next activity responds first to uncertain/mixed evidence, then to the relevant concept, rather than issuing a generic revision instruction.
- The final receipt warns that reason labels reflect the current interpreter. It does not infer ability, English proficiency, complete understanding or retention.

## Integration

In `app.public`, import `enrich_receipt` from `feedback` and wrap the existing final-only `receipt(state, BANK)` call:

```python
enrich_receipt(state, BANK, receipt(state, BANK)) if state['phase']=='evidence' else None
```

The function rejects non-final phases to reduce accidental answer-key leakage. It deep-copies the receipt and does not mutate stored words, assistance flags, event history, exact correctness count or session status.

Frontend event additions: `prompt_en`, `prompt_hi`, `expected_answer`, `answer_correct` (true/false/null), `verdict`, `feedback_en`, `feedback_hi`. Receipt additions: `next_activity_hi`, `feedback_limit_en`, `feedback_limit_hi`. Existing fields remain unchanged.

## Boundaries

The explanations are original prototype copy, not educator-approved content. Native-speaker and mathematics-educator review remain pending. Tests establish mathematical and evidence-policy behavior, not valid speech interpretation or educational effectiveness. Do not expose this enrichment in an active independent block.
