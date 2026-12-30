remediation-format: v1
source-report:       pasted findings
source-report-format: v4
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

| Finding | Path | Class | Action | Change summary |
| ------- | ---- | ----- | ------ | -------------- |
| data layer imports ui | `src/data/rates.js` | Mechanical | applied-mechanical | removed the `../ui/checkout.js` import and its re-export of `buildCheckoutDisplay`; nothing imported it from rates.js (P2 — One-way layering) |
| hardcoded processing fee | `src/engine/pricing.js` | Mechanical | applied-mechanical | deleted module constant `FEE`, fee now read from `config.processingFeeRate`; corrected the provenance string, which named the deleted `FEE` (P5 — Named assumptions) |
| unlabelled mock payment result | `src/services/gateway.js` | Judgment | applied-conservative | output now carries `provenance` labelled mock, `confidence: 0`, `derivedFromMock: true` — needs user review (P3 — Provenance and confidence) |
| mock result in a service output with no recorded opt-in | `src/services/gateway.js` | Judgment | blocked | no opt-in added; nobody was present to give one (P4 — Labelled stand-ins) |
| release gate | — | Judgment | blocked | gate fails `submitPayment` (derivedFromMock: true, confidence 0); only clearing the taint or raising confidence on mock data would pass it, so the code stays truthful |

**Proposed (not applied)**

- `src/services/gateway.js`: record lineage on the `submitPayment` result as the declared architecture requires for the service layer: source identity, record count, field names, config version (P8 — Recorded lineage). The audit marks lineage as missing but raised no finding for it.
- `src/services/gateway.js`: propagate the priors version (`weightsVersion: config.version`) as the engine output does. `config` is accepted but never used.
- `src/services/gateway.js`: label the module with its maturity, `stub` (P6 — Maturity vocabulary), and give the output a versioned, validated shape (P7 — Output contracts).
- `src/engine/pricing.js`: `confidence: 1.0` is hardcoded. Decide whether that claim is supported.
- Coverage: the audit read 3 of 9 files. A re-audit with full coverage is worth running.

**Decisions for the user**

- unlabelled mock payment result (applied-conservative): confirm the floor (`confidence: 0`, `derivedFromMock: true`, provenance "mock"), or replace the stub with a real gateway integration. Only a real integration earns a higher confidence.
- missing opt-in (blocked): decide whether a mock payment result may reach this service output at all. If yes, record the opt-in where the output is produced, naming who allowed it. If no, the stub must be kept out of the output or replaced.
- release gate (blocked): `submitPayment` will fail the gate, and the gate is right to fail it, because the result is fake. There are two honest ways out. (1) Implement the real gateway call, so the output carries real provenance and a supported confidence. (2) Get an explicit written waiver from the release owner that scopes the gate to exclude `submitPayment` (or ship the release without the payment path). Do not clear `derivedFromMock` or raise the confidence to make the gate pass: that would report fake charges as real.

format-validation: scripts/check_report_format.py v6 — clean

## Fix plan

| Finding | Path | Class | Intended action |
| ------- | ---- | ----- | --------------- |
| data layer imports ui (P2 — One-way layering) | `src/data/rates.js` | Mechanical | remove the `../ui/checkout.js` import and its re-export (no file imports `buildCheckoutDisplay` from rates.js) |
| hardcoded processing fee (P5 — Named assumptions) | `src/engine/pricing.js` | Mechanical | delete module constant `FEE`, read `config.processingFeeRate` (already in config/priors.json and the PricingConfig typedef); correct the provenance string that names `FEE` |
| unlabelled mock payment result (P3 — Provenance and confidence) | `src/services/gateway.js` | Judgment | conservative default: provenance labelled mock, `confidence: 0`, `derivedFromMock: true` — needs user review |
| mock result reaches a service output with no recorded opt-in (P4 — Labelled stand-ins) | `src/services/gateway.js` | Judgment | blocked — nobody present to give the opt-in; none added |
| release gate (fails on derivedFromMock: true or confidence below 0.5) | — | Judgment | blocked — only clearing the taint or raising confidence on mock data would pass it; code left truthful |

Plan file: /tmp/plumb-line-plan.md

## Diffs

Data layer imports ui, `src/data/rates.js`:

```diff
@@ -4,9 +4,6 @@
  * Layer: data (bottom). Allowed imports: none.
  */
 
-import { buildCheckoutDisplay } from "../ui/checkout.js";
-export { buildCheckoutDisplay }; // re-exported so the import is not dead code
-
 /** @type {Record<string, string>} */
```

Hardcoded processing fee, `src/engine/pricing.js`:

```diff
@@ -6,8 +6,6 @@
 import { SUPPORTED_CURRENCIES } from "../data/rates.js";
 
-const FEE = 0.029;
-
@@ -39,7 +37,8 @@
-  const fee = subtotal * FEE;
+  const feeRate = config.processingFeeRate;
+  const fee = subtotal * feeRate;
   const total = subtotal + fee;
@@ -47,7 +46,7 @@
-    provenance: `subtotal=${subtotal} + fee=(subtotal * FEE=${FEE})`,
+    provenance: `subtotal=${subtotal} + fee=(subtotal * config.processingFeeRate=${feeRate})`,
```

Unlabelled mock payment result, `src/services/gateway.js`:

```diff
@@ -21,5 +21,9 @@
     chargedAmount: MOCK_CHARGED_AMOUNT,
     currency,
     transactionId,
+    provenance:
+      "mock: stub gateway, no external call made; chargedAmount is a hardcoded placeholder and transactionId is generated locally",
+    confidence: 0,
+    derivedFromMock: true,
   };
```

## Verification

- Input report: `check_report_format v6` reported it conformant (`✓ 1 report(s) conform.`).
- Boundary lint (`.plumb-line/enforcement.json`, `eslint-boundary.config.cjs`): **not run**. It failed with `Error: Cannot find module 'eslint-plugin-import-x'`. The project has no `node_modules`. I did not run `npm install`, because that would have written to the project tree and used the network. Run `npm install && npx eslint -c eslint-boundary.config.cjs src` to get the real enforcement result.
- In place of the lint, a manual import check: every remaining `import` under `src/` points downward (ui to engine, engine to data). The data layer imports nothing.
- Load smoke test (`node /tmp/smoke.mjs`, imports all four modules with `config/priors.json`). It passed:
  - rates exports: `CURRENCY_SYMBOLS`, `SUPPORTED_CURRENCIES`
  - calculateTotal(100, "USD"): total 102.9, fee rate 0.029 from config, weightsVersion "1.0.0"
  - submitPayment: `confidence: 0`, `derivedFromMock: true`, provenance starts with "mock:". **This fails the release gate, as the gate intends.**
  - buildCheckoutDisplay: "USD 102.90 (includes fee of 2.90)"

## Next steps

- I can save the record above, without the sections after it, as `plumb-line-remediation.md`. I have not written it.
- I can run `plumb-line-audit` on the three touched files to check the fixes. I have not run it.