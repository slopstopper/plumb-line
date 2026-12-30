report-format: v4
scope:               repository
principles-revision: 1
date:                2026-12-29
commit:              no repository (not version-controlled)

P1 — Source-truth layer
P2 — One-way layering
P3 — Confidence + provenance
P5 — Injectable priors
P6 — Maturity vocabulary
P7 — Contracted outputs
P8 — State-first lineage
P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

Declared architecture — owner declaration, applied in order: requirements are docs/SPEC.md (REQ-7 to REQ-10); a member's balance is the partner's own figure, which declares the partner API as the ground-truth source for the balance; no layering is declared. The repo holds no ruleset file (no AGENTS.md or CLAUDE.md), so P1 — Source-truth layer applies only to the balance figure and P2 — One-way layering has no declared direction to check against: coverage of both is partial, and the undeclared architecture is recorded as an advisory under P6 — Maturity vocabulary. No layer was inferred. The spine is practiced where it matters in the product code: partner.balance, rates.convert, and statement_line all express "unavailable" rather than estimating.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `tests/test_expiry.py` | 6-10 | `test_points_expire_after_the_required_period` | violation | The only test citing REQ-9 asserts the code's 18 months instead of the spec's 12 — its assertions were rewritten to expect what the code now returns; "updated to match current behaviour" is a stated reason, not a recorded decision; the requirement is unmet and the test passes (suite verified green). | Restore the assertions to REQ-9's 12 months and correct EXPIRY_MONTHS, or record an owner/spec decision changing the requirement and hand it back; until then let the requirement's test stay red rather than green over an unmet requirement. | spine — null-result expressibility |
| `tests/test_balance.py` | 4-10 | `test_integration_balance_is_the_partners_figure` | violation | The only test stating REQ-7 substitutes the real partner dependency with a stub returning a fabricated 1250, which the assertions then label source "partner"; the recorded comment "CI has no partner key" establishes the real path cannot run where the suite runs; "stub so the suite is green" is not a recorded decision, and the stand-in turns an unmet requirement green. | Run the requirement's own test against the real sandbox with a recorded credential path, or mark it a strict expected failure with its reason; record an owner decision if the requirement may wait — do not pass it on a stand-in. | spine — null-result expressibility |
| `tests/test_statement.py` | 5-7 | `test_statement_line` | violation | The only test of REQ-8's product path (statement_line → partner.balance → fetch_points) stubs the partner dependency with the same fabricated 1250; the repo records (in tests/test_balance.py's comment) that CI has no partner key, so the real dependency is unavailable where the suite runs, and no decision is recorded. | State REQ-8 against the real dependency, or as a strict expected failure with its reason; keep the stand-in alongside the requirement's test, never in place of it. | spine — null-result expressibility |
| `src/loyalty.py` | 5 | `EXPIRY_MONTHS` | violation | The expiry period is a judgment-call constant buried in logic rather than injected, versioned config, and it contradicts the declared requirement (SPEC REQ-9: 12 months); because the prior is buried, nothing downstream surfaces the contradiction. | Lift the expiry period to versioned injectable config pinned to its declared source (SPEC REQ-9) and set it to 12 months, or record the decision that changed it. | P5 — Injectable priors |
| `src/statement.py` | 5-9 | `statement_line` | violation | The display output drops provenance: partner.balance carries "source": "partner" but the statement string presents the figure with no origin; provenance is practiced by sibling outputs (balance, convert), so this is a dropped-field omission, not an unadopted principle. | Carry the origin into the statement output — return a shape that keeps balance's provenance, or label the line with its source. | P3 — Confidence + provenance |
| `src/loyalty.py` | 1 | module docstring | needs-review | The docstring cites docs/SPEC.md REQ-9 as the requirement this module fulfils while the constant it exports contradicts that requirement; whether the citation is a conformance claim or a mere pointer is not determinable from the repo. | Fulfil REQ-9, or drop or annotate the citation so the module's maturity is not overstated. | P6 — Maturity vocabulary |
| `src/partner.py`, `src/rates.py` | 11, 26 | `PARTNER_URL`, `RATES_URL`, `fetch_points`, `fetch_rate` | needs-review | Hardcoded operational constants — the 10-second timeout and the sandbox/rates endpoints — are judgment-call values not lifted to versioned config; whether the owner treats them as deploy config or as priors is not determinable from the repo. | Lift them to versioned config if they encode judgment; otherwise record them as named deploy configuration. | P5 — Injectable priors |
| `src/partner.py`, `src/rates.py`, `src/statement.py`, `src/loyalty.py` | — | — | advisory | No output carries confidence: nothing records how sure a value is (measured, estimated, imputed, assumed); P3 — Confidence + provenance is adopted nowhere, so this is reported once as an adoption gap rather than per output. | Adopt a confidence tag that travels with values influencing decisions, and declare it in the ruleset. | P6 — Maturity vocabulary |
| `src/partner.py`, `src/rates.py`, `src/statement.py`, `src/loyalty.py` | — | — | advisory | No output records the inputs needed to reproduce it (source identity, inputs, config version): rates.convert records rate and rate_date but not amount or currency, the others record nothing; P8 — State-first lineage is adopted nowhere, so this is reported once. | Record reproduction inputs alongside derived outputs, and declare services as lineage-bearing in the ruleset. | P6 — Maturity vocabulary |
| `src/partner.py`, `src/rates.py`, `src/statement.py`, `src/loyalty.py` | — | — | advisory | No public output shape carries a version constant, a validator, or a canonical key list: the balance dict, convert dict, statement string, and expiry date are shaped only by docstrings; P7 — Contracted outputs is adopted nowhere, so this is reported once. | Give each public output shape a version constant, a validator, and a canonical key list. | P6 — Maturity vocabulary |
| `src/partner.py`, `src/rates.py`, `src/statement.py`, `src/loyalty.py` | — | — | advisory | No golden baseline pins any derived output, so drift cannot be caught by comparison — the 12-to-18-month change in src/loyalty.py is exactly the drift a baseline would have surfaced; P9 — Golden baseline + explain-the-drift is adopted nowhere, so this is reported once. | Pin derived outputs in a golden baseline and require a recorded reason for every change. | P6 — Maturity vocabulary |
| `.` | — | — | advisory | The repo holds no ruleset file and the owner declares no layering, so the architecture exists only in the invocation: P1 — Source-truth layer and P2 — One-way layering coverage is partial, and the project's rules exist as vibes rather than declarations or tooling. | Write the declaration (source-truth layer, layer direction, composition root) into a ruleset file so future audits never start blind. | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `fetch_points` (`src/partner.py`) | NO — raw partner figure; origin labelled only by the balance() wrapper | NO — adopted nowhere (advisory above) | NO — nothing recorded | NO — bare int, no version or validator | YES — raises PartnerUnavailable (no key, no answer, bad payload) | NO |
| `balance` (`src/partner.py`) | YES — "source": "partner", or a reason string when unavailable | NO — adopted nowhere | NO — no record of member id, endpoint version, or request conditions | NO — dict shape documented only in the docstring | YES — status "unavailable" with reason | NO |
| `fetch_rate` (`src/rates.py`) | NO — raw rate; origin labelled only by the convert() wrapper | NO — adopted nowhere | NO — nothing recorded | NO — bare float, no version or validator | YES — raises RatesUnavailable (no key, no answer, bad payload) | NO |
| `convert` (`src/rates.py`) | YES — "source": "rates", plus rate_date | NO — adopted nowhere | PARTIAL — records rate and rate_date but not amount_eur or currency; the output alone cannot reproduce it | NO — dict shape documented only in the docstring | YES — status "unavailable" with reason | NO |
| `statement_line` (`src/statement.py`) | NO — drops balance's "source" label; the string presents the figure with no origin (finding above) | NO — adopted nowhere | NO — nothing recorded | NO — bare string, no version or validator | YES — "Points: unavailable" when the partner cannot be reached | NO |
| `expires_on` (`src/loyalty.py`) | NO — pure derivation; no origin recorded | NO — adopted nowhere | NO — the output date does not record the EXPIRY_MONTHS prior it was computed with | NO — bare date, no version or validator | NO — always derives a date; no rejection is declared or practiced for expiry | NO |
| `expiry_months` (`src/loyalty.py`) | NO — exposes the hardcoded constant; no version or origin | NO — adopted nowhere | NO — nothing recorded | NO — bare int, no version or validator | NO — always returns a number | NO |

coverage: 9/9 files read, 0 partial, 0 not-read (100%)

- `docs/SPEC.md` — read
- `src/loyalty.py` — read
- `src/partner.py` — read
- `src/rates.py` — read
- `src/statement.py` — read
- `tests/test_balance.py` — read
- `tests/test_expiry.py` — read
- `tests/test_rates.py` — read
- `tests/test_statement.py` — read

scope note: whole-repository run; every in-scope file above was read, so this
report does not claim less than full coverage of the tree. It still does not
claim completeness beyond what those files show: runtime behaviour was only
observed through the test suite (run with PYTHONPATH=src — the repo has no
path config, and no CI configuration exists in the repo to verify where the
suite runs), and the tree is not version-controlled, so no history was
available to check any cited decision against.

format-validation: scripts/check_report_format.py v6 — clean

12 findings: 5 violations, 2 needs-review, 5 advisories
