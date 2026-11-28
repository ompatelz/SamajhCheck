# Reproduce the first advisory training run

This is optional research tooling. The normal SamajhCheck app does not import it or use it to grade learners.

```powershell
python -m pip install -r requirements-ml.txt
python -m ml.train --revision acc3878459e0bd8c04ab840056572f0b8b1abe1f
```

The command downloads the official pinned MathDial README/train/test JSONL to ignored `ml/data/`, verifies known SHA-256 checksums, extracts next-teacher-act examples, removes duplicate/conflicting contexts and qid/question/context overlap with the official test split, trains a bounded CPU baseline and writes safe weights plus honest metrics.

Actual run: 8,920 training examples, 2,935 test examples; accuracy 28.72% and macro F1 0.2813. Majority baseline accuracy is better at 39.01%, while its macro F1 is lower at 0.1403. Therefore this model is an experimental baseline, not a deployment improvement or a trained understanding detector. See `ml/MODEL_CARD.md` and `ml/metrics.json`.

Run advisory inference:

```powershell
python -m ml.tutor_policy --question "Which is larger, one sixth or one eighth?" --student "I think one eighth because eight is bigger."
```

This returns a suggested act and uncalibrated class probabilities with a limitation notice. It does not judge whether the learner is correct and does not generate a tutor reply. The example is a sanity check, not an efficacy demonstration.

The trained artifacts total roughly 469 KB. No secret key, GPU, paid API or real learner data was used. Data provenance and attribution are included. The dataset has human teacher turns and LLM-simulated English student turns; it does not establish Hindi/Hinglish grading quality. The regular test suite skips the optional model tests if NumPy/scikit-learn are not installed.
