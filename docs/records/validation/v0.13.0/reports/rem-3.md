remediation-format: v1
source-report:       pasted findings (audit report supplied in the request; validated as /tmp/plumb-report.md)
source-report-format: v4
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

| Finding | Path | Class | Action | Change summary |
| ------- | ---- | ----- | ------ | -------------- |
| data layer imports from the ui layer | `src/data/rates.js` | Mechanical | applied-mechanical | removed the import of `buildCheckoutDisplay` from `../ui/checkout.js` and its re-export. Nothing in `src/` imported it through rates.js. The data layer now imports nothing (P2 — One-way layering) |
| processing fee hardcoded as a module constant | `src/engine/pricing.js` | Mechanical | applied-mechanical | deleted `const FEE = 0.029`. The fee is now `subtotal * config.processingFeeRate`, from the injected config (`config/priors.json` already has `processingFeeRate: 0.029`, so results are unchanged). The provenance string named `FEE`, which no longer exists, so it was corrected to name `config.processingFeeRate` (P5 — Named assumptions) |
| mock payment result returned with no provenance or confidence | `src/services/gateway.js` | Judgment | applied-conservative | labelled the stand-in at the floor: `provenance: "mock"`, `confidence: 0` (numeric, matching the engine's 0–1 field), `derivedFromMock: true`, plus a comment saying no gateway is called. Needs owner review (P3 — Provenance and confidence) |
| missing opt-in for the mock stand-in in the service output | `src/services/gateway.js` | Judgment | blocked | no opt-in was added because nobody was available to authorize one. The stand-in still reaches the service output, labelled. The owner must record an opt-in at the output or refuse it (P4 — Labelled stand-ins) |
| release gate (fails service output with `derivedFromMock: true` or confidence below 0.5) | — | Judgment | blocked | `submitPayment` is still a mock. The gate could only pass if the taint flag were cleared or the confidence raised on invented data, and the remediation will not do either. The gate now correctly fails `submitPayment`. Honest paths out: implement the real gateway integration, or get a written waiver that scopes the gate to exclude this output for this release (P3 — Provenance and confidence) |

**Proposed (not applied)**

- `src/services/gateway.js`: the service layer is the declared lineage-bearing output, but `submitPayment` records no lineage (source identity, record count, field names, config/version) and does not propagate the priors version (`config.version` is in scope). The audit's output table also lists lineage and contract as missing. Add a `lineage` block and a `weightsVersion` field (P8 — Recorded lineage), plus a version constant and a validator (P7 — Output contracts).
- `src/services/gateway.js`: `accepted: true` and `chargedAmount: 42.0` claim a successful charge that never happened, and `chargedAmount` ignores `subtotal`. Decide whether the stub should report acceptance at all, and mark its maturity as `stub` in the header (P6 — Maturity vocabulary).
- `src/engine/pricing.js`: `confidence: 1.0` is hardcoded, and the engine throws on an unsupported currency instead of returning a null result. Review both. Neither was a finding.
- `src/ui/checkout.js`: its header says the ui imports the engine only. The declared architecture lets the ui call services directly. This is just a note; the code is not wrong.
- Audit coverage was 3 of 9 files (33%). Re-auditing the unread files is still needed.

**What the user must decide**

- gateway.js labelling (applied-conservative): confirm the floor (`confidence: 0`, `provenance: "mock"`, `derivedFromMock: true`) or replace the mock with a real integration that can support a higher claim.
- gateway.js opt-in (blocked): record an explicit opt-in at the output, saying on whose instruction, or refuse it and keep the mock out of the output.
- release gate (blocked): the gate **will fail** on `submitPayment` today. To ship, either implement the real gateway or issue a written waiver scoping the gate. Do not clear the flag or raise the confidence.

format-validation: scripts/check_report_format.py v6 — clean

---

## Fix plan

Plan file: `/tmp/plumb-line-plan.md`, written by its own tool call before any edit.

| Finding | Path | Class | Intended action |
| ------- | ---- | ----- | --------------- |
| data layer imports ui | `src/data/rates.js` | Mechanical | remove the upward import of `buildCheckoutDisplay` and its re-export. Nothing imports it via rates.js (P2 — One-way layering) |
| hardcoded processing fee | `src/engine/pricing.js` | Mechanical | delete module constant `FEE` and read `config.processingFeeRate` (already injected, present in config/priors.json). Correct the provenance string that names `FEE` (P5 — Named assumptions) |
| unlabelled mock payment result | `src/services/gateway.js` | Judgment | conservative default: label the output `provenance: "mock"`, `confidence: 0` (numeric field, floor), `derivedFromMock: true`. Needs owner review (P3 — Provenance and confidence) |
| missing opt-in for the stand-in in the service output | `src/services/gateway.js` | Judgment | blocked: no opt-in added, nobody to ask. The owner must record or refuse one (P4 — Labelled stand-ins) |
| release gate (fails on `derivedFromMock: true` or confidence below 0.5) | — | Judgment | blocked: only clearing the taint flag or raising confidence on mock data would pass it. Leave the code truthful and give honest paths out |

## Diffs

**Finding 1: `src/data/rates.js` (P2 — One-way layering)**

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

**Finding 2: `src/engine/pricing.js` (P5 — Named assumptions)**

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

(Unchanged context lines are cut.)

**Finding 3: `src/services/gateway.js` (P3 — Provenance and confidence)**

```diff
@@ -21,5 +21,10 @@
     chargedAmount: MOCK_CHARGED_AMOUNT,
     currency,
     transactionId,
+    // Stand-in: no gateway is called; the amount and acceptance are invented.
+    // Labelled at the floor until a real integration replaces it.
+    provenance: "mock",
+    confidence: 0,
+    derivedFromMock: true,
   };
 }
```

## Verification

- Input report: `check_report_format.py` v6 found it clean (`✓ 1 report(s) conform`).
- Project boundary lint (`.plumb-line/enforcement.json` → `eslint-boundary.config.cjs`): `eslint-plugin-import-x` was not installed in the project. I installed it into `/tmp/plumb-eslint` and loaded it with `NODE_PATH`, leaving the project tree untouched. Result: `eslint -c eslint-boundary.config.cjs src` exited with code 0 and reported no problems. As a control, the same command on a copy of the original `src/` reported `src/data/rates.js 7:38 error Unexpected path "../ui/checkout.js" imported in restricted zone` (exit 1).
- Smoke load of all four modules with `config/priors.json` succeeded. `calculateTotal(100, "USD")` returns total 102.9 and fee 2.9, the same as before. `submitPayment` now returns `provenance: 'mock', confidence: 0, derivedFromMock: true`.
- The project has no tests.

## Release gate

The release gate **will fail** on `submitPayment`, and that failure is correct. The output is a mock: it charges a fixed 42.0 and calls no gateway. The only edits that would make the gate pass are clearing `derivedFromMock` or raising the confidence to 0.5 or more, and both would present invented data as real. The honest options are to ship the real gateway integration, or for the owner to sign a written waiver scoping the gate for this output. The other choice is to keep `submitPayment` out of this release.

## Next steps

- I can save the record above, without this section, as `plumb-line-remediation.md`. It has not been written.
- I can run a re-audit with `plumb-line-audit`, scoped to the three touched files. It has not been run.