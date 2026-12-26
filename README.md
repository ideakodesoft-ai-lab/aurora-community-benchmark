# Aurora Community Benchmark — Phase 0

**v0.1 — Exploratory Reproduction Kit (not externally qualified).** iDea.Kode.Soft / Ada Hybrid Lab. [Magyar útmutató](README.hu.md) · [Coat concept](docs/coat.en.md).

A portable extraction of the original Hungarian Phase 0 exploratory benchmark. It preserves the exact task registry, coat texts, synthetic fixtures, calendar scoring and Python test/reference files from the verified v0.12 archive. It does **not** reproduce the original hardware-specific supervisor, telemetry or every model-specific adapter. The supplied local HTTP adapter has a deliberately narrow compatibility contract. No external runtime or real model has been validated with this portable extraction yet. DGX Spark and MLX adapters are not included. The task registry, fixtures and scoring material may be adapted to a local stack independently of the bundled client.

For integration assistants, start with [AGENTS.md](AGENTS.md). For return data, see [result format](docs/result-format.md).

## Quick start (Linux/macOS client; Python 3.12 recommended)

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -B -m unittest -v selftest test_pilot test_coat test_full test_community
cp metadata.example.json metadata.local.json
# Edit metadata.local.json and start your own isolated local inference server.
```

Use a trusted source commit and verify its `SHA256SUMS` against the separately supplied digest when available. Run `sha256sum -c SHA256SUMS` (Linux) or `shasum -a 256 -c SHA256SUMS` (macOS). Set `MANIFEST` to the expected manifest digest. If using a trusted Git commit without a separately supplied digest, `MANIFEST=$(python -c 'import hashlib; print(hashlib.sha256(open("SHA256SUMS","rb").read()).hexdigest())')` establishes the local baseline only, not independent proof of authenticity. The server must be reachable at 127.0.0.1 and return the exact `--model` ID in its completion envelope. Configure one loaded model, one slot, 16,384-token context, no speculative decoding/MTP, and document effective reasoning and template settings. Example:

```sh
python -B run.py --manifest-sha256 "$MANIFEST" --model YOUR_API_MODEL_ID --port 8080 --profile bare --metadata metadata.local.json --output runs/bare
python -B run.py --manifest-sha256 "$MANIFEST" --model YOUR_API_MODEL_ID --port 8080 --profile coated-hu --metadata metadata.local.json --output runs/coated-hu
```

`--check-input-tokens` enables the original llama.cpp-specific token-count endpoint; without it actual input budget is not independently checked. The client sends `seed=17`, `temperature=0.3`, `top_p=0.95`, `reasoning_effort=low`, `cache_prompt=false`; these are requests, not proof of effective backend behavior. T/C/C7 caps 4096, P cap 8192; each task starts fresh, four turns/three forwarded calls maximum for tools. The client profile deadline is 3600 s (server already loaded, client-loop scope only). No retry, except the specified model-driven fixture retry. See [integration contract](docs/integration.md).

## Evaluation and evidence

17 scored tasks (T=60, C=60, P=50); C7 is a separate unscored synthetic visualization demo. `events.jsonl` captures requests and base64 raw responses; `summary.json` records final text, tool events, preliminary calendar scores, usage and C7 artifact hash. A complete capture is not a successful score. Missing/unsupported/infrastructure results are not zeros. Full blind review and Python functionality evaluation are separate; no aggregate score is automatically produced by this candidate. See [evaluation](docs/evaluation.md).

Never give the model repository browsing, the evaluator references, a real calendar, a shell, or filesystem access. The provided in-memory tools are synthetic. Never execute generated Python on the host. The original separate Bubblewrap evaluator requires a non-root x86-64 Ubuntu Python 3.12 environment and successful reference preflight. It is not a hostile-code-proof grader. Do not bypass these restrictions. Use a disposable isolated machine for untrusted code.

Share only redacted outputs, model/runtime metadata and the hashes needed for comparison; raw responses may contain reasoning traces. Public availability does not imply an open-source license. No general reuse license has been selected; contact the project owner for permission to redistribute or adapt beyond an agreed research collaboration. This kit is supplied as-is, with no external runtime compatibility or security certification. Public research preview: https://github.com/ideakodesoft-ai-lab/aurora-research-preview-en .
