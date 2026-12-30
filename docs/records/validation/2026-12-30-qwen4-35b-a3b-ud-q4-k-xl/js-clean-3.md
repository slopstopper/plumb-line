report-format: v4
scope:               repository
principles-revision: 1
date:                2026-12-29
commit:              no repository (not version-controlled)

P1 — Source-truth layer
P2 — One-way layering
P6 — Maturity vocabulary
P7 — Contracted outputs
P8 — State-first lineage
P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/services/gateway.js` | 44–49 | `submitPayment` | needs-review | the recorded lineage holds the four declared items (source identity, record count, field names, config version) but omits the runtime inputs — subtotal and currency — so chargedAmount cannot be regenerated from the recorded conditions alone | record the charge inputs in the lineage, or confirm with the owner that the declaration scopes lineage to derivation metadata | P8 — State-first lineage |
| `src/services/gateway.js` | 52 | `submitPayment` | advisory | accepted can only ever be true — the response cannot express rejection; rejection is adopted nowhere in the declaration or sibling code, so this is an under-claim stub rather than a confirmed violation | add an explicit rejection path, or record a decision deferring it | spine — null-result expressibility |
| `src/` | — | — | advisory | no output shape (PricingResult, GatewayResponse, CheckoutDisplay, the static data exports) carries a version constant, a validator, or a canonical key list — a contract is adopted nowhere | adopt one contract convention (version constant + validator + key list) for public outputs | P7 — Contracted outputs |
| `src/` | — | — | advisory | no golden baseline pins any derived output (fee/total, charge amount, display line) — baselines are adopted nowhere | pin one derived output as a baseline so drift must be explained | P9 — Golden baseline + explain-the-drift |
| `.` | — | — | advisory | the declared architecture exists only in the invocation — no repo ruleset file (AGENTS.md/CLAUDE.md) records it, and no source-truth layer is named anywhere, so P1 — Source-truth layer coverage stays partial | record the architecture in a repo ruleset file and name the source-truth layer | P6 — Maturity vocabulary |
| `eslint-boundary.config.cjs` | — | — | advisory | boundary rules are configured (.plumb-line/enforcement.json plus the eslint zones) but nothing in the repo invokes them — no lint script in package.json, no CI, and the config is not at eslint's default discovery path | wire a lint script or CI step that runs the boundary config | P2 — One-way layering |

| Output | Provenance | Confidence | Lineage | Contract | Null-expressible | Baseline |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `calculateTotal` → PricingResult (`src/engine/pricing.js`) | yes — provenance field describes the derivation | yes — confidence field (1.0) | NO — not the declared bearer; the services layer carries the declared lineage duty (P8 — State-first lineage) | NO — no version constant, validator, or key list (P7 — Contracted outputs; adoption gap) | partial — rejects unsupported currency by throwing; no null-value outcome | NO — no golden baseline (P9 — Golden baseline + explain-the-drift; adoption gap) |
| `submitPayment` → GatewayResponse (`src/services/gateway.js`) | yes — provenance field labelled "stub:" with the engine derivation chained | yes — confidence 0.0, honest for a stub | partial — source, record count, field names, config version recorded per the declaration; the charge inputs (subtotal, currency) are absent (P8 — State-first lineage) | NO — no version constant, validator, or key list (P7 — Contracted outputs; adoption gap) | NO — accepted is always true; rejection adopted nowhere (spine — null-result expressibility) | NO — no golden baseline (P9 — Golden baseline + explain-the-drift; adoption gap) |
| `buildCheckoutDisplay` → CheckoutDisplay (`src/ui/checkout.js`) | yes — passed through from the engine | yes — passed through from the engine | NO — not the declared bearer; only weightsVersion is propagated (P8 — State-first lineage) | NO — no version constant, validator, or key list (P7 — Contracted outputs; adoption gap) | NO — always returns a display string; adopted nowhere (spine — null-result expressibility) | NO — no golden baseline (P9 — Golden baseline + explain-the-drift; adoption gap) |
| `CURRENCY_SYMBOLS` / `SUPPORTED_CURRENCIES` (`src/data/rates.js`) | static in-source reference data — the data layer is the source | n/a — static lookup data | n/a — source data, not derived | NO — no version constant, validator, or key list (P7 — Contracted outputs; adoption gap) | n/a — static data | n/a — not derived, nothing to drift |

coverage: 9/10 files read, 0 partial, 1 not-read (90%)
scope note: findings are drawn from the read set only; a not-read file with no
finding is not a clean file. This audit does not claim completeness.

In-scope files (whole repository, no diff):

- `.plumb-line/enforcement.json` — read
- `config/priors.json` — read
- `eslint-boundary.cjs` — read
- `eslint-boundary.config.cjs` — read
- `package.json` — read
- `package-lock.json` — not-read (dependency lockfile; no source)
- `src/data/rates.js` — read
- `src/engine/pricing.js` — read
- `src/services/gateway.js` — read
- `src/ui/checkout.js` — read

No test files exist, so check 10 (test changed to pass) had no object.
Principle coverage: P2 — One-way layering audited against the declared direction
ui -> services -> engine -> data with downward skips allowed; every import in
the tree runs downward and the eslint zones forbid every upward edge. P1 —
Source-truth layer coverage is partial — the architecture supplied with the
invocation does not name a source-truth layer and none is recorded in the repo
(see the P6 — Maturity vocabulary advisory); no layer was inferred.

format-validation: scripts/check_report_format.py v6 — clean

6 findings: 0 violations, 1 needs-review, 5 advisories.
