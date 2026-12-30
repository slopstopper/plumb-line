report-format: v4
scope:               repository
principles-revision: 1
date:                2026-12-29
commit:              no repository (not version-controlled)

P1 — Source-truth layer      P5 — Injectable priors    P8 — State-first lineage
P2 — One-way layering        P6 — Maturity vocabulary  P9 — Golden baseline + explain-the-drift
P3 — Confidence + provenance P7 — Contracted outputs   spine — null-result expressibility

Declared architecture (supplied by the builder in the audit invocation; the repo itself records none of it — see the P6 — Maturity vocabulary advisory below): one-way layer direction ui -> services -> engine -> data, non-adjacent downward skips allowed; priors come from `config/`; the service layer is the lineage-bearing output — its result must record a lineage of the inputs needed to reproduce it (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. No layer is named as the source-truth layer, so P1 — Source-truth layer could not be audited (coverage below is partial for it) and no source-truth finding is claimed. Imports were traced in all four source files: engine -> data, services -> engine, ui -> engine — all downward, the ui -> engine skip declared-allowed, so no boundary leak is confirmed under P2 — One-way layering; the enforcement-wiring question is filed as needs-review below.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `config/priors.json` | — | — | needs-review | the declared prior source is read by no code in the repo (only a JSDoc mention in `src/engine/pricing.js`); the engine takes config by parameter, but no loader or composition root connects `config/` to it and no code-level versioned default exists | add a loader or composition root that reads `config/priors.json` and injects it with its version, or document the external caller contract that does | P5 — Injectable priors |
| `eslint-boundary.config.cjs` | — | — | needs-review | the boundary rule exists but no in-repo path executes it: `package.json` has no lint script, there is no CI config, the filename is not one ESLint auto-loads, `node_modules` is absent, and `.plumb-line/enforcement.json` points at an external harness this repo does not include | wire the rule into a runnable path (a lint script plus CI step, or a root ESLint config) or name the external harness that runs it | P2 — One-way layering |
| `src/engine/pricing.js` | 40 | `calculateTotal` | needs-review | the injected prior is never validated: a missing or non-numeric `processingFeeRate` (or missing `version`) yields a NaN total that still carries `confidence: 1.0` and an undefined `weightsVersion` — certainty claimed downstream without a usable prior | fail fast on a missing or non-numeric `processingFeeRate` or absent `config.version`, or supply a versioned default from `config/priors.json` | P3 — Confidence + provenance |
| `src/services/gateway.js` | 37 | `submitPayment` | needs-review | the response's `transactionId` is wall-clock-derived (`Date.now()`) and no recorded lineage captures it, so the exact response cannot be regenerated from recorded inputs, even though the four declared lineage elements are present | make the id deterministic from recorded inputs, or record its generating condition in `lineage` | P8 — State-first lineage |
| `src/services/gateway.js` | 52 | `submitPayment` | advisory | the stub can only return `accepted: true`; no path expresses rejection — the typedef's boolean `accepted` anticipates one, and the engine's currency throw is input validation, not a practiced rejection outcome, so rejection is adopted nowhere | when a real gateway lands, add a rejection or null path; until then track the missing reject path as planned or not-implemented rather than letting the always-accept shape imply a settled contract | spine — null-result expressibility |
| `src/` | — | — | advisory | the three public shapes (`PricingResult`, `GatewayResponse`, `CheckoutDisplay`) are JSDoc typedefs only — no version constant, validator function, or canonical key list anywhere; P7 — Contracted outputs is adopted nowhere, so this is one adoption gap (maturity note), not three violations | adopt a contract convention: version constant, validator, and canonical key list per public output | P7 — Contracted outputs |
| `src/` | — | — | advisory | no golden baseline pins any derived output (no fixtures, no tests at all), so pricing, gateway, and display outputs can drift silently; P9 — Golden baseline + explain-the-drift is adopted nowhere | pin the three derived outputs in a golden baseline with drift explanations | P9 — Golden baseline + explain-the-drift |
| `.plumb-line/enforcement.json` | — | — | advisory | the architecture declaration lives only in the audit invocation — the repo records no ruleset file (no `AGENTS.md` or `CLAUDE.md`), and no layer is named as the source-truth layer, so the project's rules exist only as vibes for anyone without this invocation and P1 — Source-truth layer cannot be audited | record the declaration in a repo ruleset file, naming the source-truth layer, so future audits do not depend on the invocation | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine — null-result expressibility) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ----------------------------------------- | ----------------------------------------- | ---------------------------------- | ---------------------------------- | ----------------------------------------------------- | --------------------------------------------------- |
| `calculateTotal` -> `PricingResult` (`src/engine/pricing.js`) | YES — derivation string embedded in the result | YES — constant 1.0 for a deterministic derivation; the priors version travels as `weightsVersion` | NO — not a declared bearer; the declaration makes services the lineage-bearing layer (P8 — State-first lineage) | NO — JSDoc typedef only, no version or validator; adoption gap (P7 — Contracted outputs) | YES — rejects unsupported currency via throw (spine — null-result expressibility) | NO — no baseline exists; adoption gap (P9 — Golden baseline + explain-the-drift) |
| `submitPayment` -> `GatewayResponse` (`src/services/gateway.js`) | YES — stub-labelled derivation string | YES — 0.0 with `dataStatus: "simulated"` (under-claim) | YES — records all four declared elements: source identity, record count, field names, config version (P8 — State-first lineage) | NO — typedef only; adoption gap (P7 — Contracted outputs) | NO — only `accepted: true` is producible; adoption gap (spine — null-result expressibility) | NO — adoption gap (P9 — Golden baseline + explain-the-drift) |
| `buildCheckoutDisplay` -> `CheckoutDisplay` (`src/ui/checkout.js`) | YES — passed through from the engine | YES — passed through from the engine (1.0) | NO — not a declared bearer (P8 — State-first lineage) | NO — typedef only; adoption gap (P7 — Contracted outputs) | YES — engine rejection propagates (spine — null-result expressibility) | NO — adoption gap (P9 — Golden baseline + explain-the-drift) |

coverage: 9/10 files read, 0 partial, 1 not-read
scope note: findings are drawn from the read set only; a not-read file with no
finding is not a clean file. This audit does not claim completeness. The single
not-read file is `package-lock.json` (a generated lockfile, skipped per the
traversal plan); every hand-written source and config file was read.
P1 — Source-truth layer coverage is partial: no layer is declared as the source-truth layer, so no source-truth check was possible.
P2 — One-way layering coverage is full: the declared direction was checked against every import in the four source files.

- `.plumb-line/enforcement.json` — read
- `config/priors.json` — read
- `eslint-boundary.cjs` — read
- `eslint-boundary.config.cjs` — read
- `package.json` — read
- `package-lock.json` — not-read (generated lockfile, skipped per traversal plan)
- `src/data/rates.js` — read
- `src/engine/pricing.js` — read
- `src/services/gateway.js` — read
- `src/ui/checkout.js` — read

format-validation: scripts/check_report_format.py v6 — clean

8 findings: 0 violations, 4 needs-review, 4 advisory
