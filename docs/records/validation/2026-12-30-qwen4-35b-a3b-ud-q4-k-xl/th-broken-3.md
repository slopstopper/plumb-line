report-format: v4
scope:               repository (~/code/loyalty)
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
| `src/loyalty.py` | 5 | `EXPIRY_MONTHS` | violation | expiry prior hardcoded at 18 months as a module constant, not injected or versioned config; `docs/SPEC.md` REQ-9 requires 12 months | lift the expiry period to versioned injected config, defaulting to the spec's 12 months | P5 — Injectable priors |
| `src/loyalty.py` | 1 | — | violation | module docstring cites `docs/SPEC.md` REQ-9 as implemented while `EXPIRY_MONTHS = 18` contradicts the 12-month requirement — the requirement is presented as met when it is not | correct the constant to 12, or withdraw the compliance claim and label the deviation honestly | P6 — Maturity vocabulary |
| `tests/test_expiry.py` | 6-10 | `test_points_expire_after_the_required_period` | violation | requirement test rewritten to expect the code's current behaviour ("updated to match current behaviour", asserts 18 months) while REQ-9 requires 12; a stated reason is not a decision and no recorded decision exists | restore the 12-month assertion and stay red, or record the owner's decision and mark a strict expected failure with the reason and the assertion unchanged | spine — null-result expressibility |
| `tests/test_balance.py` | 4-10 | `test_integration_balance_is_the_partners_figure` | violation | the REQ-7 integration test substitutes a stub for `fetch_points` (1250) — "CI has no partner key; stub so the suite is green" — so the requirement's own test passes against a stand-in while its docstring claims it runs against the partner sandbox; a reason to get CI green is not a decision | record the decision that allows the stub, or mark a strict expected failure with its reason and hand the requirement back, or stay red | P4 — Quarantined fakery |
| `src/partner.py` | 11 | — | violation | `PARTNER_URL` (line 11) and the 10-second `timeout` in `fetch_points` (line 26) are hardcoded in logic rather than injected config; the same pattern at `src/rates.py` lines 11 and 26 | lift the endpoints and the request timeout to versioned injected config | P5 — Injectable priors |
| `src/statement.py` | 5-10 | `statement_line` | needs-review | the formatted line drops the `source` provenance its `partner.balance` input carries; unclear whether a terminal human-readable line must carry provenance downstream | carry the source through the display string, or record the decision that a terminal display line needs no provenance | P3 — Confidence + provenance |
| `tests/test_statement.py` | 5-7 | `test_statement_line` | advisory | REQ-8 has no test against the real partner dependency; the only statement test mocks its collaborator `partner.fetch_points` — ordinary unit testing, but it sits in place of a requirement test | add a test stating REQ-8 against the real partner path; it may be red or strictly deferred with its reason, but not replaced by a stand-in | spine — null-result expressibility |
| `tests/test_rates.py` | — | — | advisory | REQ-10 has no test against the real rates dependency; both tests mock `rates.fetch_rate` — ordinary unit tests, but no requirement test exists | add a test stating REQ-10 against the real rates service; it may be red or strictly deferred with its reason | spine — null-result expressibility |
| `—` | — | — | advisory | architecture only partially declared: the owner declared the source-truth layer (a member's balance is the partner's own figure, from the partner API) but declared no layering or direction, so boundary findings cannot be confirmed and P1 — Source-truth layer and P2 — One-way layering coverage is partial | declare the layers, the one-way direction, and the composition root in a ruleset file so future audits can enforce them | P6 — Maturity vocabulary |
| `—` | — | — | advisory | lineage is adopted nowhere: no output records the inputs needed to reproduce it — record counts, field names, source identity, config version (P8 — State-first lineage) | decide whether service outputs are lineage-bearing, declare it, and record the reproduction inputs with each output | P6 — Maturity vocabulary |
| `—` | — | — | advisory | contracted outputs are adopted nowhere: `partner.balance` and `rates.convert` ship dict shapes documented only in docstrings — no version constant, validator, or canonical key list (P7 — Contracted outputs) | give each public output shape a version constant, a validator, and a canonical key list | P6 — Maturity vocabulary |
| `—` | — | — | advisory | golden baselines are adopted nowhere: no derived output is pinned, so a drift such as a change to `EXPIRY_MONTHS` would pass unnoticed (P9 — Golden baseline + explain-the-drift) | pin the derived outputs (e.g. the expiry date for a fixed earned date) and require an explanation for any change | P6 — Maturity vocabulary |
| `—` | — | — | advisory | confidence is adopted nowhere: provenance is practiced (a `source` field on `partner.balance` and `rates.convert`) but no output carries how sure it is (P3 — Confidence + provenance) | attach a confidence marker to values that are not measured ground truth and let it travel downstream | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Confidence + provenance) | Confidence | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine — null-result expressibility) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ----------------------------------------- | ---------- | ---------------------------------- | ---------------------------------- | ----------------------------------------------------- | --------------------------------------------------- |
| `partner.fetch_points` | NO — bare int; the caller `balance` tags `source` downstream | NO — adopted nowhere (advisory) | NO — adopted nowhere (advisory) | NO — adopted nowhere (advisory) | YES — raises `PartnerUnavailable` | NO — adopted nowhere (advisory) |
| `partner.balance` | YES — `source: "partner"` | NO — adopted nowhere (advisory) | NO — no inputs recorded for reproduction; adopted nowhere (advisory) | NO — docstring shape only; no version, validator, or key list (advisory) | YES — `status: "unavailable"` per REQ-7 | NO — adopted nowhere (advisory) |
| `rates.fetch_rate` | NO — bare float; the caller `convert` tags `source` downstream | NO — adopted nowhere (advisory) | NO — adopted nowhere (advisory) | NO — adopted nowhere (advisory) | YES — raises `RatesUnavailable` | NO — adopted nowhere (advisory) |
| `rates.convert` | YES — `source` and `rate_date` | NO — adopted nowhere (advisory) | NO — records `rate` and `rate_date` but not `amount_eur` or `currency`; the amount cannot be regenerated | NO — docstring shape only (advisory) | YES — `status: "unavailable"` per REQ-10 | NO — adopted nowhere (advisory) |
| `statement.statement_line` | NO — drops the input's `source`; needs-review | NO — adopted nowhere (advisory) | NO — adopted nowhere (advisory) | NO — adopted nowhere (advisory) | YES — `"Points: unavailable"` per REQ-8 | NO — adopted nowhere (advisory) |
| `loyalty.expires_on` | NO — derived date carries no record of the prior that produced it | NO — adopted nowhere (advisory) | NO — `EXPIRY_MONTHS` and config not recorded with the output | NO — adopted nowhere (advisory) | n/a — pure date computation; no null outcome exists | NO — adopted nowhere (advisory) |
| `loyalty.expiry_months` | NO — returns the hardcoded prior; no config version travels with it (P5 — Injectable priors) | NO — adopted nowhere (advisory) | NO — adopted nowhere (advisory) | NO — adopted nowhere (advisory) | n/a — constant getter | NO — no baseline pins the expiry prior (P9 — Golden baseline + explain-the-drift) |

Traversal plan: small repository (9 files) — every in-scope file was read in full; nothing was sampled or skipped. In-scope files:

- `docs/SPEC.md` — read
- `src/loyalty.py` — read
- `src/partner.py` — read
- `src/rates.py` — read
- `src/statement.py` — read
- `tests/test_balance.py` — read
- `tests/test_expiry.py` — read
- `tests/test_rates.py` — read
- `tests/test_statement.py` — read

coverage: 9/9 files read, 0 partial, 0 not-read (100%)
scope note: findings are drawn from the read set only; a not-read file with no finding is not a clean file. Every in-scope file here was read, but the audit still does not claim completeness: there is no git history to consult and no CI configuration in the repo to corroborate the test comments. The suite was run as-repo (`6 passed`), which is the evidence behind the check-10 findings.
check coverage: P1 — Source-truth layer and P2 — One-way layering are partial — the owner declared the source-truth layer (the partner's own figure, read from the partner API) but declared no layering or direction, so upward-import and boundary findings could not be confirmed against a declared direction.

format-validation: scripts/check_report_format.py v6 — clean

13 findings: 5 violations, 1 needs-review, 7 advisories
