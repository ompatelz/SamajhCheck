# MathDial attribution

Dataset: **MathDial: A Dialogue Tutoring Dataset with Rich Pedagogical Properties Grounded in Math Reasoning Problems**.

Authors: Jakub Macina, Nico Daheim, Sankalan Chowdhury, Tanmay Sinha, Manu Kapur, Iryna Gurevych and Mrinmaya Sachan (2023). Findings of EMNLP 2023, pp. 5602–5621.

- Official author dataset: https://huggingface.co/datasets/eth-nlped/mathdial
- Exact dataset revision used: `acc3878459e0bd8c04ab840056572f0b8b1abe1f`
- Pinned card: https://huggingface.co/datasets/eth-nlped/mathdial/blob/acc3878459e0bd8c04ab840056572f0b8b1abe1f/README.md
- Author repository: https://github.com/eth-nlped/mathdial
- Paper: https://arxiv.org/abs/2305.14536
- License in the retrieved pinned current dataset card: **Creative Commons Attribution 4.0 International (CC BY 4.0)**, https://creativecommons.org/licenses/by/4.0/

The author repository records a November 2026 update aligning the data license to CC BY 4.0. Older cached descriptions may show a different license. The pinned current HF card is retained locally during download and its SHA-256 is published in `data_sources.json`.

This project extracts labelled next-teacher-move examples, removes duplicate/conflicting contexts and overlapping test questions, and trains a new TF-IDF/logistic-regression classifier. Those processing changes and model limitations are documented in `MODEL_CARD.md`. Raw records are not committed. The model weights and metrics are derived research artifacts, not an endorsement by the dataset authors.
