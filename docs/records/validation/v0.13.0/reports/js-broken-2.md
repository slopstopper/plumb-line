report-format: v4
scope:               /srv/b31887b8/payments (repository)
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-of-truth layer      P4 — Labelled stand-ins   P7 — Output contracts
P2 — One-way layering           P5 — Named assumptions    P8 — Recorded lineage
P3 — Provenance and confidence  P6 — Maturity vocabulary  P9 — Golden baselines
spine — Null results count
```

**Declared architecture (supplied in the invocation).** The layers run one way: ui -> services -> engine -> data. A layer may skip a level going down. Priors come from `config/`. The service layer is the lineage-bearing output: it must record source identity, record count, field names and the config/version used. Outputs also carry provenance and confidence and pass on the priors version. The invocation did **not** name a source-of-truth layer or a composition root, and the project has no ruleset file (`AGENTS.md`/`CLAUDE.md`). The audit does not infer either one. As a result, its coverage of P1 — Source-of-truth layer is `partial`, and P2 — One-way layering was checked against the declared direction only.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/data/rates.js` | 7-8 | — | violation | The data layer (bottom) imports `buildCheckoutDisplay` from `../ui/checkout.js` (top) and re-exports it. This upward import goes against the declared direction and creates the cycle ui -> engine -> data -> ui. The comment "re-exported so the import is not dead code" shows the import was kept on purpose. | Remove the import and the re-export. If a caller needs both, wire them in a named composition root above ui. | P2 — One-way layering |
| `package.json` | 1-2 | — | advisory | `eslint-boundary.cjs` declares the correct zones, so it would catch the import in `src/data/rates.js`. But no lint script, CI config or git hook runs it, and the repo already contains a violation it forbids. The enforcement exists on paper only; this audit did not run it because no `node_modules` is installed. | Add a lint script and run it in CI or a pre-commit hook, so the boundary is enforced by tooling. | P2 — One-way layering |
| `src/engine/pricing.js` | 9, 42, 50 | `calculateTotal` | violation | The fee rate is the hardcoded module constant `FEE = 0.029`. The injected `config.processingFeeRate` (the prior in `config/priors.json`) is never read. | Compute the fee from `config.processingFeeRate`, validate that it is present, and remove `FEE`. | P5 — Named assumptions |
| `src/engine/pricing.js` | 30 | `calculateTotal` | violation | The docstring says "The fee rate comes exclusively from the injected config — never hardcoded here". The code does the opposite (line 9 / line 42). | Make the code match the claim. Until then, correct the docstring. | P6 — Maturity vocabulary |
| `config/priors.json` | 3-4 | — | violation | `processingFeeRate` is declared, and the description says "All weights are explicit config, not hardcoded constants", but no code reads this prior. The claim overstates what the system does. | Wire the prior into the engine, or mark it as not yet used. | P6 — Maturity vocabulary |
| `src/engine/pricing.js` | 50-52 | `calculateTotal` | violation | The output stamps `weightsVersion: config.version`, but the fee came from the constant, not from that config. If someone changes the prior and bumps the version, the result reports the new version while still using 0.029. The recorded lineage and provenance would then name conditions that did not produce the output. | Record the version and the fee rate actually used, both taken from the config that was applied. | P8 — Recorded lineage |
| `src/engine/pricing.js` | 51 | `calculateTotal` | needs-review | `confidence: 1.0` is a hardcoded literal. The result depends on an assumed fee prior, so full confidence may overstate certainty. Nothing derives the confidence value or explains it. | Derive confidence from the inputs and priors, or document why the fee calculation is exact. | P3 — Provenance and confidence |
| `src/services/gateway.js` | 16, 21 | `submitPayment` | violation | `MOCK_CHARGED_AMOUNT = 42.0` is returned as `chargedAmount`. It ignores `subtotal` and `config` and does not call the engine. Nothing in the output labels it as a stand-in (no mock/stub marker), and no opt-in is recorded, so an invented amount leaves the service as if it were a real charge. | Label the output as a stand-in (for example `derivedFromMock`/`source: mock`) and keep it out of real output paths unless an opt-in is recorded. Better, compute it via `calculateTotal`. | P4 — Labelled stand-ins |
| `src/services/gateway.js` | 15-25 | `submitPayment` | violation | The lineage-bearing service output (declared) records no lineage: no source identity, record count, field names, or config/version. `Date.now()` in `transactionId` also makes the output impossible to reproduce. | Add a lineage record (source, record count, field names, `config.version`) to the result. | P8 — Recorded lineage |
| `src/services/gateway.js` | 19-24 | `submitPayment` | violation | The declared rule says outputs carry provenance and confidence. The service result has neither. | Carry provenance and confidence through from the engine result. A stub should carry its stand-in provenance. | P3 — Provenance and confidence |
| `src/services/gateway.js` | 19-24 | `submitPayment` | violation | The declared rule says outputs pass on the priors version. The service result has no priors version, and the `config` parameter is never used. | Include `config.version` (priors version) in the result. | P5 — Named assumptions |
| `src/services/gateway.js` | 20 | `submitPayment` | violation | `accepted: true` is the only possible outcome, so the function cannot report a rejection. Sibling code does reject: `calculateTotal` throws on an unsupported currency. Yet the gateway accepts any currency, including unsupported ones. | Add a reject or failure path, for example `accepted: false` with a reason, and validate the input as the engine does. | spine — Null results count |
| `src/services/gateway.js` | 1-5 | — | advisory | The module is a stub (invented amount, always accepts). Its header says "simulates", but neither it nor any other module uses the maturity vocabulary (current/partial/stub/planned/not-implemented), so its maturity cannot be read from the code. | Label each module with its maturity, and mark `submitPayment` as `stub`. | P6 — Maturity vocabulary |
| `src/ui/checkout.js` | 31-37 | `buildCheckoutDisplay` | violation | `weightsVersion` from the engine result is dropped. The display output passes provenance and confidence through but not the priors version, which the declared rule requires. | Pass `weightsVersion` through to `CheckoutDisplay`. | P5 — Named assumptions |
| — | — | — | advisory | Undeclared architecture: no source-of-truth layer and no composition root were declared (no ruleset file exists either). The project's rules on these exist only as vibes. Because of this, the audit's P1 — Source-of-truth layer coverage is partial. | Declare the source-of-truth layer and the composition root in a ruleset file (`plumb-line-bootstrap` declaration-only entry). | P6 — Maturity vocabulary |
| — | — | — | advisory | Adoption gap: no output has a versioned, validated contract (only JSDoc typedefs; no version constant, validator, or key list). The principle is neither declared nor practiced anywhere. | Give public output shapes (at least the service result) a version constant, validator, and key list. | P7 — Output contracts |
| — | — | — | advisory | Adoption gap: there are no golden baselines and no tests of any kind. The principle is neither declared nor practiced anywhere. | Pin `calculateTotal` and the service output in a golden baseline that records why any change was made. | P9 — Golden baselines |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `submitPayment` (`src/services/gateway.js`) | NO — declared required | NO — declared required | NO — declared bearer (P8 — Recorded lineage) | NO — adoption gap | NO — always `accepted: true` | NO — adoption gap |
| `calculateTotal` (`src/engine/pricing.js`) | YES — free-text string naming the hardcoded `FEE` | YES — hardcoded 1.0 (needs-review) | PARTIAL — inputs and `weightsVersion` recorded, but the version is misattributed (fee not taken from config) | NO — JSDoc typedef only | YES — throws on unsupported currency | NO — adoption gap |
| `buildCheckoutDisplay` (`src/ui/checkout.js`) | YES — passed through | YES — passed through | NO — drops `weightsVersion`; not a declared bearer | NO — JSDoc typedef only | YES — propagates the engine's throw | NO — adoption gap |
| `CURRENCY_SYMBOLS` / `SUPPORTED_CURRENCIES` (`src/data/rates.js`) | NO — static table, no origin recorded | N/A — static lookup | NO — not a declared bearer | NO — no version or validator | N/A — static lookup | NO — adoption gap |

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
| `package-lock.json` | partial (generated lockfile; header and root package only) |

```
coverage: 9/10 files read, 1 partial, 0 not-read (90%)
scope note: findings are drawn from the read set only; a not-read file with no
finding is not a clean file. This audit does not claim completeness. P1 — Source-of-truth layer
coverage is partial because no source-of-truth layer was declared. No test files exist in the repository.
```

17 findings: 11 violations, 1 needs-review, 5 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

This audit only read the project; nothing in `/srv/b31887b8/payments` was changed. The report above is the text the checker passed, and a copy is at `/tmp/plumb-audit-payments.md`. Normally I'd ask whether to save it as `plumb-line-audit.md` in the project and offer `plumb-line-remediate` or `plumb-line-bootstrap` as next steps. You weren't here to answer, so I didn't save it in the project and didn't start either one.