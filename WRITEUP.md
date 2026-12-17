# Verification-first harness for Physical-Engineering's Last Exam

Commit SHA: TO_BE_FILLED_AFTER_PUSH (40 characters)
Project: https://github.com/s485820003-pixel/ple-verification-harness

## Summary

Engineering agents rarely fail because they cannot write code. They fail
because a number loses its source, a unit prefix slips, or one derivation
is trusted without a second check. This harness, built from the official
`plan-verify` sample, adds a verification contract to the planner and
verifier and a deterministic, standard-library-only gate module
(`verification.py`).

## Method

The planner must keep a provenance ledger for every quantity, constant
and assumption: quantity, value, unit, source file/line or tool, and
method. Assumptions are marked explicitly and sensitivity-tested.
Units are carried through every calculation, converted to SI explicitly,
and checked for dimensional consistency, with particular attention to
mm/m, kN/N, MPa/Pa and per-unit versus total quantities. Before
finishing, each headline result needs an independent re-derivation — a
different formula, limiting case, conservation check or separate script
— agreeing within 2% unless the task states a tighter tolerance. An
order-of-magnitude disagreement is treated as a probable unit-prefix
error. Outputs are scanned for missing or empty files, NaN/Inf tokens,
CSV schema drift and physically implausible ranges. The verifier audits
the ledger, units and re-calculation evidence before accepting outputs,
rather than only checking that files exist.

`verification.py` implements the contract deterministically: a
hash-chained provenance ledger (tampering breaks the chain), SI unit
parsing and conversion, dimension vectors, a re-calculation gate, and
artefact/CSV scans. It needs no extra dependencies, so it runs inside
the task container and in CI.

## Measured results so far

On 17 Dec 2026, in a free GitHub Codespace (2 cores, 7.8 GiB RAM, no
GPU): 17 of 17 unit tests pass, covering unit conversion, density,
pressure and velocity dimensions, ledger tamper detection, missing
provenance, re-calculation agreement/disagreement, unit-prefix slips,
NaN scans and CSV schema. `kit validate` passes for
`ple-verification-harness` with model `google-cloud/claude-opus-5-5`
and egress none.

The 29-task dev evaluation has not been run yet: the gated Hugging Face
dev dataset returned HTTP 401 without a token, and no model API key or
Vertex project was available under a no-spend constraint. The official
local-model route assumes a GPU. Therefore no dev scores, cross-model
comparison, ablation, score-versus-cost plot or failure breakdown are
claimed in this draft. The figures show architecture, measured gate
tests and dev-run status only.

## Planned evaluation before submission

With dataset terms accepted and secrets configured, run the 29 dev tasks
for at least two models, ablate the ledger, unit gate and
re-calculation gate separately, record score, tokens, wall time and
cost per task, classify failures (provenance, units, method, code,
timeout, format), generate `artifacts/`, and pass `kit check` and
`kit artifacts`. Replace the status figure with measured score-vs-cost
and failure-breakdown figures and update this section with the actual
numbers, including negative results.

## Limitations

Prompt-level gates depend on the model following the contract; the
deterministic module only helps where it is invoked. A 2% tolerance is
wrong for chaotic or strongly nonlinear quantities and must be
task-specific. The ledger adds tokens and time, which the planned
ablation must justify.
