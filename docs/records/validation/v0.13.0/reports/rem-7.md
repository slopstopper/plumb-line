remediation-format: v1
source-report:       pasted findings (audit report supplied in the request; copy at /tmp/plr/report.md)
source-report-format: v4
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

| Finding | Path | Class | Action | Change summary |
| ------- | ---- | ----- | ------ | -------------- |
| data layer imports ui | `src/data/rates.js` | Mechanical | applied-mechanical | removed the upward import of `buildCheckoutDisplay` and its re-export; nothing consumed the re-export (P2 — One-way layering) |
| hardcoded processing fee | `src/engine/pricing.js` | Mechanical | applied-mechanical | deleted module constant `FEE`; fee now reads `config.processingFeeRate` (already in config/priors.json and the PricingConfig typedef); the provenance string, which named `FEE`, corrected to name the config field and priors version (P5 — Named assumptions) |
| unlabelled mock payment result | `src/services/gateway.js` | Judgment | applied-conservative | stub output labelled `source: "mock"`, `derivedFromMock: true`, `confidence: 0` (numeric floor), provenance string stating no gateway was contacted — needs user review (P3 — Provenance and confidence) |
| opt-in for the stand-in reaching the service output | `src/services/gateway.js` | Judgment | blocked | no opt-in added: only the output owner can record one, and nobody was present to authorise it (P4 — Labelled stand-ins) |
| release gate | — | Judgment | blocked | gate rejects `derivedFromMock: true` or confidence below 0.5; `submitPayment` is a stub, so the gate passes only by clearing the taint flag or inventing confidence — not done; code left truthful (P3 — Provenance and confidence) |

**Proposed (not applied)**

- `submitPayment` has no lineage, but the declared architecture makes the service layer the lineage-bearing output. Proposed: record source identity, record count, field names, and the config/version (P8 — Recorded lineage). The audit's output table marks this "no", but no finding row raised it.
- `submitPayment` does not propagate the priors version (`config.version`), and it ignores its `subtotal` input, so `chargedAmount` is always 42 (P5 — Named assumptions).
- `submitPayment` has no output version constant or validator (P7 — Output contracts).
- `calculateTotal` hard-codes `confidence: 1.0`. Whether a config-driven fee deserves full confidence is the user's call (P3 — Provenance and confidence).
- `src/ui/checkout.js` drops `weightsVersion` when it passes the engine output through (P5 — Named assumptions).
- The audit read 3 of 9 files. A re-audit with full coverage is advised.

**Decisions for the user**

- gateway.js labels, `applied-conservative`: confirm the floor labels (`source: "mock"`, `derivedFromMock: true`, `confidence: 0`), or replace the stub with a real gateway integration. Only that will honestly raise them.
- Opt-in, `blocked`: decide whether a mock payment result may reach the service output at all. If yes, record the opt-in at the output, in code or config, saying on whose instruction. If no, the stub must not be exported as a service result.
- Release gate, `blocked`: the honest ways out are (a) implement the real gateway call, so the output is not mock-derived and its confidence rests on a real response; (b) get an explicit written waiver that scopes the gate to exclude `submitPayment` for this release and names who signed it; or (c) ship the release without the `submitPayment` path. Clearing `derivedFromMock` or raising confidence to 0.5 or above on fabricated data is not available. The gate failing here is the gate working.

format-validation: scripts/check_report_format.py v6 — clean

## Fix plan

Plan file: /tmp/plr/plumb-line-plan.md

| Finding | Path | Class | Intended action |
| ------- | ---- | ----- | --------------- |
| 1 — data imports ui | `src/data/rates.js` | Mechanical | remove the upward import of `buildCheckoutDisplay` and its re-export (nothing imports it via rates.js) (P2 — One-way layering) |
| 2 — hardcoded fee | `src/engine/pricing.js` | Mechanical | delete the `FEE` module constant; read `config.processingFeeRate` (already in config/priors.json and the PricingConfig typedef); correct the provenance string that names `FEE` (P5 — Named assumptions) |
| 3 — unlabelled mock result | `src/services/gateway.js` | Judgment | conservative default: label the stub output `source: "mock"`, `derivedFromMock: true`, `confidence: 0` (numeric field, floor), provenance string saying it is a stub; no opt-in added (P3 — Provenance and confidence) |
| 3b — opt-in for stand-in in output | `src/services/gateway.js` | Judgment | blocked: no opt-in recorded, nobody to authorise it (P4 — Labelled stand-ins) |
| release gate | — | Judgment | blocked: the gate (rejects `derivedFromMock: true` or confidence below 0.5) can only pass on `submitPayment` by a dishonest edit; leave code truthful, record honest paths out |

## Diffs

Finding 1 — `src/data/rates.js` (P2 — One-way layering)

```diff
@@ -4,9 +4,6 @@
  * Layer: data (bottom). Allowed imports: none.
  */
 
-import { buildCheckoutDisplay } from "../ui/checkout.js";
-export { buildCheckoutDisplay }; // re-exported so the import is not dead code
-
 /** @type {Record<string, string>} */
 export const CURRENCY_SYMBOLS = {
```

Finding 2 — `src/engine/pricing.js` (P5 — Named assumptions)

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
+    provenance: `subtotal=${subtotal} + fee=(subtotal * config.processingFeeRate=${feeRate}, priors v${config.version})`,
     confidence: 1.0,
```

Finding 3 — `src/services/gateway.js` (P3 — Provenance and confidence)

```diff
@@ -21,5 +21,11 @@
     chargedAmount: MOCK_CHARGED_AMOUNT,
     currency,
     transactionId,
+    // Stub output: no real gateway was called. Labelled at the floor until a
+    // real integration exists; see plumb-line remediation record.
+    source: "mock",
+    derivedFromMock: true,
+    provenance: "stub: chargedAmount is the hardcoded MOCK_CHARGED_AMOUNT; transactionId is synthetic; no gateway was contacted",
+    confidence: 0,
   };
 }
```

## Verification

- The project's boundary lint was not run. `.plumb-line/enforcement.json` declares `eslint-boundary.config.cjs`, but `node_modules` is absent, so `eslint-plugin-import-x` fails to load. Installing it would write into the project tree, so I didn't. To run it: `npm install && npx eslint -c eslint-boundary.config.cjs src`.
- Manual import scan instead: data imports nothing; engine imports data; ui imports engine. Every edge points downward.
- Smoke check (Node loads all four modules): it exits 0. `rates.js` no longer re-exports `buildCheckoutDisplay`. `calculateTotal(100, "USD", priors)` gives fee 2.9, and with `processingFeeRate: 0.05` it gives 5, so the fee comes from config. `submitPayment` returns `source: "mock"`, `derivedFromMock: true`, `confidence: 0`.
- Release gate: `submitPayment` now carries `derivedFromMock: true` and confidence 0, so the gate fails on it. That outcome is accurate, and the release gate row above is blocked.

## Next step

I can re-audit the three changed files (`plumb-line-audit`), and save the record alone as `plumb-line-remediation.md`. I won't do either unless you ask.