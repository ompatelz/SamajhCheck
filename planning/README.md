# SamajhCheck — founder and agent context

Version 1.0 · 26 November 2026 · Planning/reference package, not a deployed product.

**Decision:** build a short Hindi/Hinglish learning check for foundational fractions. The learner explains, the app checks a possible misunderstanding, offers targeted help and records performance on fresh independent questions.

**Pitch:** Explain it your way. Show what you understand.

This package supersedes the earlier shop-accounting recommendation and the generic TeachBack concept. Education is the selected direction. SamajhCheck is a working name; availability has not been checked.

## Read order

1. `PRODUCT.md`: fixed problem, audience, MVP, learning flow, demo and business hypothesis.
2. `AGENT_HANDOFF.md`: implementation contract, API/data design, milestones and agent instructions.
3. `VALIDATION.md`: evidence boundaries, release gates and user-study plan.
4. `content_bank.json`: original question bank with exact expected answers.
5. `learner_fixtures.json`: synthetic, author-annotated language examples; educator review pending.
6. `reference_engine.py` and `validate.py`: executable mathematical and routing-policy reference checks.
7. `validation_results.json`: results of the actual offline checks in this package.
8. `SOURCES.md`: current primary sources and access limitations.

Run the offline checks using Python 3.10 or newer:

```sh
python validate.py
```

No API keys, network access or third-party packages are required for these checks. These scripts do not implement speech recognition, semantic interpretation, a website or a validated educational assessment.

## Om's context and operating preferences

- Solo entrant in Scaler × Wispr India Runs on Voice; wants a competitive entry aimed at winning.
- Most implementation should be delegated to AI. Personal attention is limited around exams on 27–30 November.
- Comfortable with short concept explanations, combined checkpoints, corrections and fresh application questions.
- The selected product must serve its intended users, rather than assume Om's personal learning preferences generalize to everyone.
- The user explicitly selected education and accepted the refined learning-check direction. Do not restart idea selection or ask approval for routine reversible implementation decisions.
- The common Round 2 brief is scheduled for 27 November; build timing, detailed rubric and reuse rules must be checked before contest implementation. This package does not establish eligibility.

## What Om must contribute

Verify the signed-in entry and event instructions; provide permitted provider access; arrange a small number of real trials; review the deployed product; record the real demo; verify submission. AI can prepare code, tests, copy and deployment. It cannot fabricate users, research results, Flow usage or account status.

## Copy this into the implementing agent

> Read README.md, PRODUCT.md, AGENT_HANDOFF.md, VALIDATION.md and SOURCES.md before coding. Run python validate.py. Build SamajhCheck in milestone order, preserving the specified learning and evidence rules. Use the supplied bank as development content, not as an independent efficacy benchmark. Start with a complete text-and-tap flow, then add live Hindi/Hinglish speech, then harden the evidence card. Implement deterministic answer validation and server-controlled state. Do not replace the app with a generic PDF chatbot or add unsupported mastery scores. Check the actual event brief, permitted reuse and build timing; isolate any rule-dependent work. Make routine reversible choices autonomously, surface real blockers, and report measured results separately from untested targets. Continue until the supported flow works end to end, including failure recovery, documentation and a fresh-browser demo. Do not send messages, buy services or publish externally without the relevant authorization. The existence of this handoff does not authorize deployment to an unspecified account or automatic hackathon submission.
