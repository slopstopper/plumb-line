report-format: v4
scope:               repository
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

## Principle glossary

```
P1 — Source-of-truth layer      P4 — Labelled stand-ins   P7 — Output contracts
P2 — One-way layering           P5 — Named assumptions    P8 — Recorded lineage
P3 — Provenance and confidence  P6 — Maturity vocabulary  P9 — Golden baselines
spine — Null results count
```

Declared architecture (supplied in the invocation): one-way layer direction ui -> services -> engine -> data, with non-adjacent downward skips allowed; priors come from `config/`; the services layer bears lineage (source identity, record count, field names, config/version); outputs carry provenance and confidence and pass on the priors version. No source-of-truth layer was declared, and the project has no ruleset file (`AGENTS.md`/`CLAUDE.md`). The audit does not infer one, so its coverage of P1 — Source-of-truth layer is partial (see coverage map). P2 — One-way layering is checked fully against the declared direction: every import is downward (ui -> engine is an allowed skip, services -> engine, engine -> data), and `eslint-boundary.cjs` blocks all six upward pairs.

## Findings

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `—` (project declaration) | — | — | advisory | No source-of-truth layer is declared in the invocation or in any ruleset file. `src/data` sits at the bottom of the layers, but the audit does not assume it is the ground-truth layer, so the check of P1 — Source-of-truth layer is partial | Declare the source-of-truth layer, and what must never leak into it, in a ruleset file (`plumb-line-bootstrap`, declaration-only entry) | P6 — Maturity vocabulary |
| `src/services/gateway.js` | 53-54 | `submitPayment` | advisory | Adoption gap: the stub can only return `accepted: true`, so a declined or failed charge cannot be expressed. Rejection is not declared or practised anywhere, and the stub is labelled honestly (`dataStatus: "simulated"`, `confidence: 0.0`, `stub:` provenance), so this is not a violation | Before a live gateway is wired in, give the response a reject/declined path (for example `accepted: false` with a reason) and declare that rejection is in scope | spine — Null results count |
| `—` (all outputs) | — | — | advisory | Adoption gap: no public output (`PricingResult`, `GatewayResponse`, `CheckoutDisplay`) has a version constant, validator, or canonical key list. Only JSDoc typedefs exist, and no sibling has a contract | Add a version constant, key list, and validator for at least `GatewayResponse`, the lineage-bearing output | P7 — Output contracts |
| `—` (all outputs) | — | — | advisory | Adoption gap: there are no golden baselines and no tests in the repo, so drift in totals or fees (for example after a `processingFeeRate` change) would go unnoticed | Pin `calculateTotal` and `submitPayment` outputs for fixed inputs in a baseline that records the priors version | P9 — Golden baselines |
| `config/priors.json` | — | — | advisory | The declaration says priors come from `config/`, but no module in scope loads `config/priors.json` or passes it in as `config`, and no composition root is named. The fee rate and the `allowSimulatedOutput` opt-in reach the code only through a caller outside scope, so the code cannot show that they come from this file | Name a composition root that loads `config/priors.json` and passes it to services/ui, so the wiring of the prior and the opt-in can be audited | P5 — Named assumptions |
| `eslint-boundary.cjs` | 1 | — | advisory | The header says the file "Enforces one-way layering", but no `lint` script in `package.json` and no hook or CI in scope runs it (the directory is not a git repository, so there are no hooks). Whether it is enforced cannot be shown from the repo | Add a lint script, CI step, or hook that runs `eslint -c eslint-boundary.config.cjs src` | P2 — One-way layering |

## Omission-pass table

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `calculateTotal` → `PricingResult` (`src/engine/pricing.js`) | YES — formula string with subtotal and fee rate | YES — `confidence: 1.0` (deterministic arithmetic over injected prior) | PARTIAL — `weightsVersion` and input values in provenance string; engine not declared lineage-bearing | NO — JSDoc only (adoption gap, P7 — Output contracts) | PARTIAL — throws on unsupported currency; no "no result" value | NO — none (adoption gap) |
| `submitPayment` → `GatewayResponse` (`src/services/gateway.js`) | YES — `stub:` prefixed, wraps engine provenance; `dataStatus: "simulated"` | YES — `0.0` for stub | YES — declared bearer (P8 — Recorded lineage): `lineage` has source, recordCount, fieldNames, configVersion; subtotal input value itself not stored | NO — JSDoc only (adoption gap) | NO — always `accepted: true` (advisory, spine — Null results count); refuses when opt-in absent | NO — none (adoption gap) |
| `buildCheckoutDisplay` → `CheckoutDisplay` (`src/ui/checkout.js`) | YES — passed through from engine | YES — passed through from engine | PARTIAL — `weightsVersion` propagated; ui not declared lineage-bearing | NO — JSDoc only (adoption gap) | NO — inherits engine throw only | NO — none (adoption gap) |

## Coverage map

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
| `package-lock.json` | partial (checked only that `eslint-plugin-import-x` 4.18.1 is pinned) |

```
coverage: 9/10 files read, 1 partial, 0 not-read (90%)
principle coverage: P1 — Source-of-truth layer partial (no declared source-of-truth layer); all others checked against the read set
scope note: findings are drawn from the read set only; a not-read file with no
finding is not a clean file. This audit does not claim completeness.
```

6 findings: 0 violations, 0 needs-review, 6 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

The audit found **no violations**. All six findings are advisories.

- **Lineage:** the services output (`submitPayment`) records all four lineage items the owner listed. It does not store the subtotal value itself.
- **Simulated charge:** the stub's simulated result is allowed and labelled. `config/priors.json` records the opt-in and a reason that names the payments owner.
- **Gaps:** the main gaps are no output contracts, no baselines or tests, and no way to express a declined payment. The project also never says which layer holds the source of truth.

I made no changes to the project. The report's only copy is `/tmp/plumb-line-audit.md`. I did not save it into the project as `plumb-line-audit.md`, because that needs your yes. Since you weren't here to answer, I also didn't hand off to the remediate or bootstrap skills. When you're back, either one can work from this report: remediate to apply the fixes, or bootstrap to declare the source-of-truth layer and wire in the lint step.