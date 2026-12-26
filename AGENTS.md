# Aurora Phase 0 — handoff for integration assistants

**You are the integration/development assistant, not the model under test.** This file is for you and the human operator.

Never inject this file, a repository summary, source specifications, evaluator files, or prior answers into the model under test. The tested model must receive only the messages and tools prescribed by the frozen task registry and chosen coat.

## Start here

1. Ask the operator for missing details: model ID and revision, quantization, backend and version, chat template, hardware, effective context and reasoning settings, and who will perform blind T/P review. Reuse known information; do not guess. Confirm the intended isolated test environment before running inference.
2. Record the trusted baseline Git commit and manifest digest. Verify the baseline before changing anything, from the repository root:

   ```sh
   # Linux
   sha256sum -c SHA256SUMS
   # macOS (alternative)
   shasum -a 256 -c SHA256SUMS
   ```

   Compare the manifest digest with an independently supplied expected digest if available. A locally computed digest is only a local baseline. Stop on mismatch; do not regenerate the baseline to make verification pass.
3. Read the README ([Hungarian](README.hu.md) / [English](README.md#english)), [integration contract](docs/integration.md), [evaluation guide](docs/evaluation.md), [coat concept](docs/coat.en.md) ([Hungarian](docs/coat.hu.md)), [result format](docs/result-format.md) and [provenance](docs/provenance.md).
4. Prepare Python 3.12 and dependencies in an isolated virtual environment as described in the README. Run the supplied self-tests (mock/utility tests, no real model inference):

   ```sh
   python -B -m unittest -v selftest test_pilot test_coat test_full test_community
   ```

   Report the actual results; stop and investigate failures.
5. Check the target against the integration contract. If it matches, use `run.py` as described in the README. Otherwise report the gaps and proposed adapter changes before implementation. Do not assume compatibility or silently weaken the protocol.

## Goal and scope

Aurora asks which local language model is suitable for which task in a hybrid human–AI development system, on hardware an individual can actually operate. Reliability and the cost of obtaining a usable result matter more than decoding speed alone. The fixed coat is one investigated factor; this is not a universal model leaderboard.

Adapt the exploratory reproduction kit to the operator's own local inference stack (e.g. DGX Spark or MLX). No target-specific runtime is supplied or certified. The original measurements describe configurations, not isolated hardware or architecture effects. See the [original research preview and results](https://github.com/ideakodesoft-ai-lab/aurora-research-preview-en) ([Hungarian](https://github.com/ideakodesoft-ai-lab/aurora-research-preview-hu)).

## Terms

- **Phase 0:** the first exploratory stage, one pass per condition.
- **T1–T6:** Hungarian intent understanding (60 points).
- **C1–C6:** synthetic calendar tool use (60 points).
- **P1–P5:** Python programming (50 points).
- **C7-demo:** separate unscored chart demonstration.
- **Coat:** fixed supplemental system-context package (SOUL, CONTEXT and skills), applied by `coat_profile.apply_coat`. See [coat concept](docs/coat.en.md).
- **Bare:** no supplemental coat; task-specific instructions still apply.
- **Coated-HU:** the fixed Hungarian coat. Coated-EN is optional and separate.

## Preserve the experiment

- Treat `tasks.json`, `coat/`, `coat-en/`, `coat_profile.py`, `fixtures/`, `suite.py`, `evaluator/` and `sources/` as frozen scientific inputs/semantics.
- Do not repair, translate, optimize or paraphrase task text, tool descriptions, history, expected outcomes, scoring or coat.
- `sources/` contains historical plans and answers, not additional model inputs. The executable registry and original shared logic define the actual run.
- Fresh conversation and fresh synthetic session for each task. Execute T1–T6, C1–C6, P1–P5, then C7-demo.
- Run Bare then Coated-HU, one pass each: seed 17, temperature 0.3, top-p 0.95, requested context 16384, requested LOW reasoning, no MTP/speculative decoding. Keep original caps: T/C/C7 4096, P 8192 per response. Keep tool loop limits and actual call ordering. Coated-EN is optional and separate.
- Record unsupported controls and effective settings rather than claiming equivalence.
- Use `coat_profile.apply_coat` for Coated; do not install the package as your own persona or add your own system prompt. Record mandatory backend/template additions, if any.
- Adapt transport/server lifecycle/metadata/telemetry as needed; prefer reusing `pilot.run_task` and `suite.Session`.
- A backend's genuine native structured tool output may be normalized into the shared envelope. Keep raw and normalized evidence separately.
- Never turn prose into tool calls, fabricate success, add retries or silently replace a failed answer.
- If a necessary control cannot be matched, document the deviation; do not label it an exact reproduction.

## Isolation

- Use a dedicated local model endpoint. No real calendar, credentials, production tools, shell or repository access for the tested model.
- Only the provided synthetic fixture may be dispatched; output paths are host-selected.
- Never execute generated Python on the host.
- The optional evaluator requires a non-root x86-64 Ubuntu Python 3.12/Bubblewrap environment with a successful 20/20 reference preflight. A disposable offline VM is recommended.
- On ARM64 or another platform, adapt the isolation layer separately or leave functional scores unmeasured. Never bypass it. The grader is not a tamper-proof sandbox for hostile code.

## Evaluation and role separation

- Evaluate after inference. Keep T and P quality judgments blind to model and profile, as well as timing, reasoning, runtime metadata and run identity.
- Use a separate reviewer (human or AI) in a fresh context. Supply only the applicable task, official scoring guidance, anonymized final answer/code and an anonymous identifier. Keep the identity mapping separate until judgments are finalized.
- An integration assistant that has seen a run's model/profile-to-answer mapping or other identifying run data must not serve as its blind reviewer. Reading the scoring guidance alone is not disqualifying. If blinding cannot be achieved, report that limitation and do not claim a blind review.
- Keep evaluator and answer material out of the tested model's context. A session used to inspect/adapt this repository must not subsequently be used as a test session. Start clean sessions without shared history, memory, retrieval or evaluator access. Public tasks are not secret holdouts; report known prior exposure or contamination.
- Record infrastructure failure and unsupported/inconclusive native paths distinctly from observed model errors. Do not substitute zeros for missing measurements.
- C7 is a separate unscored artifact demo. No full total unless all 17 scored tasks are evaluated.
- Preserve partial scores and exclusion reasons.
- Report timing scope and telemetry coverage; do not equate client-loop timing with original worker-window timing.

## Deliver back

- Keep the original kit intact. Put adapter work in a separate checkout/branch, record original commit and manifest digest, changed-file hashes, dependency versions and deviations.
- Verify the baseline manifest before modifications, and use a separately identified derivative manifest if modified.
- Run the supplied self-tests and target smoke checks; distinguish mock results from real inference.
- Share a sanitized report following [result format](docs/result-format.md) and [example envelope](examples/result-envelope.json), not raw reasoning traces or host identifiers.
- The schema example is illustrative, not a result or automated scorer.
- Ask the human operator before publishing logs or source changes.
