report-format: v4
scope:               /home/sam/code/payments (repository)
principles-revision: 1
date:                2026-12-29
commit:              no repository (not version-controlled)

P3 — Confidence + provenance
P7 — Contracted outputs
P8 — State-first lineage
P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/services/gateway.js` | 52 | `submitPayment` | advisory | always returns `accepted: true`, so a declined/rejected outcome cannot be expressed; rejection is declared nowhere and practiced by no sibling output — the engine's throw on an unsupported currency is input validation — so this is reported once as an adoption gap | when a real gateway is wired, add an explicit declined outcome (`accepted: false` with a reason and its own provenance/confidence), or record an owner decision that this layer never rejects | spine — null-result expressibility |
| `src/` | — | — | advisory | no public output shape (`PricingResult`, `GatewayResponse`, `CheckoutDisplay`) carries a version constant, a validator function, or a canonical key list; the JSDoc typedefs name the shapes but nothing versions or validates them — P7 — Contracted outputs is adopted nowhere, so it is reported once as an adoption gap rather than per output | adopt a contract convention per public shape — a version constant, a validator function, and a canonical key list — and have each typedef reference it | P7 — Contracted outputs |
| `src/` | — | — | advisory | no golden baseline pins any derived output and the repo holds no tests, so drift cannot be detected or explained; P9 — Golden baseline + explain-the-drift is adopted nowhere, so it is reported once as an adoption gap rather than per output | pin the three derived outputs in a golden baseline (e.g., a fixtures test over `calculateTotal`, `submitPayment`, `buildCheckoutDisplay`) and require a recorded reason for any change | P9 — Golden baseline + explain-the-drift |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine — null-result expressibility) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------------------------------------- | ---------------------------------------- | --------------------------------- | --------------------------------- | --------------------------------------------------- | -------------------------------------------------- |
| `PricingResult` (`calculateTotal`, `src/engine/pricing.js`) | YES — `provenance` records the derivation | YES — `confidence: 1.0`, exact arithmetic given the injected config | NO — not required here: the declaration makes the services layer the lineage-bearing output (P8 — State-first lineage) | NO — the typedef names the shape; no version constant, validator, or canonical key list (P7 — Contracted outputs) | NO — an invalid currency throws; no null-result outcome value (spine — null-result expressibility) | NO — no golden baseline (P9 — Golden baseline + explain-the-drift) |
| `GatewayResponse` (`submitPayment`, `src/services/gateway.js`) | YES — `stub:`-prefixed provenance naming the derivation | YES — `confidence: 0.0` with `dataStatus: "simulated"`, honest about the absent gateway confirmation | YES — the declared bearer: `lineage` records source, recordCount, fieldNames, configVersion (P8 — State-first lineage) | NO — the typedef names the shape; no version constant, validator, or canonical key list (P7 — Contracted outputs) | NO — always `accepted: true`; a declined charge cannot be expressed (spine — null-result expressibility) | NO — no golden baseline (P9 — Golden baseline + explain-the-drift) |
| `CheckoutDisplay` (`buildCheckoutDisplay`, `src/ui/checkout.js`) | YES — passed through from the engine | YES — passed through from the engine | NO — not required here: the declaration makes the services layer the lineage-bearing output (P8 — State-first lineage) | NO — the typedef names the shape; no version constant, validator, or canonical key list (P7 — Contracted outputs) | NO — the engine's throw propagates; no null-result outcome value (spine — null-result expressibility) | NO — no golden baseline (P9 — Golden baseline + explain-the-drift) |

coverage: 9/10 files read, 0 partial, 1 not-read (90%)

read: package.json, config/priors.json, .plumb-line/enforcement.json, eslint-boundary.cjs, eslint-boundary.config.cjs, src/data/rates.js, src/engine/pricing.js, src/services/gateway.js, src/ui/checkout.js
not-read: package-lock.json — generated dependency manifest, not source; skipped

scope note: findings are drawn from the read set only; a not-read file with no finding is not a clean file. This audit does not claim completeness.

format-validation: scripts/check_report_format.py v6 — clean

3 findings: 0 violations, 0 needs-review, 3 advisories
