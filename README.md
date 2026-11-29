# SamajhCheck

**Explain it your way. Show what you understand.**

A working local prototype for Scaler × Wispr's inclusive-education theme. Learners explain fractions in Hindi/Hinglish or English, confirm what was heard, explore a possible misunderstanding, and attempt two new questions independently. The result is an inspectable learning record, not an ability score.

## Run locally

Requires Python 3.10+ and Chrome or Edge for browser speech. The tested Python environment is 3.14.

```powershell
git clone https://github.com/ompatelz/SamajhCheck.git
cd SamajhCheck
python -m pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 in your own browser. `run.ps1` starts the server from this folder. This is a single-service app: static HTML/CSS/JavaScript plus FastAPI; no Node build is required. The original React proposal was simplified to reduce setup work and external dependencies.

## Working features

- Three authored topics: positive unit fractions, selected area, and physical portions of different wholes.
- 78 exact-answer questions, interactive fraction strips and unit-area grids.
- Exact opt-in spoken shortcuts for repeat, help, check, confirm, continue and finish; mobile progress and Alt+M recording control.
- Real browser SpeechRecognition integration, with explicit microphone start/stop, permission/network/no-speech handling and editable transcripts.
- Optional server-side Sarvam recording/transcription adapter.
- Browser speech synthesis, replay and language selection. A Hindi voice must be available on the device for Hindi playback; otherwise the full written prompt remains visible.
- Interpretation preview followed by explicit confirmation. The main task can be answered by voice; touch/type controls remain available.
- Server-owned session progression, SQLite persistence, opaque session tokens, stale-revision rejection and idempotent answer commits.
- Guided follow-up and repair, then two unseen independent items. No correctness/hint feedback between them.
- Session evidence, JSON export, browser print/PDF, deletion and recovery after refresh in the same browser tab.
- Post-session bilingual question-specific feedback, separating exact numerical correctness from the interpreter's reasoning verdict. Actual app-shown explanations are recorded as assistance.
- A six-slide printable pitch deck at `/pitch`, source deck HTML and demo script under `submission/`.

## Try a second lesson and watch a live transcript

On the home screen choose a topic and practice set. The original set preserves the demo sequence. Three additional sets add 54 questions across the same three fraction concepts, for 78 authored items overall. Each session draws its initial question, follow-up and independent checks from its selected set.

With browser speech enabled, press the mic and watch the live transcript. The browser can revise provisional words as you finish a sentence. Stop, check the wording and confirm the interpreted answer before continuing. Sarvam transcribes the completed clip after you stop. Speech-service availability and real-world Hindi/Hinglish accuracy depend on your browser, provider, microphone and environment.

## Interpretation modes: understand the distinction

**Default: guided local interpretation, version 2.** No LLM is called. Conservative rules recognize explicit fraction/comparison phrases and a limited vocabulary of reasons in English, Romanized Hindi and Devanagari. It supports explicit self-correction, smaller/larger comparisons and contradictory-choice detection. A learner can choose the comparison button and explain why. Unrecognized or inconsistent reasoning requests clarification or produces insufficient evidence. It does not penalize English grammar. This mode is deliberately narrow, not a general semantic tutor, and can still misinterpret language. Confirmed transcripts and final records must be reviewed.

**Optional configured AI interpreter.** Set these in the server's environment before launch:

```powershell
$env:INTERPRETER_API_URL = 'https://YOUR-PROVIDER/YOUR-CHAT-COMPLETIONS-ENDPOINT'
$env:INTERPRETER_API_KEY = 'YOUR-LOCAL-KEY'
$env:INTERPRETER_MODEL = 'YOUR-MODEL'
```

This adapter expects an HTTPS, chat-completions-compatible endpoint with JSON response-format support. No provider key is included; no paid call is made without explicit configuration. The adapter validates output fields and exact evidence quotes; mathematical correctness and session state remain in code. **Real model calls have not been tested here.** Validate your provider/model before relying on it. The `.env.example` documents variables; the app reads a local `.env` file on startup; existing server environment variables take precedence.

## Voice configuration

Default browser speech can use a browser-vendor network service. Localhost is normally a permitted microphone context; hosted versions require HTTPS. Browser support, network access, accents and mixed-language recognition vary. This prototype must not be advertised as offline or as supporting every dialect.

To use Sarvam instead:

```powershell
$env:SARVAM_API_KEY = 'YOUR-LOCAL-KEY'
$env:SARVAM_STT_MODEL = 'saaras:v4'
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Choose Sarvam under speech settings. Audio clips stop after 25 seconds and uploads are capped at 2 MB. Codec support is checked at recording time. **No real Sarvam audio call or human microphone transcription was verified in this build environment.** Browser microphone control/error recovery was exercised, not recognition accuracy.

Keys stay in environment variables on the server. Do not put them in GitHub, frontend JavaScript, recordings or screenshots.

## Tests

```powershell
python -m pytest -q
python planning/validate.py
```

API tests exercise all three full sessions, incorrect-answer repair, exact math, independent-evidence integrity, help mid-block, refresh recovery, deletion, tokens, prompt-injection handling, stale revisions, cross-session drafts and missing-provider behavior.

`tools/browser_test.cjs` is an optional UI regression harness. Install its optional development dependency with `npm install`, then run `npm run test:browser`. `npm run test:voice` runs synthetic speech-event handler regressions. `npm run pitch` regenerates the PDF. The tools use Puppeteer and Edge/Chrome; `BROWSER_EXECUTABLE` can select a browser, and `PUPPETEER_MODULE` can select an already installed Puppeteer module. These tools are not needed to run the app. The browser harness bridges requests into the real FastAPI TestClient. Separately, `python tools/smoke.py` launches an isolated server and exercises a complete session over real loopback HTTP. Neither check establishes speech-provider or microphone accuracy. Test screenshots are inspection artifacts and are excluded from the distributable archive.

Read `BUILD_STATUS.md` for actual validation, remaining blockers and the exact run command. The source repository is [ompatelz/SamajhCheck](https://github.com/ompatelz/SamajhCheck). The app has not been deployed publicly or submitted.

## Competition research

`docs/JUDGING_RESEARCH.md` separates verified organiser statements, named winners, strategic inference and unknowns. No named current jury or weighted Round 2 rubric was verified. `docs/COMPETITION_STRATEGY.md` maps the visible brief and company statements to specific product/demo decisions. These are internal priorities, not invented official judging weights. `docs/LEARNING_REVIEW.md` and `docs/QA_REVIEW.md` document educational and adversarial checks. The optional container preparation is in `docs/DEPLOYMENT.md` and has not been built here.

## Data and prototype boundaries

No raw audio is saved by the app. Text, interpreted answers and session events are stored in `sessions.sqlite3` and become inaccessible after 24 hours without updates; expired rows are purged on the next session access. Deletion revokes access and removes the row; this is not a forensic secure-erasure guarantee. Speech/LLM providers have separate processing and retention policies. Session tokens live in sessionStorage and should be treated as access credentials. An anonymous new conversation replaces this browser tab's active session; export any record you need first.

This local prototype has basic origin checking, upload validation and per-process rate limits. It is not a production school platform. If publishing, set a spending ceiling, deployment security and suitable persistent storage. A single SQLite file is not a multi-instance deployment design.

Content and Hindi wording need mathematics-educator/native-speaker review. No target-age learning study, user adoption or improved grades are claimed. The supplied question bank and synthetic fixtures are development material, not a held-out efficacy benchmark.

## Repository contents

Source, tests, pitch PDF, demo script and dataset research are included. Keys, session databases, raw training downloads and test screenshots are excluded. No public deployment or hackathon submission has been made.

## Automated verification

GitHub Actions runs API and mathematical checks, a live HTTP session, frontend syntax checks, and desktop/mobile plus synthetic voice-handler regressions. No API keys are required. Docker deployment uses a non-root process and a writable `/data` database directory; see `docs/DEPLOYMENT.md`.

## First training experiment

An optional CPU model has been trained on pinned, author-published MathDial data: 8,920 training turns and 2,935 held-out turns, with no shared question IDs. It predicts a next teacher-move category, not learner correctness. Accuracy is 28.72% versus 39.01% for the majority baseline; macro F1 is 0.2813 versus 0.1403. It remains experimental and outside the app. Weights, attribution and full results are tracked under `ml/`; see [reproduction steps](docs/TRAINING.md) and [model card](ml/MODEL_CARD.md).

## Enable voice and AI locally

Copy .env.example to .env if you do not already have one. Fill in SARVAM_API_KEY for speech, plus INTERPRETER_API_URL (full HTTPS chat completions endpoint), INTERPRETER_API_KEY and INTERPRETER_MODEL for interpretation. Restart the server. Select Sarvam in Speech and privacy settings before recording. The browser requests device noise suppression, echo cancellation, automatic gain and mono capture on the Sarvam path. Availability depends on the device. Browser SpeechRecognition manages its own capture. Neither path guarantees speaker isolation in a crowd.
