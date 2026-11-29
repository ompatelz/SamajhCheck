# Build status — 28 November 2026

## Implemented and checked

The local app implements three fractions topics, voice-recording controls, optional browser/Sarvam speech paths, browser spoken playback, transcript correction/confirmation, exact answer checking, guided follow-up/repair, two unseen independent checks, evidence export/printing, anonymous access tokens, deletion and refresh recovery.

Actual verification:

- **90 app pytest tests pass** across mathematical and API behavior, including all three complete sessions, duplicate commits, stale state, session isolation, help mid-block, mixed/unclear evidence, deletion, missing speech configuration, invalid model evidence, negation and request limits. The suite includes 16 adversarial and 23 educational-feedback cases; these are subsets of the 90, not additional independent subjects.
- Original planning reference: **953 offline assertions pass**. These overlap foundational checks and are not 953 students or separate end-to-end tests.
- Synthetic speech-event regression also passed: exact Hindi/English shortcuts, manual-stop transcript preservation, spoken confirmation/continue/finish, retained drafts, retry after a lost commit response, transient-resume recovery and expandable feedback. This tests handlers, not a microphone or recognition provider.
- Browser regression passed at 1440 × 1100 and 390 × 844 with zero JavaScript page errors. It exercised start, misconception follow-up, visual repair, two independent answers, refresh/resume, evidence/export, delete, settings and microphone-control error recovery.
- Browser testing used the real frontend and real FastAPI routes through a local stdio TestClient bridge. A separate smoke test also passed over real loopback HTTP with an isolated server: startup, assets, protected session, answer confirmation/retry, two independent items, final evidence and deletion.
- Six-slide pitch PDF rendered and visually inspected; six 16:9 pages, with source HTML included. It covers the problem, users, complete flow, dependencies, current validation and proposed launch.

## What is not verified

- A human's live Hindi/Hinglish microphone recognition on the user's browser.
- Real Sarvam transcription or configured AI-model calls (no keys supplied).
- A public deployment, external live link or YouTube recording/upload. Source is prepared for the user-provided GitHub repository.
- Mathematics-educator/native-speaker review, child usability, market demand or learning benefit.

The default semantic layer is a limited conservative rule interpreter, not a general AI tutor. The optional AI adapter is source-complete but untested against a real provider. Keep this distinction explicit in any demonstration.

## Run on your computer

```powershell
cd C:\workspace\samajhcheck
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Then open http://127.0.0.1:8000 in Chrome or Edge. The current workspace has the required Python dependencies. For another machine, install requirements.txt first. Use an environment variable rather than putting keys into frontend files. `.env.example` is a template. Copy it to .env for local credentials and restart the server.

## Next concrete steps

1. Try one genuine spoken Hindi/Hinglish session and review the interpreted answer. If browser recognition is unreliable, configure Sarvam locally and test its actual result.
2. Configure an optional compatible AI interpreter if needed; run semantic evaluation before relying on its reasoning labels.
3. Review the six-slide pitch and record a genuine demonstration under three minutes using submission/DEMO_SCRIPT.md.
4. Review the GitHub Actions checks in the public repository. The default flow starts without secret keys.
5. Verify complete signed-in rules, cutoff timezone and the once-only submission fields before submission. No submission has been made.

The user's latest dashboard screenshot lists a 30 November 11:59 pm deadline, a working voice-first prototype, public GitHub code, a public/unlisted YouTube demo up to three minutes, a pitch PDF and an optional live link. That screenshot supersedes earlier public-page schedule assumptions for this build plan.

## Improvements in this version

- Exact opt-in voice shortcuts with a microphone on the repair screen, mobile step progress and an Alt+M shortcut. No always-on listening.
- Bilingual question-specific feedback with expandable explanations and exact mathematical checks. App-provided help is labelled separately and not counted as learner reasoning.
- More conservative no-key interpretation for negation, smaller/larger comparisons, contradictions, self-correction, guessing and declined help.
- Request timeouts and stable confirmation IDs; transient resume failures preserve the session.
- Official organiser and named-winner research in docs/JUDGING_RESEARCH.md and a practical strategy in docs/COMPETITION_STRATEGY.md. The named current jury and weighted rubric remain unverified.
- Optional Docker deployment files are prepared but not built/tested or deployed here.

## Repository and reliability work

- GitHub target: https://github.com/ompatelz/SamajhCheck (user-provided).
- Added automatic CI, a real HTTP smoke script and an npm dependency lockfile.
- Malformed optional speech-provider payloads now recover with HTTP 503. AI/tapped-answer disagreement requests clarification.
- Session privacy wording now describes 24 hours of inactivity, including lazy removal of expired rows.
- Fixed writable database permissions in the non-root container. Docker build remains unverified because the local Docker daemon is unavailable.

## Training baseline

The optional MathDial experiment completed on CPU with 8,920 training and 2,935 held-out turns. It predicts four next-teacher-act categories. Accuracy is 28.72% (majority baseline 39.01%); macro F1 is 0.2813 (baseline 0.1403). It stays outside app grading. Exported weights, pinned provenance and reproduction commands are included under ml/ and docs/TRAINING.md. The full installed-environment suite now has 99 passing tests: 90 app tests and 9 optional model/pipeline checks.
