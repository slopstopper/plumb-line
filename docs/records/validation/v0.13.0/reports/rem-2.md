remediation-format: v1
source-report:       pasted findings
source-report-format: v4
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

| Finding | Path | Class | Action | Change summary |
| ------- | ---- | ----- | ------ | -------------- |
| 1 | `src/data/rates.js` | Mechanical | applied-mechanical | removed the upward import of `buildCheckoutDisplay` from `../ui/checkout.js` and its re-export; the data layer now imports nothing (P2 — One-way layering) |
| 2 | `src/engine/pricing.js` | Mechanical | applied-mechanical | deleted module constant `FEE = 0.029`; `calculateTotal` now reads `config.processingFeeRate` (0.029 in `config/priors.json` v1.0.0). The provenance string named the deleted `FEE`, so it was corrected in the same diff to name `config.processingFeeRate` (P5 — Named assumptions) |
| 3 | `src/services/gateway.js` | Judgment | applied-conservative | `submitPayment` output now carries `provenance: "mock — hardcoded stand-in; no external gateway was called"`, numeric `confidence: 0` (the floor) and `derivedFromMock: true` — needs owner review (P3 — Provenance and confidence) |
| 3 (opt-in) | `src/services/gateway.js` | Judgment | blocked | no opt-in recorded for the mock result to reach the service output; nobody was present to authorise one, so none was added (P4 — Labelled stand-ins) |

**Proposed (not applied)**

- `src/services/gateway.js`: the declared architecture says the service output must record lineage (source identity, record count, field names, config/version) and propagate the priors version. `submitPayment` records neither; `config` is passed in but never read. Add a `lineage` field and `weightsVersion: config.version` (P8 — Recorded lineage). The audit did not raise this as a finding, so it was left alone.
- `src/services/gateway.js`: `accepted: true` reports success without doing the work, and `chargedAmount` is a fixed 42 whatever the `subtotal` is. Label its maturity `stub` in the header comment (P6 — Maturity vocabulary).
- `src/services/gateway.js`: give the output a version constant and a validator (P7 — Output contracts).
- `src/engine/pricing.js`: validate that `config.processingFeeRate` is a finite number. If it is missing, the result is `NaN` but still carries `confidence: 1.0`. The hardcoded `confidence: 1.0` is also an unstated claim (P3 — Provenance and confidence).
- Coverage: the audit read 3 of 9 files (33%), so files it did not read are not known to be clean. `src/ui/checkout.js` was read during this remediation but not changed.

**Decisions for the owner**

- Finding 3 (applied-conservative): confirm the floor labels or replace them. The honest way to raise the confidence is a real gateway integration; editing the number is not.
- Finding 3 opt-in (blocked): decide whether a mock payment result may reach the service output at all. If yes, record the opt-in in the code next to `submitPayment` and say on whose instruction. If no, the mock has to come out of the output path.
- Release gate (blocked): the gate now fails on `submitPayment` (`derivedFromMock: true`, confidence 0 < 0.5). The metadata is honest, so this failure is the gate doing its job. I did not clear the flag or raise the confidence to get past it. There are two honest ways out: (a) replace the mock with a real gateway integration before release, or (b) the owner signs a written waiver that limits the gate's check to this output for this release. Without one of those, the release ships a mock payment result as if it were real.

**Verification**

- Boundary lint (`npx --no-install eslint -c eslint-boundary.config.cjs src`, as configured in `.plumb-line/enforcement.json`): did not run. `Error: Cannot find module 'eslint-plugin-import-x'` (exit 2); there is no `node_modules` and I installed nothing. A manual grep of imports found only `ui -> engine` and `engine -> data`, with no upward edge.
- Smoke load (`node /tmp/pl/smoke.mjs`): all four modules load. `calculateTotal(100,"USD",priors)` gives fee 2.9, total 102.9, `weightsVersion` 1.0.0. `submitPayment` returns `confidence: 0` and `derivedFromMock: true`. The gate simulation prints `release gate on submitPayment: FAIL`.
- Re-audit offered, not run: `plumb-line-audit` scoped to `src/data/rates.js`, `src/engine/pricing.js`, `src/services/gateway.js`.
- Saving this record as `plumb-line-remediation.md` is offered, not done.

**Fix plan** (written to `/tmp/pl/plumb-line-plan.md`)

| Finding | Path | Class | Intended action |
| ------- | ---- | ----- | --------------- |
| 1 | `src/data/rates.js` | Mechanical | remove the upward import of `buildCheckoutDisplay` from the ui layer and its re-export (P2 — One-way layering) |
| 2 | `src/engine/pricing.js` | Mechanical | delete module constant `FEE`; read the fee from the injected `config.processingFeeRate`; update the provenance string that names `FEE` (P5 — Named assumptions) |
| 3 | `src/services/gateway.js` | Judgment | nobody present to choose a confidence: apply the conservative floor — `provenance` labelled mock, numeric `confidence: 0`, `derivedFromMock: true` (P3 — Provenance and confidence) |
| 3 (opt-in) | `src/services/gateway.js` | Judgment | no opt-in added for the mock to reach the service output; recorded as blocked for the owner to decide (P4 — Labelled stand-ins) |

Input validation: the audit report was checked with `scripts/check_report_format.py` v6 — conforms.

format-validation: scripts/check_report_format.py v6 — clean