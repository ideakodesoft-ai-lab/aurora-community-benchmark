# Why “coat”? — Supplemental context as an experimental variable

“Coat” is Aurora's own working metaphor, not an established scientific term. It describes an external, removable layer that changes the conditions of inference without changing the model weights, architecture or quantization. A more formal name is *fixed supplemental system-context package*.

The original Hungarian Phase 0 coat comprises four elements: SOUL (behavioral and communication principles), CONTEXT (synthetic work setting, goals and authorization), problem-solving guidance, and tool-use guidance. These are textual instructions, not task solutions, trained skills, executable capabilities or permissions. Task-specific instructions explicitly take precedence.

Bare is not instruction-free: task-specific system messages, histories and tool schemas remain. Coated-HU adds the fixed package to the same inputs, prepending it to an existing leading system message or inserting a new one. File order and text are fixed; file hashes and the assembled text hash are recorded. Coated-EN was a supplemental condition, not part of the Hungarian paired comparison.

The hypothesis is that making goals, communication context, procedural expectations and authorization explicit may improve practical task execution and sometimes reduce unnecessary generation. The opposite is possible: extra text consumes input context, may compete with task-specific instructions or alter the model's strategy. The coat is neither a guarantee of improvement nor a substitute for a working tool path, isolation or validation.

The metaphor also fits the observed bidirectional differences: Qwen3.5-9B rose from 77 to 134.5 points across the tested profiles, while Inkling 2 Mini fell from 142 to 138. These are observations of single run pairs, not estimates of a causal coat effect. Source: [Phase 0 research preview](https://github.com/ideakodesoft-ai-lab/aurora-research-preview-en).

Phase 0 enabled all four components together. This is a package-level paired comparison, not a component ablation. One run per condition, fixed order and one seed cannot establish statistical significance or causality. Sampling, templates, effective reasoning configuration and runtime may contribute to differences. Record coat length and effective tokenized context where possible. Future component ablations require a separate protocol; they must not rewrite Phase 0 results.
