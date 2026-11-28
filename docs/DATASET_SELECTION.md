# Dataset selection for SamajhCheck training

Checked 28 November 2026 against author/owner pages. This is a dataset-fit and published-licence review, not a claim that any trained model is ready to grade learners. No dataset was downloaded or model trained by this research task.

## Recommendation

Start a small CPU baseline immediately, but name its task honestly. **MathDial is a practical openly downloadable source for a tutor-move classifier. MaE is a small permissively published source for misconception-example classification or retrieval. Eedi's Misconceptions Graph is useful taxonomy support.** None establishes that a model can judge actual Hindi/Hinglish spoken reasoning.

For the product's exact learner-explanation task, MAP/MIME is the closer dataset. Its current first-party distribution notices conflict, so preserve the notices and resolve which release/terms govern before treating the source as suitable for a commercially oriented public release. Do not substitute an unauthorised mirror merely because it is easier to download.

## Candidate comparison

| Source | What it actually contains | Published licence evidence | Best honest use now | Important limit |
|---|---|---|---|---|
| MathDial, ETH author distribution | 2,861 English tutoring conversations, human teachers interacting with an LLM playing a student; teacher-move tags | Current author GitHub explicitly says CC BY 4.0 and states earlier CC BY-SA wording was aligned in November 2026; HF card agrees | Train a teacher-move classifier or tutoring-response retrieval baseline | Teacher moves do not label learner reasoning as valid/invalid; simulated students are not actual Indian learners |
| MaE, author Nancy Otero distribution | 220 researcher-designed diagnostic examples covering 55 misconceptions, including questions and incorrect/correct answers | Actual LICENSE opened: MIT, copyright 2024 Nancy Otero; card agrees | Tiny misconception/example classifier or retrieval baseline, with attribution retained | Not a corpus of authentic explanations; many examples depend on images; four examples per class is very small |
| Eedi Misconceptions Graph | Misconception-to-curriculum relationships and construct catalogue | Owner's HF card says CC BY 4.0; Eedi official data page links the release | Taxonomy, retrieval, candidate selection, curriculum grouping | Explicitly excludes diagnostic questions, distractors and student-level response data |
| MAP / MIME | Annotated open-ended explanations with correct/misconception/neither categories; real and augmented examples | Kaggle data search result lists MIT; author MIME README writes an Attribution licence name but parenthetical CC BY-NC 4.0 | Closest exact-task research candidate after release-specific terms are established | Conflicting source notices; Kaggle access may require account/rules; synthetic paraphrases require leakage controls |
| Eedi Question-Anchored Tutoring Dialogues | Real tutoring dialogues linked to questions | Noncommercial/share-alike notice identified in parent research | Separate research option under its terms | Do not silently carry it into a commercially framed distributable; not automatically the same label task |

## 1. MathDial: immediately usable auxiliary training

Current author README says the release has 2,861 conversations and supplies train/test files. Human teachers were paired with an LLM representing common student errors. The conversations contain teacher-move tags; end-of-conversation self-correctness is a teacher annotation, not per-turn learner-reasoning correctness. The current README explicitly resolves its earlier CC BY-SA/CC BY difference in favour of CC BY 4.0. [M1–M3]

Direct owner-hosted files (HF tree verified):

- Train: https://huggingface.co/datasets/eth-nlped/mathdial/resolve/main/train.jsonl
- Test: https://huggingface.co/datasets/eth-nlped/mathdial/resolve/main/test.jsonl
- Card: https://huggingface.co/datasets/eth-nlped/mathdial/resolve/main/README.md
- Current author licensing/provenance: https://github.com/eth-nlped/mathdial

Suggested first model: word/character TF-IDF with logistic regression for teacher-move labels such as probing/focus/generic, using only the actual observed tag inventory. Strip the explicit `(move)` marker from the input before fitting; otherwise the model can read its own label. Keep conversations together, deduplicate turns and group by question ID where feasible. Respect the released test set and report any question overlap rather than concealing it.

This model can help rank a proposed tutor response as a type of teaching move. It must not be renamed a student-misconception detector or installed as the authority deciding whether a student's explanation is correct. Avoid assigning `self-correctness` labels to every student turn; that would manufacture supervision.

## 2. MaE: small, permissively published diagnostic benchmark

The author card describes 220 diagnostic examples across 55 misconception types, with four examples per misconception. The actual MIT licence names Nancy Otero. Rows include question, incorrect answer, correct answer, misconception ID/description, explanation and image references. The examples are designed diagnostic material, not a collection of real students' speech. [A1–A3]

- JSON, about 189 kB: https://huggingface.co/datasets/nanote/algebra_misconceptions/resolve/main/data/data.json
- Licence: https://huggingface.co/datasets/nanote/algebra_misconceptions/resolve/main/LICENSE
- Card: https://huggingface.co/datasets/nanote/algebra_misconceptions/resolve/main/README.md

For a text baseline, explicitly exclude rows whose question or learner-answer image is essential unless that image is actually processed. Do not turn a question such as “What part is shaded?” into a text-only example while omitting the image. Preserve source references and licence. Keep misconception ID/description out of input features when it is the target; including them would leak the answer. Use question plus incorrect answer as input if the task is example-to-misconception classification. An explanatory annotation can be used only if it matches what would genuinely be available at inference time.

Report the retained row count, class count and any label filtering. With only four examples per class before filtering, a random split is fragile. Compare against majority and TF-IDF nearest-neighbour baselines, use grouped/leave-example-out evaluation, and publish counts plus macro metrics. A high score on designed examples does not establish student grading performance.

## 3. Eedi Graph: useful support, not learner training labels

The owner card describes 19,294 misconception/construct edges and 2,258 constructs. It explicitly excludes the original diagnostic questions and student response data. The owner identifies CC BY 4.0. [E1–E2]

- Card: https://huggingface.co/datasets/Eedi/Eedi-Misconceptions-Graph
- Misconception map: https://huggingface.co/datasets/Eedi/Eedi-Misconceptions-Graph/resolve/main/data/misconception-map.csv
- Construct map: https://huggingface.co/datasets/Eedi/Eedi-Misconceptions-Graph/resolve/main/data/construct-map.csv
- Licence: https://huggingface.co/datasets/Eedi/Eedi-Misconceptions-Graph/resolve/main/LICENSE

Use it to enrich candidate descriptions or index relevant mathematical topics. Fitting a TF-IDF index to these descriptions is retrieval preparation, not supervised training on learner explanations. Repeated misconception descriptions across edges can make naive row-level train/test splits misleading. Deduplicate and split at the appropriate entity level.

## 4. MAP/MIME: closest task, terms and leakage need care

The MAP task combines the selected answer, question and learner explanation, including correct choices accompanied by misconception reasoning. Author MIME README describes 38,095 authentic explanations supplemented by 14,368 synthetic paraphrases. It provides a public CSV and says 700 samples are withheld for benchmarking. Its last licence line has contradictory wording: an Attribution name followed by CC BY-NC 4.0. Kaggle's indexed data page instead reports MIT. These are unresolved distribution notices, not a basis to choose the most permissive string. [P1–P3]

- Competition/data: https://www.kaggle.com/competitions/map-charting-student-math-misunderstandings/data
- Author repository: https://github.com/scrosseye/mime_dataset
- CSV link visible in author repository: https://github.com/scrosseye/mime_dataset/blob/main/dataset_minus_700_for_github.csv

If used in a clearly permitted research setting, record the exact source/revision and all notices. Group original explanations with their augmented variants; keep student/question groups separate when metadata permits. Do not use a random paraphrase split to claim generalisation. The small number of original questions makes a held-out-question result especially important. Do not train on withheld evaluation items or disclose private data.

## Evaluation and deployment gate

Save source URL, revision/commit, checksum, download time, licence snapshot, preprocessing, retained rows, target definition and split IDs. Train the simplest baseline first on CPU; the presence of an RTX 4060 does not make a CPU-only PyTorch install CUDA-enabled. Only use a CUDA training path after independently verifying the installed build and runtime.

Produce a model card with per-class support, macro-F1, balanced accuracy, confusion matrix, abstention/coverage and baseline comparison. Keep authored synthetic SamajhCheck fixtures separate from an external benchmark. English text results do not establish Hindi/Hinglish capability, microphone accuracy, classroom appropriateness or learning effectiveness. Keep exact mathematical checking and uncertainty handling in the application; an unvalidated trained classifier should initially run in shadow/recommendation mode.

## Source references

- [M1] Author MathDial repository, opened: https://github.com/eth-nlped/mathdial
- [M2] Author HF card, opened: https://huggingface.co/datasets/eth-nlped/mathdial/blob/main/README.md
- [M3] HF file tree, opened: https://huggingface.co/datasets/eth-nlped/mathdial/tree/main
- [A1] Author MaE card, opened: https://huggingface.co/datasets/nanote/algebra_misconceptions/blob/main/README.md
- [A2] Actual MaE licence, opened: https://huggingface.co/datasets/nanote/algebra_misconceptions/blob/main/LICENSE
- [A3] MaE JSON preview, opened: https://huggingface.co/datasets/nanote/algebra_misconceptions/blob/main/data/data.json
- [E1] Owner Eedi card, opened: https://huggingface.co/datasets/Eedi/Eedi-Misconceptions-Graph
- [E2] Owner data catalogue, opened: https://www.eedi.com/data-and-competitions
- [P1] Author MIME repository/readme, opened: https://github.com/scrosseye/mime_dataset
- [P2] MAP data page, search-index details retrieved; direct open had no readable text: https://www.kaggle.com/competitions/map-charting-student-math-misunderstandings/data
- [P3] Vanderbilt project description, opened: https://www.vanderbilt.edu/live-learning-innovation/research-and-development/researchprojects/mathmisunderstandings/
