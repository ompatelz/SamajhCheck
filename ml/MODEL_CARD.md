# Experimental tutor-move classifier

## What was actually trained

A CPU word-TF-IDF + balanced multinomial logistic-regression classifier predicting the next observed teacher act from **the mathematics question and immediately preceding student text**. The four observed labels are `focus`, `generic`, `probing` and `telling`.

It was trained on author-published MathDial data at revision `acc3878459e0bd8c04ab840056572f0b8b1abe1f`, using 8,920 training examples and evaluated on 2,935 held-out test examples. Training took about 3.9 seconds in the installed CPU environment, excluding the earlier network download. The estimator used 15,000 unigram/bigram features, balanced class weights, C=1 and a 300-iteration cap; it converged in 71 iterations. No hyperparameter search or test-set-driven tuning was performed.

## Actual held-out results

| Model | Accuracy | Macro F1 |
|---|---:|---:|
| TF-IDF + balanced logistic regression | 28.72% | 0.2813 |
| Always predict the training-majority act (`focus`) | 39.01% | 0.1403 |

**The trained model loses to the majority baseline on overall accuracy.** It improves macro F1 by spreading predictions across minority classes, but this does not make it a reliable tutoring policy. The result is an honest first baseline and should remain outside the learning flow. No student-understanding, mathematical-grading or learning-improvement model has been trained.

Confusion matrix, rows=true and columns=predicted in order `[focus, generic, probing, telling]`:

| True / predicted | Focus | Generic | Probing | Telling |
|---|---:|---:|---:|---:|
| Focus | 283 | 345 | 308 | 209 |
| Generic | 66 | 172 | 67 | 85 |
| Probing | 239 | 206 | 257 | 148 |
| Telling | 102 | 216 | 101 | 131 |

Complete classification reports, class counts, provenance, preprocessing audit and versions are in `metrics.json`.

## Leakage controls

Teacher text and teacher-act labels are never included in the feature string. Correct solutions, student profiles, teacher-described confusion and eventual success annotations are also excluded. Only a question and the immediately preceding student message form the feature context. Initial teacher messages and consecutive teacher messages without a preceding student message are omitted.

Within each official split, exact normalized question+student contexts are deduplicated; conflicting-label contexts are removed rather than arbitrarily labelled. Training then excludes any context sharing a qid, normalized question or exact normalized context with the held-out official test set. This removed 3,005 otherwise retained training examples. The resulting qid, question-hash and context-hash overlaps are all zero. This is deliberately stricter than blindly using the original split.

Near-duplicate paraphrases, common topic overlap and pretraining contamination are not ruled out. The classifier is lexical; it can pick up dataset habits that do not transfer to a real classroom.

## Intended use and limitations

- Research CLI suggesting a possible teacher-move category; not integrated into SamajhCheck grading, state progression, feedback or speech interpretation.
- MathDial is English, with human teachers interacting with LLM-simulated students. It is not a real Hindi/Hinglish child dataset.
- Predicting an observed human act does not identify the optimal next teaching action or prove educational effectiveness.
- Probabilities are uncalibrated classifier outputs, not confidence in a learner's understanding or a validated safety signal.
- Needs a better problem-disjoint development split, richer preceding context and target-population review before any model selection or application experiment. Do not tune on the published held-out test results.

## Safe artifact format

`model/vectorizer.json` holds vocabulary/configuration. `model/weights.npz` holds numerical IDF/coefficients/intercepts and is loaded with `allow_pickle=False`. No pickle/joblib model is loaded. Fifty held-out contexts were checked to confirm the exported predictor selected the same class as the trained scikit-learn estimator.

See `ATTRIBUTION.md` for dataset credit and license. Raw data stays ignored under `ml/data/`.
