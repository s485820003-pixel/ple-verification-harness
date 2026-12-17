# ple-verification-harness

Verification-first agent harness for **Physical-Engineering's Last Exam**
(Kaggle: `physical-engineerings-last-exam`), by Zohaib
(GitHub `s485820003-pixel`, Kaggle `zobi335`). Apache-2.0.

![Architecture](figures/architecture.svg)

## Idea

Engineering agents rarely fail because they cannot write code. They fail
because a number loses its source, a unit prefix slips (mm vs m, kN vs N,
MPa vs Pa), or a single derivation is trusted without a second check.
This harness makes those failures hard to ship:

1. **Provenance ledger** — every quantity, constant and assumption is
   recorded as `quantity | value | unit | source | method`, hash-chained
   in `verification.py` so edits are detectable.
2. **Unit and dimension gates** — SI parsing/conversion and dimensional
   consistency checks (`verification.Quantity`, `parse_unit`).
3. **Independent re-calculation gate** — each headline result needs a
   second derivation (different formula, limiting case, conservation
   check or separate script) agreeing within 2%, with an
   order-of-magnitude guard against unit-prefix slips.
4. **Artefact scans** — missing/empty files, NaN/Inf tokens and CSV
   schema drift fail the gate.
5. **Verifier audit** — the verifier prompt audits ledger, units and
   re-calculation evidence before accepting outputs.

## Base

Built from the official `google-research/ple`
`sample_submissions/plan-verify` template (planner / worker / verifier,
`serve.py` + `taskbridge.py`), with the verification contract added to
the planner and verifier prompts and `verification.py` added as a
standard-library-only deterministic gate module.

## Measured results (honest status, 17 Dec 2026)

| Check | Result |
|---|---|
| Unit tests (`tests/test_verification.py`) | **17/17 pass** (`results/unit-tests.txt`) |
| `kit validate` | **PASS** — `ple-verification-harness`, `google-cloud/claude-opus-5-5`, egress none (`results/kit-validate.txt`) |
| 29-task dev evaluation | **Not run** — gated Hugging Face dataset returned HTTP 401 without a token; no model API key / Vertex project and no spend authorised |
| `artifacts/` + `kit check` / `kit artifacts` | **Pending** dev run |

No dev scores are claimed. Figures in `figures/` show the architecture,
the measured gate tests, and the dev-run status — they are not
score-vs-cost or failure-breakdown plots, which require the dev run.

## Reproduce

```bash
git clone https://github.com/google-research/ple
cd ple && uv run python -m kit validate ../ple-verification-harness
cd ../ple-verification-harness && python3 -m unittest discover -s tests -v
# With HF token + model access (secrets, never committed):
# cd ../ple && uv run python eval/run.py ../ple-verification-harness
# uv run python -m kit check ../ple-verification-harness
# uv run python -m kit artifacts ../ple-verification-harness
```

## Layout

- `submission.yaml` — manifest (model `google-cloud/claude-opus-5-5`)
- `serve.py`, `taskbridge.py` — harness entry point and task bridge
- `verification.py` — deterministic gates (stdlib only)
- `tests/` — 17 unit tests; `figures/` — SVG figures
- `WRITEUP.md` — Kaggle writeup draft; `results/` — measured logs
