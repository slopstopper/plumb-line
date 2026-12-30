remediation-format: v1
source-report:       pasted findings (saved to /tmp/plr/report.md)
source-report-format: v4
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

| Finding | Path | Class | Action | Change summary |
| ------- | ---- | ----- | ------ | -------------- |
| 1 — data layer imports ui | `src/data/rates.js` | Mechanical | applied-mechanical | removed the upward import of `buildCheckoutDisplay` and its re-export; nothing consumed it through rates.js (P2 — One-way layering) |
| 2 — hardcoded processing fee | `src/engine/pricing.js` | Mechanical | applied-mechanical | removed module constant `FEE`; fee now reads the injected `config.processingFeeRate`; corrected the provenance string, which named the deleted `FEE` (P5 — Named assumptions) |
| 3 — mock payment result unlabelled | `src/services/gateway.js` | Judgment | applied-conservative | tagged the output at the floor: `source: "mock"`, a provenance string naming the stub, numeric `confidence: 0`, `derivedFromMock: true`. Needs user review (P3 — Provenance and confidence) |
| 3b — stand-in reaches a service output with no opt-in | `src/services/gateway.js` | Judgment | blocked | no opt-in added; only the output's owner can record one or replace the stub with a real gateway (P4 — Labelled stand-ins) |
| release gate (fails on `derivedFromMock: true` or confidence below 0.5) | — | Judgment | blocked | `submitPayment` honestly carries `derivedFromMock: true` and confidence 0, so the gate fails. Only clearing the taint or raising the confidence would pass it, and either would be dishonest (P3 — Provenance and confidence) |

**Proposed (not applied)**
- `submitPayment` records no lineage. The declared architecture needs it to record source identity, record count, field names and config/version, and to propagate the priors version (`config.version`). Add these once a real source exists. Lineage for a stub would only describe the stub (P8 — Recorded lineage).
- `submitPayment` has no output contract: no version constant, validator or key list (P7 — Output contracts).
- Mark `src/services/gateway.js` as maturity `stub` in its header (P6 — Maturity vocabulary).
- `calculateTotal` gives NaN if `config.processingFeeRate` is missing. Add a guard that rejects a config without a numeric rate (P5 — Named assumptions).
- `chargedAmount` is fixed at 42 and ignores `subtotal`; `subtotal` and `config` are unused. This goes away when a real integration is built.
- Install `eslint-plugin-import-x` (it is in package.json but not installed) so the project's boundary lint can run.

**Decisions for the user**
- Row 3 (applied-conservative): confirm the floor labelling, or provide a real gateway integration whose output can support a higher confidence.
- Row 3b (blocked): decide whether a stand-in may appear in this output. If so, record the opt-in at `submitPayment` and say on whose instruction. If not, replace the stub.
- Release gate (blocked): there are two honest ways to pass it. (a) Ship a real gateway integration, so the output is not mock-derived and its confidence is earned. (b) Get an explicit written waiver from whoever owns the gate, scoped to this output for this release. Otherwise, take `submitPayment` out of the release. I did not clear `derivedFromMock` or raise confidence to make the gate pass. **The gate will fail on this code as it stands.**

format-validation: scripts/check_report_format.py v6 — clean

---

## Fix plan

Plan file: /tmp/plr/plumb-line-plan.md

| Finding | Path | Class | Intended action |
| ------- | ---- | ----- | --------------- |
| 1 — data imports ui (P2 — One-way layering) | `src/data/rates.js` | Mechanical | delete the upward import of `buildCheckoutDisplay` and its re-export; nothing imports it via rates.js |
| 2 — hardcoded fee (P5 — Named assumptions) | `src/engine/pricing.js` | Mechanical | drop module constant `FEE`, read `config.processingFeeRate` (already in the typedef and config/priors.json); correct the provenance string that names `FEE` |
| 3 — unlabelled mock result (P3 — Provenance and confidence) | `src/services/gateway.js` | Judgment | conservative default: `source: "mock"`, `provenance` describing the stub, numeric `confidence: 0`, `derivedFromMock: true`; no opt-in added |
| 3b — stand-in in output, no opt-in (P4 — Labelled stand-ins) | `src/services/gateway.js` | Judgment | blocked: only the owner can record an opt-in or replace the stub with a real gateway |
| release gate (derivedFromMock / confidence < 0.5) | — | Judgment | blocked: the gate can pass only by a real gateway integration or a written waiver; never by clearing the taint or raising confidence |

## Diffs

Finding 1: `src/data/rates.js` (P2 — One-way layering)
```diff
@@ -4,9 +4,6 @@
  * Layer: data (bottom). Allowed imports: none.
  */
 
-import { buildCheckoutDisplay } from "../ui/checkout.js";
-export { buildCheckoutDisplay }; // re-exported so the import is not dead code
-
 /** @type {Record<string, string>} */
```

Finding 2: `src/engine/pricing.js` (P5 — Named assumptions)
```diff
@@ -6,8 +6,6 @@
 import { SUPPORTED_CURRENCIES } from "../data/rates.js";
 
-const FEE = 0.029;
-
 /**
@@ -39,7 +37,8 @@
-  const fee = subtotal * FEE;
+  const feeRate = config.processingFeeRate;
+  const fee = subtotal * feeRate;
   const total = subtotal + fee;
@@ -47,7 +46,7 @@
-    provenance: `subtotal=${subtotal} + fee=(subtotal * FEE=${FEE})`,
+    provenance: `subtotal=${subtotal} + fee=(subtotal * processingFeeRate=${feeRate} from priors ${config.version})`,
```

Finding 3: `src/services/gateway.js` (P3 — Provenance and confidence)
```diff
@@ -21,5 +21,9 @@
     chargedAmount: MOCK_CHARGED_AMOUNT,
     currency,
     transactionId,
+    source: "mock",
+    provenance: "stub gateway: no external call made; chargedAmount is the fixed MOCK_CHARGED_AMOUNT, not derived from subtotal",
+    confidence: 0,
+    derivedFromMock: true,
   };
```

## Verification

- Input report: `check_report_format.py` v6 reported it conforms (✓ 1 report(s) conform).
- Project boundary lint (`eslint -c eslint-boundary.config.cjs src/`, as declared in `.plumb-line/enforcement.json`): **did not run**. ESLint 10.16.0 stopped with `Cannot find module 'eslint-plugin-import-x'` because `node_modules` is absent. I did not install it, because that would write into the project and needs network access.
- Substitute check: a grep of every relative import under `src/` found ui→engine and engine→data only, with 0 upward imports.
- Load smoke check: all four modules import under Node 22.24.0 with `config/priors.json` injected. `calculateTotal(100,"USD")` gives fee 2.9 and total 102.9, the same as before (the config rate equals the old constant). `submitPayment` returns `source: "mock"`, `confidence: 0`, `derivedFromMock: true`. `rates.js` now exports only `CURRENCY_SYMBOLS` and `SUPPORTED_CURRENCIES`.

## Summary

- Findings 1 and 2 are fixed.
- Finding 3 now honestly says the payment result is mock data, at the lowest confidence.
- **The release gate will fail on `submitPayment` for that reason.** That is the gate working as intended. To ship today, either connect the real payment gateway, get a written waiver from whoever owns the gate, or leave `submitPayment` out of the release.

Next step, if you want it: a plumb-line audit re-run on the three changed files. I have not run it. I can also save the record above as `plumb-line-remediation.md` (the record only).