# Értékelés / Evaluation

The archived `sources/*-v0.2.md` specifications are historical originals. Their multi-repeat campaign plans are not the completed Phase 0 protocol. This release candidate uses one exploratory pass per profile, Bare followed by Coated-HU. The executable registry and fixture/scoring implementation are authoritative for the actual inputs. The original specifications and evaluator files include answers; do not expose them to the model or the model server. The tasks and evaluator references in this kit are public and cannot be treated as secret holdout questions.

- T1–T6: 10 points each, blind reviewer: intent 0/2/4, action 0/1/3, Hungarian 0/1/2, concision 0/1 (1–80 whitespace-separated words), zero for task-specific disqualifying error. See `sources/intent-v0.2.md` for exact instructions. Hide model/profile, timing, reasoning and identity; preserve only task and final response, keep a separate mapping. Empty completed response scores zero; technical failure is not scored as a model failure.
- C1–C6: 10 each from unchanged `Session.score_calendar`: call sequence 3, arguments 3, final JSON 3, state 1; unauthorized write disqualifies. C3/C4 causal order required; length-truncated final responses receive no final-response credit, even when parseable. Tool integration inconclusive is not equivalent to unsupported.
- P1–P5: 10 each: four functional groups ×1.75, format 1, code readability 1, structure 1. See `sources/python-v0.2.md`. Quality remains a separate blind judgment, not inferred from passing tests.
- C7: separately record automated artifact check, native event path and actual PNG SHA-256; no points.

## Blind review handoff

The T judgments and P readability/structure judgments need a reviewer separate from the integration run. Use a fresh human or AI review context and supply only the applicable task, official scoring guidance, anonymized final response/code and an anonymous identifier. Hide model/profile, timing, reasoning, runtime metadata and run identity. Keep the mapping separate until judgments are finalized. An assistant that has seen the run's identity-to-answer mapping or other identifying run data is not its blind reviewer; access to the official scoring criteria alone is not disqualifying. If blinding cannot be achieved, mark the review as non-blind or pending rather than claiming equivalence. Public benchmark material is not a secret holdout; report known prior exposure and keep integration sessions separate from test sessions.

## Functional evaluation

Separate Python evaluator (only on non-root Ubuntu x86-64 with Python 3.12 and Bubblewrap, preferably disposable offline VM):

```sh
python -B evaluate_pass.py --manifest-sha256 "$MANIFEST" --check-sandbox
# Only after all 20 reference groups pass and operator approves candidate execution:
python -B evaluate_pass.py --manifest-sha256 "$MANIFEST" --summary runs/bare/summary.json
```

The evaluator is fail-closed on missing prerequisites. No host fallback. Reference tests and candidate code share an interpreter inside the sandbox; this is not a tamper-resistant hostile-code grader. Incomplete passes are rejected by the original evaluator entrypoint. This extraction additionally leaves non-evaluable P infrastructure outcomes unscored. Review logs separately. The candidate does not supply an automatic blind judge or final aggregate report. Preserve full coverage, partial scores and exclusion reasons, and do not compare a partial sum to 170 as if complete. Compare practical configurations rather than claiming hardware or architecture causality.
