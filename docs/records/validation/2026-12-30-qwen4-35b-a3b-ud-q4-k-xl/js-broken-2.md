report-format: v4
scope:               repository
principles-revision: 1
date:                2026-12-29
commit:              no repository (not version-controlled)

P1 — Source-truth layer       P2 — One-way layering        P3 — Confidence + provenance
P4 — Quarantined fakery       P5 — Injectable priors       P7 — Contracted outputs
P8 — State-first lineage      P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/data/rates.js` | 7–8 | — | violation | upward import of `../ui/checkout.js` into the data layer, re-exported only to avoid a dead-code warning — against the declared direction ui -> services -> engine -> data, the file's own "Allowed imports: none" header, and the boundary rule that makes it an error; it also closes a cycle data -> ui -> engine -> data | remove the import and re-export; the data layer must not depend on ui | P2 — One-way layering |
| `package.json` | — | — | violation | boundary tooling exists (`.plumb-line/enforcement.json` registers `eslint-boundary.cjs`) but is wired to nothing — no lint script, no CI, no hooks — and the `src/data/rates.js` upward import sits in the tree unrejected against a rule declared at error level | add a lint script and run the boundary rule in CI and pre-commit so the declared direction is enforced by tooling | P2 — One-way layering |
| `src/engine/pricing.js` | 9, 42, 50 | `calculateTotal` | violation | the fee prior is hardcoded as `const FEE = 0.029`; the declared injection point `config.processingFeeRate` (config/priors.json v1.0.0) is never read and the result's `provenance` string bakes in the constant — contradicting the module typedef, the docstring "never hardcoded here", and priors.json's own description | read the fee rate from `config.processingFeeRate` and drop the module constant | P5 — Injectable priors |
| `src/services/gateway.js` | 19–24 | `submitPayment` | violation | the declared lineage-bearing service output records no lineage: no source identity, no record count, no field names, no config/version; the injected `config` parameter is unused | record the reproduction inputs — source identity, record count, field names, config/version — on the returned object | P8 — State-first lineage |
| `src/services/gateway.js` | 19–24 | `submitPayment` | violation | the output carries no provenance, no confidence, and no priors version, against the declared rule that outputs carry provenance and confidence and propagate the priors version | attach provenance and confidence to the result and propagate `config.version` | P3 — Confidence + provenance |
| `src/services/gateway.js` | 16, 19–24 | `submitPayment` | violation | the mock charged amount 42.0 and the `stub-` transaction id are returned as the service output with no value-level marker; the `MOCK_` constant name and the "simulates" doc comment do not travel with the value, so a consumer cannot tell the stub from a real receipt | mark the output as mock (e.g. a `derivedFromMock` flag) or gate the stub behind an explicit opt-in | P4 — Quarantined fakery |
| `src/services/gateway.js` | 20 | `submitPayment` | advisory | can only return `accepted: true` — no rejection or null path; rejection is declared nowhere and the only refusal in the repo is the engine's input-validation throw, so this is reported once as an adoption gap under the spine calibration | give the service a rejection outcome (e.g. `accepted: false` with a reason) once rejection is adopted | spine — null-result expressibility |
| `src/ui/checkout.js` | 31–37 | `buildCheckoutDisplay` | violation | the output drops the engine's `weightsVersion`, so the ui output no longer propagates the priors version as declared | pass `weightsVersion` through alongside the provenance and confidence passthrough | P5 — Injectable priors |
| — | — | — | advisory | adoption gap: no public output ships a versioned, validated contract — no version constant, no validator, no canonical key list anywhere; JSDoc typedefs document shapes but enforce nothing | adopt a contract convention (version constant + validator + canonical key list) for public outputs | P7 — Contracted outputs |
| — | — | — | advisory | adoption gap: no golden baseline pins any derived output, so drift in the fee calculation or currency data cannot be detected or explained | pin a baseline for key derived outputs and require a recorded explanation for any drift | P9 — Golden baseline + explain-the-drift |

| Output | Provenance | Confidence | Lineage | Contract | Null-expressible | Baseline |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `calculateTotal` — `src/engine/pricing.js` | yes — `provenance` string records the derivation, though it names the hardcoded `FEE` rather than the injected prior | yes — `confidence` field, though pinned at 1.0 | partial — `provenance` + `weightsVersion` only; no source identity, record count, or field names; the engine is not the declared lineage bearer | NO — JSDoc typedef only; no version constant, validator, or key list | yes — throws on unsupported currency | NO — no golden baseline; P9 — Golden baseline + explain-the-drift adopted nowhere (advisory above) |
| `submitPayment` — `src/services/gateway.js` | NO — declared requirement for outputs unmet | NO — declared requirement unmet | NO — declared lineage bearer (P8 — State-first lineage); records no source identity, record count, field names, or config/version | NO — plain object literal; no version constant, validator, or key list | NO — only `accepted: true`; no rejection path (spine — null-result expressibility; adoption gap) | NO — no golden baseline anywhere |
| `buildCheckoutDisplay` — `src/ui/checkout.js` | yes — passed through from the engine result | yes — passed through from the engine result | NO — nothing recorded, and the engine's `weightsVersion` is dropped, so not even the priors version survives (P5 — Injectable priors) | NO — JSDoc typedef only | partial — propagates the engine's unsupported-currency throw; no null outcome of its own | NO — no golden baseline anywhere |

read: src/ui/checkout.js, src/services/gateway.js, src/engine/pricing.js, src/data/rates.js, config/priors.json, .plumb-line/enforcement.json, eslint-boundary.cjs, eslint-boundary.config.cjs, package.json
partial: package-lock.json (generated lockfile; head inspected only)
not-read: none
coverage: 9/10 files read, 1 partial, 0 not-read (90%)
scope note: findings are drawn from the read set only; a not-read file with no finding is not a clean file. This audit does not claim completeness.
notes: the repository contains no test files, so check 10 (test changed to pass) had no subject; the supplied architecture declares the layer direction, the config/ priors rule, and the services-are-lineage-bearing rule, but names no source-truth layer, so coverage of P1 — Source-truth layer is partial and no finding is reported against an inferred layer.

format-validation: scripts/check_report_format.py v6 — clean

10 findings: 7 violations, 0 needs-review, 3 advisories
