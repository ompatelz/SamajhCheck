# Adversarial review: SamajhCheck

28 November 2026. This review covers authored development regressions, not an independent educational benchmark or live speech evaluation.

## Final integrated result

After V2 fixes and the two-repair-cap policy update: **16/16 adversarial regressions pass**. The complete integrated pytest suite also passes: **77 tests**. Both commands were run against the shared final source. No known failing regression remains in this review; the live-speech, model-provider and educational validation limits below still apply.

## Priorities

The highest-impact failures are false claims that a learner gave sound reasoning. A conservative “unclear, please explain” is preferable to a false independent pass. Exact arithmetic alone cannot establish that natural-language interpretation is correct.

## Findings from the first adversarial run

`python -m pytest tests/test_adversarial.py -q` initially ran 15 cases: 8 passed and 7 failed against the original guided interpreter. One additional model-boundary regression was then added. The V2 parser and explicit-guess validation fixed those failures. The help-loop test now enforces the product's two-repair cap: a third help request ends immediately with partial evidence rather than presenting a third repair. Final integrated status is recorded below.

| Severity | Case | Observed original behavior | Required behavior |
|---|---|---|---|
| High | “One sixth isn't bigger. Fewer equal pieces make a bigger piece.” | Accepted as correct with valid reasoning | Preserve negation/contradiction and ask for clarification |
| High | “One sixth is bigger because I used a common denominator.” | A method keyword alone earned valid reasoning | Require actual mathematical evidence or remain unclear |
| High | Selected area “is not 1 unit out of total 8,” while selecting 1/8 | Matching expected numerals bypassed negation | Do not validate a negated area statement |
| High | Portions “are not 50 grams and not 100 grams,” while selecting the correct comparison | Presence of expected numbers earned valid reasoning | Negated calculations must not substantiate correctness |
| Medium | “Fewer equal pieces make each piece bigger,” without a comparison choice | The word “equal” became an equality answer | Distinguish equal parts from equal fraction values |
| Medium | “एक बटा छह छोटा है।” | Inferred the mentioned fraction was larger | Respect छोटा, or ask when uncertain |
| Medium | “The right is smaller...” | Parsed as equality | Right smaller means left larger |

The additional model-boundary test ensures a model cannot claim valid reasoning while its exact evidence quote is merely “I guessed.” A literal quote check is necessary but insufficient for that explicit case.

## Behaviors already passing

- A wrong final self-correction is retained as the learner's answer, rather than silently corrected to the mathematical key.
- Unsupported “more pieces means bigger” reasoning does not earn a correct judgment.
- An explicit button choice conflicting with spoken wrong reasoning does not earn a correct judgment in the existing tested case.
- A physical-quantity question with unknown whole masses accepts a substantive “we need the masses” answer.
- Repeated help requests terminate with partial evidence rather than an infinite independent retry loop.
- Replaying an already committed answer after finishing does not duplicate events or bump revision.
- A typed answer's exact text and input mode remain typed in the final record. Typed automation must never be described as successful speech recognition.

## Release checks beyond this test file

1. **Real speech remains unverified.** Run genuine Hindi/Hinglish utterances on the target Chrome/Edge device. Separate recognition mistakes from interpreter mistakes. Do not call microphone-button automation a voice benchmark.
2. **Model integration needs a real-provider trial.** Schema validation and literal quotes protect the boundary, but reasoning judgments can still be wrong. Test unknown, negated and contradictory statements, not just a rehearsed happy path.
3. **Independent evidence must remain independent.** No keys, grades or corrective hints before both items finish. If help is requested, disclose it and use fresh items for a later independent block. A final receipt may show explanatory feedback after the block ends.
4. **Deployment should not expose unbounded paid endpoints.** Current provider keys are optional. Before a public deployment with real keys, enforce appropriate access, quotas/spending caps and persistent-storage assumptions. A local prototype's per-process rate limit is not a production school-service design.
5. **Keep claims proportional.** Engineering tests are not learner trials; a small two-item pass is not general mastery; adult usability trials are not evidence of schoolchild learning effectiveness. Educator/native-speaker review is pending.
6. **Check the full signed-in submission rules.** The supplied dashboard lists public GitHub, an up-to-three-minute public/unlisted YouTube demo, pitch PDF and optional live link. The complete rubric, provider/reuse/build rules and cutoff timezone still need verification. Do not guess judge identities or present a workshop speaker as a judge without evidence.

## How to use this review

Keep these cases as development regressions after fixing them. Create an educator-reviewed held-out set before further prompt tuning. Record version, sample counts and test conditions; do not describe this authored set as external validation. Run the integrated suite and UI flows after changes to the parser or evidence contract.

Subsequent root integration added seven language regressions; the full suite now passes 84 tests. The 16 adversarial cases remain part of that total.
