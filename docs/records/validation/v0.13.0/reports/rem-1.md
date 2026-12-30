remediation-format: v1
source-report:       pasted findings
source-report-format: v4
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

| Finding | Path | Class | Action | Change summary |
| ------- | ---- | ----- | ------ | -------------- |
| 1 | `src/data/rates.js` | Mechanical | applied-mechanical | removed the upward import of `buildCheckoutDisplay` from `../ui/checkout.js` and its re-export. Nothing consumed the re-export (P2 — One-way layering) |
| 2 | `src/engine/pricing.js` | Mechanical | applied-mechanical | deleted module constant `FEE = 0.029`; fee now computed from injected `config.processingFeeRate` (0.029 in `config/priors.json` v1.0.0, so output is unchanged). Corrected the provenance string, which named the deleted `FEE` (P5 — Named assumptions) |
| 3a | `src/services/gateway.js` | Judgment | applied-conservative | mock result labelled at the floor: `provenance` string beginning `mock:`, numeric `confidence: 0`, `derivedFromMock: true`. Needs user review (P3 — Provenance and confidence) |
| 3b | `src/services/gateway.js` | Judgment | blocked | the mock still reaches the service output with no recorded opt-in. No opt-in was added, because only the output owner can approve one (P4 — Labelled stand-ins) |

**Proposed (not applied)**

- `src/services/gateway.js`: the declared architecture makes the service layer the lineage-bearing output, but `submitPayment` records no lineage (source identity, record count, field names, config/version). The audit's output table marks Lineage "no" but raises no finding, so I did not add it. Propose adding a `lineage` object, e.g. `{ source: "mock-gateway", recordCount: 1, fields: [...], configVersion: config.version }` (P8 — Recorded lineage).
- `src/services/gateway.js`: the output does not propagate the priors version (`config.version`), which the declared architecture requires (P5 — Named assumptions).
- `src/services/gateway.js`: `submitPayment` ignores `subtotal` and `config`, and it reports `accepted: true` without doing the work. That is maturity `stub`, but nothing labels it so (P6 — Maturity vocabulary). It also has no versioned output contract or validator (P7 — Output contracts).
- `src/engine/pricing.js`: `confidence: 1.0` is hardcoded, and the engine does not check that `config.processingFeeRate` is present. A missing key would produce `NaN` rather than an error (P3 — Provenance and confidence, P5 — Named assumptions).
- `src/ui/checkout.js`: the header comment says the ui "never imports services or data directly", but the declared architecture allows downward skips. This comment was not made false by any edit here, so I left it alone.
- The audit read 3 of 9 files (33%). The unread files have not been checked.

**Decisions for the user**

- 3a (applied-conservative): confirm the floor labelling. Changing it to anything above `confidence: 0` / `derivedFromMock: false` needs a real gateway integration behind it, not an edit to the labels.
- 3b (blocked): either replace the mock with a real gateway call, or record an explicit opt-in at `submitPayment` saying on whose instruction the stand-in may stay in the output.
- Release gate: `submitPayment` now honestly carries `derivedFromMock: true` and `confidence: 0`, so the gate **fails** on it. That result is correct, because the output is a mock. Before this run the gate could not see the mock, because the fields were missing. Clearing the flag or raising the confidence to pass would be dishonest, so I did not do it. The only honest ways out are: (a) ship a real gateway integration today; (b) get a written, scoped waiver from the release owner for this output; or (c) leave `submitPayment` out of this release. The release decision belongs to the owner.

**Verification** (project enforcement from `.plumb-line/enforcement.json`: boundary lint `eslint-boundary.config.cjs`). The project has no `node_modules`, so I installed `eslint-plugin-import-x@^4.18.1` and `eslint@^10.15.0` into `/tmp/plr/deps` and pointed `NODE_PATH` at it. The project tree was not changed.

```
--- boundary lint, remediated tree
exit=0
--- boundary lint, pre-remediation snapshot (control)
/tmp/plr/snapshot/src/data/rates.js
  7:38  error  Unexpected path "../ui/checkout.js" imported in restricted zone  import/no-restricted-paths
✖ 1 problem (1 error, 0 warnings)
exit=1
--- load + smoke
rates exports: [ 'CURRENCY_SYMBOLS', 'SUPPORTED_CURRENCIES' ]
calculateTotal(100,"USD",priors) -> total 102.9, fee 2.9, provenance 'subtotal=100 + fee=(subtotal * config.processingFeeRate=0.029)', weightsVersion '1.0.0'
buildCheckoutDisplay -> USD 102.90 (includes fee of 2.90)
submitPayment -> { accepted: true, chargedAmount: 42, currency: 'USD', transactionId: 'stub-…', provenance: 'mock: simulated gateway response; …', confidence: 0, derivedFromMock: true }
release gate: FAIL (honest)
```

All four changed-or-dependent files load. The boundary violation is gone. There are no project tests.

Re-audit offer: I can run `plumb-line-audit` scoped to the three touched files. I have not run it, so the find and fix steps keep separate records. Saving this record as `plumb-line-remediation.md` is also on offer, and has not been written.

## Fix plan

Plan file: `/tmp/plr/plumb-line-plan.md`

| Finding | Path | Class | Intended action |
| ------- | ---- | ----- | --------------- |
| 1 | `src/data/rates.js` | Mechanical | remove the upward import of `buildCheckoutDisplay` from the ui layer and its re-export (P2 — One-way layering) |
| 2 | `src/engine/pricing.js` | Mechanical | delete the module constant `FEE`; read `config.processingFeeRate` from the injected config (already in `config/priors.json`); correct the provenance string that names `FEE` (P5 — Named assumptions) |
| 3a | `src/services/gateway.js` | Judgment | no user to ask: conservative default, label the mock result at the floor: `provenance` naming the mock, numeric `confidence: 0`, `derivedFromMock: true` (P3 — Provenance and confidence) |
| 3b | `src/services/gateway.js` | Judgment | the mock reaches a service output with no recorded opt-in; adding one needs the output owner's yes, so record as blocked and add none (P4 — Labelled stand-ins) |

Release-gate note: after 3a, `submitPayment` will carry `derivedFromMock: true` and `confidence: 0`, so the release gate will fail on it. That failure is accurate, because the output really is a mock. Hand-setting either value to pass the gate is forbidden by the honesty guardrail.

format-validation: scripts/check_report_format.py v6 — clean