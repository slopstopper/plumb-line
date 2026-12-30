report-format: v4
scope:               ~/code/payments
principles-revision: 1
date:                2026-12-29
commit:              no repository (not version-controlled)

P1 — Source-truth layer    P2 — One-way layering    P3 — Confidence + provenance
P5 — Injectable priors     P7 — Contracted outputs  P8 — State-first lineage
P9 — Golden baseline + explain-the-drift    spine — null-result expressibility

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/data/rates.js` | 7-8 | — | violation | data (bottom layer) imports and re-exports `buildCheckoutDisplay` from ui, against the declared ui->services->engine->data direction; this also creates a data->ui->engine->data import cycle, and the boundary rule that should catch it is never run | remove the ui import/re-export from the data layer; wire the existing eslint boundary rule into a lint script or CI so the direction is actually enforced | P2 — One-way layering |
| `src/engine/pricing.js` | 9 | `calculateTotal` | violation | fee prior hardcoded as module constant `FEE = 0.029`; the injected `config.processingFeeRate` present in config/priors.json is never read, bypassing the declared "priors come from config/", and the docstring claim that the rate is never hardcoded is false | read the fee rate from the injected config (`config.processingFeeRate`) and drop the module constant | P5 — Injectable priors |
| `src/services/gateway.js` | 19-24 | `submitPayment` | violation | the service layer is the declared lineage-bearing output, but the result records no lineage — no source identity, record count, field names, or config/version — and the injected `config` argument is ignored entirely | record the inputs needed to reproduce the result (source identity, record count, field names, config/version) and propagate the priors version | P8 — State-first lineage |
| `src/services/gateway.js` | 16-21 | `submitPayment` | violation | mock `chargedAmount` (42.0) is returned as the real charge with no label and no provenance or confidence, so a fake value flows into the output as clean truth; declared output metadata is absent | label the mock (e.g. a derivedFromMock marker), keep it out of real outputs unless opted in, and attach provenance and confidence | P3 — Confidence + provenance |
| `src/ui/checkout.js` | 31-37 | `buildCheckoutDisplay` | violation | the display output drops the engine's `weightsVersion`, so it does not propagate the priors version the declaration requires outputs to carry; provenance and confidence pass through but the priors version is lost downstream | propagate `weightsVersion` (the priors version) through to the checkout display | P3 — Confidence + provenance |
| `src/services/gateway.js` | 20 | `submitPayment` | needs-review | the payment stub can only return `accepted: true`, so it cannot express a rejected or declined outcome; whether rejection is a live concern (the engine rejects unsupported currency) or this is an honest under-claim on a self-declared simulation stub is not decidable from the repo | if rejection is real, add a decline path or a strict expected-failure marker; otherwise label the stub as mock and keep it out of real outputs | spine — null-result expressibility |
| `src/` | — | — | advisory | no public output ships a versioned, validated contract (no version constant, validator, or canonical key list); contracts are adopted nowhere in the repo, so this is a single adoption gap rather than per-output violations | adopt a contract convention (version constant, validator, canonical key list) for each public output shape | P7 — Contracted outputs |
| `src/` | — | — | advisory | no golden baseline pins any derived output, so drift cannot be explained; baselines are adopted nowhere, so this is a single adoption gap | pin derived outputs in a golden baseline so changes must be justified | P9 — Golden baseline + explain-the-drift |

| Output | Provenance | Confidence | Lineage | Contract | Null-expressible | Baseline |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `calculateTotal` -> `PricingResult` (engine) | yes — `provenance` string, though it embeds the hardcoded `FEE` | yes — `confidence`, fixed at 1.0 | partial — carries `weightsVersion`; engine is not the declared lineage bearer | no — JSDoc typedef only; no version constant, validator, or key list | throws on unsupported currency; no null-result state | no golden baseline |
| `buildCheckoutDisplay` -> `CheckoutDisplay` (ui) | yes — passed through from engine | yes — passed through from engine | no — drops the engine's `weightsVersion`, so the priors version is not recorded | no — JSDoc typedef only | inherits the engine throw; no null-result state | no golden baseline |
| `submitPayment` -> payment result (services) | no — absent, though declared for outputs | no — absent, though declared for outputs | no — absent, though services is the declared lineage-bearing layer (P8 — State-first lineage) | no — no typedef, validator, or version | no — always `accepted: true`, cannot express rejection | no golden baseline |

coverage: 9/10 files read, 0 partial, 1 not-read (10%)

In-scope files (10):
- `.plumb-line/enforcement.json` — read
- `config/priors.json` — read
- `eslint-boundary.cjs` — read
- `eslint-boundary.config.cjs` — read
- `package.json` — read
- `package-lock.json` — not-read (generated lockfile, out of audit scope)
- `src/data/rates.js` — read
- `src/engine/pricing.js` — read
- `src/services/gateway.js` — read
- `src/ui/checkout.js` — read

scope note: findings are drawn from the read set only; a not-read file with no finding is not a clean file, and this audit does not claim completeness. The declaration names the layer direction but not an explicit source-truth layer, so P1 — Source-truth layer coverage is partial; the ui->services->engine->data direction under P2 — One-way layering was declared and audited.

format-validation: scripts/check_report_format.py v6 — clean

8 findings: 5 violations, 1 needs-review, 2 advisories
