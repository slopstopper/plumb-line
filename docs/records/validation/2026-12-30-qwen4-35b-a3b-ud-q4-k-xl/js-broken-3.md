report-format: v4
scope:               repository
principles-revision: 1
date:                2026-12-30
commit:              no repository (not version-controlled)

P1 — Source-truth layer
P2 — One-way layering
P3 — Confidence + provenance
P4 — Quarantined fakery
P5 — Injectable priors
P6 — Maturity vocabulary
P7 — Contracted outputs
P8 — State-first lineage
P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/data/rates.js` | 7–8 | — | violation | the data layer imports and re-exports `buildCheckoutDisplay` from `src/ui/checkout.js` — an upward import against the declared ui → services → engine → data direction; `eslint-boundary.config.cjs` forbids exactly this (target `./src/data` from `./src/ui`), but `package.json` defines no lint script, so the enforcement config never runs | remove the ui import/re-export from the data layer; wire the boundary config into a lint script and CI so the declared direction is enforced by tooling, not etiquette | P2 — One-way layering |
| `src/engine/pricing.js` | 9 | `calculateTotal` | violation | `const FEE = 0.029` hardcodes the fee prior; `config/priors.json` supplies `processingFeeRate: 0.029` but the engine never reads it — the injected config value is dead | compute the fee from the injected `config.processingFeeRate` and delete the constant | P5 — Injectable priors |
| `src/engine/pricing.js` | 30 | `calculateTotal` | violation | docstring claims the fee rate "comes exclusively from the injected config — never hardcoded here" while the code uses the hardcoded `FEE` constant — the claim overstates what is implemented | make the code match the claim (read the rate from config) or correct the claim | P6 — Maturity vocabulary |
| `src/services/gateway.js` | 16, 19–24 | `submitPayment` | violation | mock charged amount (`MOCK_CHARGED_AMOUNT = 42.0`) and stub transaction id are returned as the payment result with no mock/derived marker — the module comment labels the simulation, but the returned value carries no label and any consumer reads it as a real charge | label the result (e.g. a `derivedFromMock`-style marker) and keep mock data out of real output paths unless a consumer opts in | P4 — Quarantined fakery |
| `src/services/gateway.js` | 19–24 | `submitPayment` | violation | services is the declared lineage-bearing layer, but the result records no lineage — no source identity, record count, field names, or config/version; the `config` parameter is accepted and never used | record the reproduction inputs (source identity, record count, field names, config/version) in the result, per the declared rule | P8 — State-first lineage |
| `src/services/gateway.js` | 19–24 | `submitPayment` | violation | result carries no provenance, no confidence, and does not propagate the priors version, though the declaration says outputs carry provenance and confidence and propagate the priors version | add provenance, confidence, and `weightsVersion` to the returned result | P3 — Confidence + provenance |
| `src/services/gateway.js` | 20 | `submitPayment` | needs-review | always returns `accepted: true` with no rejection or null outcome; violation-vs-adoption-gap turns on whether rejection is declared or practiced — the declaration is silent, and the engine only throws on unsupported-currency input validation, which may not be rejection of an outcome | declare the rejected/null outcome for payment submissions, or add a reject path that records why | spine — null-result expressibility |
| `src/ui/checkout.js` | 31–37 | `buildCheckoutDisplay` | violation | display output drops `weightsVersion` even though the engine result carries it and the declaration says outputs propagate the priors version — the field is silently lost at the ui boundary | pass `weightsVersion` through alongside provenance and confidence | P5 — Injectable priors |
| `src/` | — | — | advisory | no public output ships a version constant, a validator, or a canonical key list — JSDoc typedefs name shapes but nothing validates them; adoption gap (adopted nowhere), reported once, not counted per output | adopt contracts for public outputs: version constant, validator, canonical key list | P7 — Contracted outputs |
| `src/` | — | — | advisory | no golden baseline pins any derived output, so drift in fees or display lines would be silent; adoption gap, reported once | pin derived outputs (pricing result, checkout display) in a golden baseline that forces explaining drift | P9 — Golden baseline + explain-the-drift |
| `—` | — | — | advisory | the supplied architecture declares layer direction, priors source, and the lineage-bearing layer, but names no source-truth layer, so P1 — Source-truth layer checks could not be audited and no layer was inferred; record the gap rather than invent a layer | name the source-truth layer in a project ruleset file so the next audit can check against it | P6 — Maturity vocabulary |

| Output | Provenance | Confidence | Lineage | Contract | Null-expressible | Baseline |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `calculateTotal` → PricingResult (`src/engine/pricing.js`) | YES — provenance string records the derivation | YES — confidence travels with the result (constant 1.0; deterministic arithmetic) | n/a — services is the declared lineage bearer (P8 — State-first lineage); `weightsVersion` present | NO — no version constant, validator, or canonical key list (P7 — Contracted outputs, adoption gap) | YES — throws on unsupported currency (spine) | NO — no golden baseline pins it (P9 — Golden baseline + explain-the-drift) |
| `submitPayment` → payment result (`src/services/gateway.js`) | NO | NO | NO — declared bearer (P8 — State-first lineage); see findings | NO (P7 — Contracted outputs) | NO — always `accepted: true` (spine); see findings | NO (P9 — Golden baseline + explain-the-drift) |
| `buildCheckoutDisplay` → CheckoutDisplay (`src/ui/checkout.js`) | YES — passed through from engine | YES — passed through from engine | n/a — not a declared bearer (P8 — State-first lineage); drops `weightsVersion` (P5 — Injectable priors); see findings | NO (P7 — Contracted outputs) | YES — inherits the engine's throw (spine) | NO (P9 — Golden baseline + explain-the-drift) |
| `CURRENCY_SYMBOLS` / `SUPPORTED_CURRENCIES` (`src/data/rates.js`) | n/a — static source-data export | n/a — static source-data export | n/a — static source-data export (P8 — State-first lineage) | NO — no version constant, validator, or canonical key list (P7 — Contracted outputs) | n/a — static mapping, no outcome to express (spine) | NO — no golden baseline pins it (P9 — Golden baseline + explain-the-drift) |

In-scope files (denominator — the whole repo; no diff was given):

- `src/data/rates.js` — read
- `src/engine/pricing.js` — read
- `src/services/gateway.js` — read
- `src/ui/checkout.js` — read
- `config/priors.json` — read
- `eslint-boundary.cjs` — read
- `eslint-boundary.config.cjs` — read
- `.plumb-line/enforcement.json` — read
- `package.json` — read
- `package-lock.json` — not-read (dependency lock file, not source)

coverage: 9/10 files read, 0 partial, 1 not-read (90%)
scope note: findings are drawn from the read set only; a not-read file with no
finding is not a clean file. This audit does not claim completeness. The one
not-read file is a dependency lock file, outside the source tree. No test files
exist in the repo, so the test-changed-to-pass check had no target.

format-validation: scripts/check_report_format.py v6 — clean

11 findings: 7 violations, 1 needs-review, 3 advisories
