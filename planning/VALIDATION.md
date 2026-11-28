# Validation and evaluation contract

## What has and has not been validated

| Dimension | Current status | Evidence required next |
|---|---|---|
| Education theme fit | Supported by public event theme; Round 2 fit pending | Actual released brief and rubric |
| Competitive originality | General tutor/teach-back overlap established | Compare specific workflow against a strong prompted baseline |
| Mathematical bank | Executable exact-answer checks; see results file | Educator review of wording, grade fit and visuals |
| Evidence policy | Structured synthetic checks; see results file | API integration and browser tests |
| Hindi/Hinglish speech | Provider capability documented; not benchmarked here | Real recorded utterances on target devices |
| Semantic interpretation | Synthetic labels prepared; not model-tested | Human-reviewed held-out text/audio evaluation |
| User desirability | Hypothesis | Learner and tutor interviews/trials |
| Learning benefit | Unproven | Appropriate independent and delayed assessment study |
| Business viability | Hypothesis | Repeat use, changed teaching actions, payer interviews |

Published educational research informs the attempt-before-help and independent-check design. It does not validate SamajhCheck. Do not reuse vendors' retention percentages or imply evidence from other products transfers to this one.

## Improvements made during specification

1. Separated abstract fractions from physical amounts: whole size affects the latter.
2. Replaced an incorrect blanket statement about unequal partitions with exact area ratios.
3. Removed early correctness feedback within the independent block to reduce teaching during measurement.
4. Made unclear/no-answer/transcription correction distinct from mathematical error.
5. Replaced mastery scores with item-specific, inspectable evidence.
6. Required independent items to be unseen within session, unique, unassisted and explicitly confirmed.
7. Changed broad multilingual/offline claims to a declared, tested provider/device scope.
8. Added teacher review, strong-baseline comparison, spending limits and partial-completion behavior.
9. During reference checks, separated uncertain or internally inconsistent independent answers from demonstrated mathematical errors: they now produce insufficient evidence, not a failure label.

## Engineering evaluation

Run python validate.py. Its results cover exact answer keys, partition representation, comparison invariants, structured routing fixtures and independent-evidence policy. Each generated comparison is a mathematical check, not a learner or speech trial. Synthetic routing examples are not proof that a model can extract those annotations from language.

The package's learner fixtures are development cases. The case text is original and deliberately includes informal English, Romanized Hindi and Devanagari. The labels were authored for this prototype and need educator/native-speaker review. Do not describe them as expert gold labels.

## Live evaluation before release

Recruit 3–5 consenting adult usability testers and one mathematics educator. Adults can simulate the interaction and expose bugs; their results do not establish age-appropriate effectiveness. Use sanitized sample data. Recording for evaluation is optional, separately consented and purpose-limited.

Have the educator review all prompts, repair text, reason labels, next actions and visual representations. Ask testers to complete a task without developer intervention. Log exact failures and whether the final card matches their actual answers. Do not coach participants toward the desired demo outcome.

Build a held-out set of at least 30 utterances before final prompt tuning, balanced across correct/incorrect/ambiguous responses and the three objectives. Keep consented recordings separate from generated or typed fixtures. Split by speaker and question template where feasible; paraphrases from the same speaker are not independent subjects. Hold out a separate transfer-question set for learning measurement.

Report ASR task accuracy (fractions, comparative terms and negation), interpretation agreement with human labels, false mathematical-error rate on correct informal explanations, appropriate clarification, evidence-card fidelity, end-to-end completion, and latency p50/p95. With 30 samples, always give counts and do not imply population precision. Report all supported devices/provider/model versions.

Provisional engineering targets, not measured achievements: 100% exact mathematical and evidence-policy checks; zero unconfirmed/duplicate/assisted attempts counted as independent passes; at least 27/30 correctly handled held-out tasks, including appropriate clarification; and end-to-end completion without developer help for at least 4/5 usability testers. These thresholds do not establish efficacy and may be revised before evaluation, with the change documented.

Measure median and p95 post-recording feedback latency; provisional usability goals are <=5 s and <=10 s respectively on the declared test network. Missing targets triggers narrower responses/provider tuning or an honest limitation. Do not claim measured latency before actual calls. TTS playback duration should be reported separately from time to first useful feedback.

## Baseline comparison

Use the same content and language instructions with a strong general assistant prompted to ask for explanations, clarify, provide visual/text support and test fresh questions. Compare setup effort, task reliability, unnecessary clarification, mathematical correctness and quality of the final actionable record. Use comparable time limits. Do not handicap the baseline with a weak “explain fractions” prompt.

If the baseline matches everything and users do not value the structured evidence, reconsider positioning before adding features. A curated educational workflow can still be useful, but a hackathon entry needs concrete execution evidence.

## Learning-outcome pilot

A later pilot can compare short pre-checks, equal-time learning sessions and unseen independent post-checks, followed by a delayed retest when feasible. Counterbalance question versions; record prior knowledge and assistance. Prefer educator-blinded scoring and an appropriate comparison condition. A handful of improved post-checks show observations, not causal learning improvement. Plan any child study with the relevant educator/guardian arrangements before collecting data.

## Release blockers

Incorrect visuals or keys; English-grammar penalties; model hallucinated evidence quotes; hint leakage in independent mode; fake microphone/provider results; transcript corrections counted as conceptual errors; missing partial evidence; inability to delete retained sessions; and claims unsupported by actual results. Fix these before polishing the pitch.

## Manual adversarial checklist

Silence; background speech; “one eighth—not one sixth”; “I don't know”; correct Hindi reasoning with English technical terms; correct choice with wrong reasoning; wrong choice with sound reasoning; two contradictory claims; typed prompt injection; TTS echo; interrupted upload; 429/503; replayed event; stale tab; session-token mismatch; refresh mid-block; asked-for hint mid-block; ending after one item; and a known item being reused as transfer.
