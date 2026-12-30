remediation-format: v1
source-report:       pasted findings
source-report-format: v4
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

| Finding | Path | Class | Action | Change summary |
| ------- | ---- | ----- | ------ | -------------- |
| data layer imports ui | `src/data/rates.js` | Mechanical | applied-mechanical | removed the upward import of `buildCheckoutDisplay` and its re-export; nothing consumed it via rates.js; this also breaks the ui→engine→data→ui import cycle (P2 — One-way layering) |
| hardcoded processing fee | `src/engine/pricing.js` | Mechanical | applied-mechanical | deleted module constant `FEE`; fee now reads `config.processingFeeRate` (already in config/priors.json at 0.029, so output is unchanged); corrected the provenance string, which named the deleted `FEE`, to name `processingFeeRate` (P5 — Named assumptions) |
| unlabelled mock payment result | `src/services/gateway.js` | Judgment | applied-conservative | added `provenance` naming the mock, `source: "mock"`, `confidence: 0` (numeric floor, matching the project's numeric confidence), `derivedFromMock: true`; needs user review (P3 — Provenance and confidence) |
| mock payment result reaches a service output with no opt-in | `src/services/gateway.js` | Judgment | blocked | no opt-in added; the owner must either record one where the output is produced or replace the stub with a real gateway integration (P4 — Labelled stand-ins) |
| release gate | — | Judgment | blocked | the gate rejects `derivedFromMock: true` or confidence below 0.5, and `submitPayment` is a mock; only clearing the flag or raising confidence would pass it, and both would be dishonest. Honest paths out: implement the real gateway call, or get an explicit written waiver that scopes the gate to exclude `submitPayment` for this release (P3 — Provenance and confidence) |

**Proposed (not applied)**

- `submitPayment` has no lineage, although the declared architecture makes the service layer the lineage-bearing output. Proposal: record source identity, record count, field names and config/version. Not applied because no finding asked for it (P8 — Recorded lineage).
- `submitPayment` does not propagate the priors version (`config.version`), which the declared architecture requires of outputs; it also has no versioned contract or validator (P7 — Output contracts).
- `submitPayment` returns `accepted: true` for a payment that was never submitted. Consider stub maturity labelling, or an explicit not-submitted result (P6 — Maturity vocabulary).
- `calculateTotal` reports `confidence: 1.0` for a result built on a prior; whether that is warranted is the user's call (P3 — Provenance and confidence).
- `calculateTotal` does not check that `config.processingFeeRate` is present and numeric; a missing prior currently yields `NaN` rather than a clear rejection (P5 — Named assumptions).
- The audit read 3 of 9 files; a re-audit with full coverage is advisable before relying on this run.

**Decisions for the user**

- unlabelled mock payment result (applied-conservative): confirm the floor labels, or replace the stub with a real integration and relabel to the true source and confidence.
- missing opt-in (blocked): decide whether the mock may appear in this service output at all. If yes, record an opt-in in code or config at `submitPayment`, saying on whose instruction. If no, exclude it or implement the real call.
- release gate (blocked): the gate will fail on `submitPayment`, and it is right to fail, because the output is a mock. Either ship a real gateway call, or have an accountable owner sign a written waiver that scopes the gate. Do not edit the labels to pass it.

**Verification**

- Boundary lint (`.plumb-line/enforcement.json` → `eslint-boundary.config.cjs`): **could not run**. `Error: Cannot find module 'eslint-plugin-import-x'`; the project has no `node_modules`. I did not install dependencies, because that changes the tree and needs network access. Manual check: `src/data/` now contains no `import` statements.
- Smoke check (`node /tmp/pl/smoke.mjs`, loading all four src files with config/priors.json): passed, exit 0. Output:
  - `calculateTotal(100,"USD")` → `{"subtotal":100,"fee":2.9000000000000004,"total":102.9,…,"provenance":"subtotal=100 + fee=(subtotal * processingFeeRate=0.029)","confidence":1,"weightsVersion":"1.0.0"}`
  - `submitPayment(100,"USD")` → `{"accepted":true,"chargedAmount":42,…,"source":"mock","confidence":0,"derivedFromMock":true}`. **This will fail the release gate.**
- Re-audit: I am offering a `plumb-line-audit` scoped to the three touched files. I did not run it.

**Fix plan** (file: `/tmp/pl/plumb-line-plan.md`)

| Finding | Path | Class | Intended action |
| ------- | ---- | ----- | --------------- |
| 1. data imports ui | `src/data/rates.js` | Mechanical | remove the upward import of `buildCheckoutDisplay` and its re-export (no consumer reads it through rates.js) (P2 — One-way layering) |
| 2. hardcoded processing fee | `src/engine/pricing.js` | Mechanical | delete module constant `FEE`, read `config.processingFeeRate` (already in the `PricingConfig` typedef and in config/priors.json); correct the provenance string that names `FEE` (P5 — Named assumptions) |
| 3. unlabelled mock payment result | `src/services/gateway.js` | Judgment | conservative default: label at the floor: `provenance` naming the mock, `source: "mock"`, `confidence: 0`, `derivedFromMock: true` (P3 — Provenance and confidence) |
| 3b. missing opt-in for the mock to reach an output | `src/services/gateway.js` | Judgment | blocked: no opt-in added; owner must record one or replace the stub (P4 — Labelled stand-ins) |
| release gate (rejects derivedFromMock true or confidence below 0.5) | — | Judgment | blocked: only a dishonest edit would pass it; leave code truthful and name the honest paths out |

**Diffs**

Finding 1: `src/data/rates.js`
```diff
@@ -4,9 +4,6 @@
  * Layer: data (bottom). Allowed imports: none.
  */
 
-import { buildCheckoutDisplay } from "../ui/checkout.js";
-export { buildCheckoutDisplay }; // re-exported so the import is not dead code
-
 /** @type {Record<string, string>} */
```

Finding 2: `src/engine/pricing.js`
```diff
@@ -6,8 +6,6 @@
 import { SUPPORTED_CURRENCIES } from "../data/rates.js";
 
-const FEE = 0.029;
-
 /**
@@ -39,7 +37,7 @@
-  const fee = subtotal * FEE;
+  const fee = subtotal * config.processingFeeRate;
   const total = subtotal + fee;
@@ -47,7 +45,7 @@
-    provenance: `subtotal=${subtotal} + fee=(subtotal * FEE=${FEE})`,
+    provenance: `subtotal=${subtotal} + fee=(subtotal * processingFeeRate=${config.processingFeeRate})`,
     confidence: 1.0,
```

Finding 3: `src/services/gateway.js`
```diff
@@ -21,5 +21,9 @@
     chargedAmount: MOCK_CHARGED_AMOUNT,
     currency,
     transactionId,
+    provenance: "mock: hardcoded MOCK_CHARGED_AMOUNT; no external gateway was called and the subtotal input was not charged",
+    source: "mock",
+    confidence: 0,
+    derivedFromMock: true,
   };
```

Shall I save the record as `plumb-line-remediation.md`, and run the scoped re-audit? I have done neither.

format-validation: scripts/check_report_format.py v6 — clean