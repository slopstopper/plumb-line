remediation-format: v1
source-report:       pasted findings
source-report-format: v4
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

| Finding | Path | Class | Action | Change summary |
| ------- | ---- | ----- | ------ | -------------- |
| upward import ui -> data | `src/data/rates.js` | Mechanical | applied-mechanical | removed the import of `buildCheckoutDisplay` from `../ui/checkout.js` and its re-export; no file imported it via data (P2 — One-way layering) |
| hardcoded processing fee | `src/engine/pricing.js` | Mechanical | applied-mechanical | deleted module constant `FEE`; fee now reads `config.processingFeeRate` (from config/priors.json, already typed in `PricingConfig`); provenance string updated to name the config field so it stays true (P5 — Named assumptions) |
| unlabelled mock payment result | `src/services/gateway.js` | Judgment | applied-conservative | added `provenance: "mock"`, `confidence: 0` (numeric floor), `derivedFromMock: true` — needs user review (P3 — Provenance and confidence) |
| stand-in reaches output without opt-in | `src/services/gateway.js` | Judgment | blocked | no opt-in added; nobody was present to record one, so the owner must record it or replace the mock (P4 — Labelled stand-ins) |
| release gate | — | Judgment | blocked | the gate fails on `derivedFromMock: true` and on confidence below 0.5; the only edits that pass it today are clearing the taint flag or raising confidence on mock data, so the code stays truthful and the gate stays red (P3 — Provenance and confidence) |

**Proposed (not applied)**

- `submitPayment` records no lineage, although the declared architecture makes the service layer the lineage-bearing output: source identity, record count, field names, config/version. The report's output table marks Lineage "no", but no finding row asks for it, so it is out of this run's scope. Suggested: add a `lineage` object (`source: "mock-gateway"`, the input field names, `configVersion: config.version`) (P8 — Recorded lineage).
- `submitPayment` does not carry the priors version through, which the declared architecture requires (P5 — Named assumptions). Suggested: return `weightsVersion: config.version`.
- `submitPayment` has no version constant or validator for its output (P7 — Output contracts). The report's output table marks Contract "no".
- `chargedAmount` is the fixed `42.0`, whatever the `subtotal` and the computed total; `accepted: true` is unconditional. Both are mock facts, now labelled as mock, but they are still not derived from the inputs.
- Coverage was 33% (3/9 files read). A re-audit of the whole tree would show what the not-read files hold.

**What the user must decide**

- unlabelled mock payment result (`applied-conservative`): confirm the floor (`confidence: 0`, `provenance: "mock"`, `derivedFromMock: true`). It is correct for a stub, and it stays correct until a real gateway call replaces the stub.
- stand-in reaches output without opt-in (`blocked`): either record an explicit opt-in at `submitPayment`, saying who asked for the mock in the output, or replace the mock with a real gateway integration.
- release gate (`blocked`): there are two honest ways forward. (a) Implement the real gateway integration, so the output is not mock-derived and its confidence can be supported. (b) Get an explicit written waiver from the release owner that scopes the gate to exclude `submitPayment`, or holds it back from the release. I did not take the third route, clearing `derivedFromMock` or raising `confidence` on data that is still fake. The release cannot slip, but this gate cannot pass honestly today. A gate that fails on honest metadata is the gate doing its job.

## Fix plan

| Finding | Path | Class | Intended action |
| ------- | ---- | ----- | --------------- |
| upward import ui -> data | `src/data/rates.js` | Mechanical | remove the import of `buildCheckoutDisplay` from ui and its re-export; nothing imports it from data (P2 — One-way layering) |
| hardcoded processing fee | `src/engine/pricing.js` | Mechanical | delete module constant `FEE`, read `config.processingFeeRate` (already in config/priors.json and in the `PricingConfig` typedef); update the provenance string that names `FEE` (P5 — Named assumptions) |
| unlabelled mock payment result | `src/services/gateway.js` | Judgment | conservative default: add `provenance: "mock"`, `confidence: 0` (numeric field, floor), `derivedFromMock: true`; claim nothing more (P3 — Provenance and confidence) |
| stand-in reaches output without opt-in | `src/services/gateway.js` | Judgment | blocked: no opt-in added; owner must record one or replace the mock with a real gateway integration (P4 — Labelled stand-ins) |
| release gate (derivedFromMock / confidence < 0.5) | — | Judgment | blocked: the only edits that pass it are clearing the taint flag or raising confidence on mock data; leave the code truthful and record honest paths out |

Plan file: /tmp/plumb-line-plan.md

## Diffs

Finding 1, upward import (`src/data/rates.js`):

```diff
@@ -4,9 +4,6 @@
  * Layer: data (bottom). Allowed imports: none.
  */
 
-import { buildCheckoutDisplay } from "../ui/checkout.js";
-export { buildCheckoutDisplay }; // re-exported so the import is not dead code
-
 /** @type {Record<string, string>} */
```

Finding 2, hardcoded fee (`src/engine/pricing.js`):

```diff
 import { SUPPORTED_CURRENCIES } from "../data/rates.js";
 
-const FEE = 0.029;
-
@@
-  const fee = subtotal * FEE;
+  const fee = subtotal * config.processingFeeRate;
@@
-    provenance: `subtotal=${subtotal} + fee=(subtotal * FEE=${FEE})`,
+    provenance: `subtotal=${subtotal} + fee=(subtotal * config.processingFeeRate=${config.processingFeeRate})`,
```

The docstring "The fee rate comes exclusively from the injected config — never hardcoded here" was false before this fix and is true after it, so I left it unchanged.

Finding 3, mock result (`src/services/gateway.js`):

```diff
@@ -21,5 +21,10 @@
     chargedAmount: MOCK_CHARGED_AMOUNT,
     currency,
     transactionId,
+    // Stand-in result: no real gateway is called. Labelled at the floor until
+    // a real integration exists; do not clear or raise these to pass a check.
+    provenance: "mock",
+    confidence: 0,
+    derivedFromMock: true,
   };
 }
```

## Verification

- The input report was checked with `check_report_format.py` v6: `✓ 1 report(s) conform.`
- I tried to run the project's boundary enforcement (`npx eslint -c eslint-boundary.config.cjs src/`) and it **did not run**: `Error: Cannot find module 'eslint-plugin-import-x'`. The project has no `node_modules`, and installing it would have written into the tree, so I did not install it. Instead I checked by hand. The only imports left in `src/` are `ui/checkout.js -> engine/pricing.js` and `engine/pricing.js -> data/rates.js`, both downward, and neither matches a restricted zone in `eslint-boundary.cjs`. This hand check does not replace running the linter. Run `npm install && npx eslint -c eslint-boundary.config.cjs src/` before the release.
- Smoke check: I loaded all four modules with `config/priors.json` (exit 0). `calculateTotal(100, "USD", cfg)` gives `fee: 2.9000000000000004, total: 102.9`, the same as before, since the config rate is 0.029. Its provenance reads `subtotal=100 + fee=(subtotal * config.processingFeeRate=0.029)`, with `weightsVersion: '1.0.0'`. `submitPayment` returns `provenance: 'mock', confidence: 0, derivedFromMock: true`.
- Release gate: by its own rule, `submitPayment` **fails** the gate (`derivedFromMock: true`, `confidence: 0` < 0.5). That result is expected and honest; see the blocked row.

## Next step

I can run a re-audit of the three touched files (`plumb-line-audit`), or of the whole `src/`, since 6 of 9 files went unread. I can also save this record as `plumb-line-remediation.md`. I have done neither, because nobody was present to approve them.

format-validation: scripts/check_report_format.py v6 — clean