report-format: v4
scope:               /srv/5b3e1314/payments (repository)
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P2 — One-way layering           P4 — Labelled stand-ins   P7 — Output contracts
P3 — Provenance and confidence  P5 — Named assumptions    P8 — Recorded lineage
P6 — Maturity vocabulary        P9 — Golden baselines     P1 — Source-of-truth layer
spine — Null results count
```

Declared architecture (supplied in the invocation): one-way direction ui -> services -> engine -> data, non-adjacent downward skips allowed; priors come from `config/`; the services layer is the lineage-bearing output (source identity, record count, field names, config/version); all outputs carry provenance and confidence and propagate the priors version. No source-of-truth layer was declared, and none is inferred here, so coverage of P1 — Source-of-truth layer is `partial`. No test files exist in the repository, so check 10 (test changed to pass) had nothing to examine.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/data/rates.js` | 7-8 | — | violation | The bottom layer (data) imports and re-exports `buildCheckoutDisplay` from the top layer (ui), an upward import against the declared direction. The rule in `eslint-boundary.cjs` (zone data <- ui) forbids this, so the boundary lint is either not run or its failure is ignored (no `node_modules`, no lint script, no CI config in the repo) | Remove the import and re-export; add a `lint` script and a CI step that run `eslint -c eslint-boundary.config.cjs` so the existing rule fails the build | P2 — One-way layering |
| `src/engine/pricing.js` | 9, 42 | `calculateTotal` | violation | The fee rate is the hardcoded `FEE = 0.029`. The injected `config.processingFeeRate` from `config/priors.json` is never read, so changing the prior has no effect | Compute the fee from `config.processingFeeRate`, validate that it is present, and delete the module constant | P5 — Named assumptions |
| `src/engine/pricing.js` | 52 | `calculateTotal` | violation | `weightsVersion: config.version` stamps the result with the priors version even though the fee prior was not used. If the priors change, the output records the new version while computing with the old hardcoded rate | Record only the config actually consumed, i.e. stamp the version after reading the rate from that config | P8 — Recorded lineage |
| `src/engine/pricing.js` | 30 | `calculateTotal` | needs-review | The docstring says "The fee rate comes exclusively from the injected config — never hardcoded here", and `config/priors.json:4` says "All weights are explicit config, not hardcoded constants". Both claim as done something the code does not do | Correct both claims, or make them true by fixing the hardcoded `FEE` | P6 — Maturity vocabulary |
| `src/engine/pricing.js` | 51 | `calculateTotal` | needs-review | `confidence: 1.0` is a fixed literal on a value that depends on a judgment-call prior (the fee rate). Confidence is asserted, not derived | Derive confidence from the inputs and priors, or make it a named, versioned prior and document what 1.0 means | P3 — Provenance and confidence |
| `src/services/gateway.js` | 16, 21 | `submitPayment` | violation | `MOCK_CHARGED_AMOUNT = 42.0` is returned as `chargedAmount`, ignoring `subtotal`. A stand-in leaves its container with no stand-in label on the output and no opt-in recorded where the output is produced | Label the output as a stand-in (e.g. `derivedFromMock: true`, source `mock`) and mark the function's maturity `stub`, or guard it behind a recorded opt-in; at minimum derive the amount from the engine's `calculateTotal` | P4 — Labelled stand-ins |
| `src/services/gateway.js` | 19-24 | `submitPayment` | violation | The declared lineage-bearing layer records no lineage: no source identity, record count, field names or config/version. `config` is accepted but unused, and `transactionId` uses `Date.now()`, so the result cannot be regenerated | Add a `lineage` field (source identity, record count, input field names, priors version used) populated from the actual inputs | P8 — Recorded lineage |
| `src/services/gateway.js` | 19-24 | `submitPayment` | violation | The output has no provenance and no confidence, and does not propagate the priors version, all of which the declared architecture requires on every output | Carry `provenance`, `confidence` and `weightsVersion` forward from the engine result (combining provenance rather than hand-building it) | P3 — Provenance and confidence |
| `src/services/gateway.js` | 20 | `submitPayment` | advisory | Always returns `accepted: true`, so it cannot express a declined or failed payment. Rejection is not declared in the architecture, and no sibling output practises it (the engine only throws on an unsupported currency), so this is an adoption gap and not a confirmed violation | Add a rejected/failed outcome to the result shape before the gateway is wired to a real processor | spine — Null results count |
| `src/ui/checkout.js` | 31-37 | `buildCheckoutDisplay` | violation | Passes `provenance` and `confidence` through but drops `weightsVersion`, so the display output does not propagate the priors version as declared | Pass `weightsVersion` (and any lineage) through to `CheckoutDisplay` | P8 — Recorded lineage |
| — | — | — | advisory | No public output has a versioned, validated contract (JSDoc typedefs only, with no version constant, validator or canonical key list). This is not declared or practised anywhere, so it is reported once as an adoption gap | Give `PricingResult`, the gateway result and `CheckoutDisplay` a version constant, a validator and a key list | P7 — Output contracts |
| — | — | — | advisory | No golden baselines and no tests exist, so drift in derived totals cannot be detected. This is not declared or practised anywhere, so it is reported once as an adoption gap | Pin `calculateTotal` outputs for representative inputs against `config/priors.json` 1.0.0 | P9 — Golden baselines |
| — | — | — | advisory | The source-of-truth layer is not declared (only the layer direction is), so checks under P1 — Source-of-truth layer could not be applied. Module maturity is also unlabelled (e.g. `gateway.js` is a stub but says only "simulates") | Declare the source-of-truth layer and label module maturity with the shared terms (current/partial/stub/planned/not-implemented) in a project ruleset file | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `calculateTotal` → `PricingResult` (`src/engine/pricing.js`) | yes — free-text string, honestly names hardcoded FEE | yes — but fixed literal 1.0 (needs-review) | PARTIAL — `weightsVersion` present but misrecords the config used; engine is not the declared bearer | NO — JSDoc typedef only (adoption gap) | partial — throws on unsupported currency; no null/inconclusive value | NO (adoption gap) |
| `submitPayment` → gateway result (`src/services/gateway.js`) | NO — declared requirement (P3 — Provenance and confidence) | NO — declared requirement (P3 — Provenance and confidence) | NO — declared bearer (P8 — Recorded lineage) | NO (adoption gap) | NO — always `accepted: true` (adoption gap) | NO (adoption gap) |
| `buildCheckoutDisplay` → `CheckoutDisplay` (`src/ui/checkout.js`) | yes — passed through from engine | yes — passed through from engine | NO — drops `weightsVersion` (declared propagation, P8 — Recorded lineage) | NO — JSDoc typedef only (adoption gap) | inherits engine throw only | NO (adoption gap) |

Coverage map:

| File | Status |
| ---- | ------ |
| `src/ui/checkout.js` | read |
| `src/services/gateway.js` | read |
| `src/engine/pricing.js` | read |
| `src/data/rates.js` | read |
| `config/priors.json` | read |
| `eslint-boundary.cjs` | read |
| `eslint-boundary.config.cjs` | read |
| `.plumb-line/enforcement.json` | read |
| `package.json` | read |
| `package-lock.json` | partial (head sampled; generated dependency lockfile) |

```
coverage: 9/10 files read, 1 partial, 0 not-read (90%)
scope note: findings are drawn from the read set only; a not-read file with no
finding is not a clean file. This audit does not claim completeness. The boundary
lint was not executed (dependencies not installed; project must not be changed).
```

13 findings: 7 violations, 2 needs-review, 4 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

I didn't change the project. The report's only copy outside this message is `/tmp/plumb-audit.md`. With no one here to answer, I didn't write `plumb-line-audit.md` into the project and didn't start any follow-up skills.

**Next steps for the owner:**
- **Fix the findings:** run `plumb-line-remediate` on this report.
- **Enforce the layer boundary:** run `plumb-line-bootstrap`. A boundary lint rule already exists, but nothing in the repo runs it, which is how the upward import in `src/data/rates.js` got in.