# Aurora Phase 0 — handoff for integration assistants

This file is for the human operator and their integration/development assistant. **Never inject it, a repository summary, source specifications, evaluator files, or prior answers into the model under test.** The evaluated model must receive only the messages and tools prescribed by the frozen task registry and chosen coat.

## Goal and scope

Adapt this exploratory reproduction kit to the operator's own local inference stack (e.g. DGX Spark or MLX). Do not assume the reference HTTP transport works on the target. No target-specific runtime is supplied or certified. The original campaign measured configurations, not universal model rankings. Read `README.md`, `docs/integration.md`, `docs/evaluation.md`, `docs/result-format.md` and `docs/provenance.md` first; Hungarian entry point: `README.hu.md`.

## Preserve the experiment

- Treat `tasks.json`, `coat/`, `coat-en/`, `coat_profile.py`, `fixtures/`, `suite.py`, `evaluator/`, and `sources/` as frozen scientific inputs/semantics. Do not repair, translate, optimize or paraphrase their task text, tool descriptions, history, expected outcomes, scoring or coat. `sources/` contains historical plans and answers, not additional model inputs. The executable registry and original shared logic define the actual run.
- Fresh conversation and fresh synthetic session for each task. Execute T1–T6, C1–C6, P1–P5, then C7-demo; run Bare then Coated-HU, one pass each, seed 17, temperature 0.3, top-p 0.95, requested context 16384, requested LOW reasoning, no MTP/speculative decoding. Keep original caps: T/C/C7 4096, P 8192 per response. Keep tool loop limits and actual call ordering. Coated-EN is optional and separate. Record unsupported controls and effective settings rather than claiming equivalence.
- Bare retains all task-specific instructions. Use `coat_profile.apply_coat` for Coated; do not install the package as your own persona or add your own system prompt. Record mandatory backend/template additions, if any.
- Adapt transport/server lifecycle/metadata/telemetry as needed; prefer reusing `pilot.run_task` and `suite.Session`. A backend's genuine native structured tool output may be normalized into the shared envelope. Never turn prose into tool calls, fabricate success, add retries or silently replace a failed answer. Keep raw and normalized evidence separately. If a necessary control cannot be matched, document the deviation; do not label it an exact reproduction.

## Isolation and evaluation

Use a dedicated local model endpoint, no real calendar, credentials, production tools, shell, or repository access for the tested model. Only the provided synthetic fixture may be dispatched; output paths are host-selected. Do not execute generated Python on the host. The optional evaluator requires a non-root x86-64 Ubuntu Python 3.12/Bubblewrap environment with a successful 20/20 reference preflight; a disposable offline VM is recommended. On ARM64 or another platform, adapt the isolation layer separately or leave functional scores unmeasured. Never bypass it. The grader is not a tamper-proof sandbox for hostile code.

Evaluate after inference. Keep T and P quality judgments blind to model/profile; do not allow evaluator or answer material into the tested model context. Record infrastructure failure and unsupported/inconclusive native paths distinctly from observed model errors. Do not substitute zeros for missing measurements. C7 is a separate unscored artifact demo. No full total unless all 17 scored tasks are evaluated. Preserve partial scores and exclusion reasons. Report timing scope and telemetry coverage; do not equate client-loop timing with original worker-window timing.

## Deliver back

Keep the original kit intact. Put adapter work in a separate checkout/branch, record original commit and manifest digest, changed-file hashes, dependency versions and deviations. Verify the baseline manifest before modifications, and use a separately identified derivative manifest if modified. Run the supplied self-tests and target smoke checks; distinguish mock results from real inference. Share a sanitized report following `docs/result-format.md` and `examples/result-envelope.json`, not raw reasoning traces or host identifiers. The schema example is illustrative, not a result or automated scorer. Ask the human operator before publishing logs or source changes.
