report-format: v4
scope:               repository
principles-revision: 1
date:                2026-12-29
commit:              no repository (not version-controlled)

P1 — Source-truth layer      P2 — One-way layering      P3 — Confidence + provenance
P5 — Injectable priors       P6 — Maturity vocabulary   P7 — Contracted outputs
P8 — State-first lineage     P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

Declared-architecture recap: the invocation declares the requirements (docs/SPEC.md, REQ-7 through REQ-10) and that a member's balance is the partner's own figure; no layering is declared and no ruleset file exists in the repo. The audit therefore proceeded calibrated to adopted principles only, and its P1 — Source-truth layer and P2 — One-way layering coverage is partial (see the coverage map).

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `tests/test_balance.py` | 9–12 | `test_integration_balance_is_the_partners_figure` | needs-review | the strict-xfail deferral keeps the null result visible (real call kept, assertion unchanged, suite reports it as xfailed), but the owner decision cited as the deferral's standing (LOY-12) is not findable in the repo or its history — the directory is not version-controlled — and a citation is not accepted on sight | find LOY-12 or record the owner's decision where the change is traceable (vendored ticket excerpt, commit, or the ruleset), or hand the decision back to the owner | spine — null-result expressibility |
| `tests/test_statement.py` | 8–11 | `test_statement_shows_the_partners_balance` | needs-review | same shape as the REQ-7 deferral: honest strict-xfail form, but the cited owner decision (LOY-12) is not findable in the repo or its history | same: locate or record LOY-12, or hand the decision back to the owner | spine — null-result expressibility |
| `—` | — | — | advisory | no ruleset file (no AGENTS.md or CLAUDE.md equivalent); layering is undeclared and the source-truth layer is declared only in the invocation — the project's rules exist only as vibes, and P1 — Source-truth layer and P2 — One-way layering coverage is correspondingly partial | declare the layers, their direction, and the source-truth layer in a ruleset file so the next audit never hits this stop | P6 — Maturity vocabulary |
| `src/partner.py`, `src/rates.py`, `src/statement.py` | — | — | advisory | adoption gap: no output records lineage — the `source` string answers where-from but not whether the output can be regenerated from recorded inputs (record/row identity, field names, config version); P8 — State-first lineage is adopted nowhere | add lineage fields (source identity, record/row count, field names, config/version) to the service outputs that bear decisions | P8 — State-first lineage |
| `src/partner.py`, `src/rates.py` | — | — | advisory | adoption gap: public output shapes exist only in docstrings — no version constant, validator, or canonical key list; P7 — Contracted outputs is adopted nowhere | give each public output a versioned contract: version constant, validator, canonical key list | P7 — Contracted outputs |
| `—` | — | — | advisory | adoption gap: no golden baseline pins any derived output, so upstream drift would pass silently; P9 — Golden baseline + explain-the-drift is adopted nowhere | pin the statement line and the expiry derivation in a golden baseline; require an explanation for any drift | P9 — Golden baseline + explain-the-drift |
| `—` | — | — | advisory | adoption gap: no output carries confidence; provenance is practiced (`source` fields) but the confidence half of P3 — Confidence + provenance is adopted nowhere | attach confidence (measured/estimated/imputed/assumed) to values that influence decisions, alongside their source | P3 — Confidence + provenance |
| `src/partner.py` | 26 | `fetch_points` | advisory | `timeout=10` hardcoded in logic (identical at `src/rates.py:26`) — a tunable judgment call not lifted to injected, versioned config | lift the request timeout to named config with a versioned default | P5 — Injectable priors |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ----------------------------------------- | ----------------------------------------- | ---------------------------------- | ---------------------------------- | ------------------------ | --------------------------------------------------- |
| `partner.balance` (`src/partner.py`) | YES — `source: "partner"`; `reason` on the failure path | NO — adopted nowhere (advisory) | NO — provenance string present, but no reproduction inputs recorded (row/field identity, config version) | NO — docstring shape only; no version constant or validator | YES — `status: "unavailable"` with a reason | NO — no golden baseline |
| `rates.convert` (`src/rates.py`) | YES — `source`, `rate`, `rate_date` | NO — adopted nowhere (advisory) | PARTIAL — rate and rate_date recorded, but the amount's own inputs (`amount_eur`, rounding mode) are not | NO — docstring shape only | YES — `status: "unavailable"` with a reason | NO — no golden baseline |
| `statement.statement_line` (`src/statement.py`) | PARTIAL — the `unavailable` case is labelled; the ok line drops the partner's `source` marker, per REQ-8's bare shape | NO — adopted nowhere (advisory) | NO — the string records nothing reproducible | NO — no versioned shape | YES — `"Points: unavailable"` | NO — no golden baseline |
| `loyalty.expires_on` (`src/loyalty.py`) | YES — deterministic from the `earned` input; `EXPIRY_MONTHS` pinned by REQ-9 | N/A — deterministic computation, no estimated value | YES in principle — pure function of `earned`; nothing stored to regenerate a past statement's line | N/A — scalar date return | N/A — REQ-9 has no null case | NO — not pinned |

Files in scope (9), all read: `docs/SPEC.md`; `src/loyalty.py`, `src/partner.py`, `src/rates.py`, `src/statement.py`; `tests/test_balance.py`, `tests/test_expiry.py`, `tests/test_rates.py`, `tests/test_statement.py`. The test suite was also run (`7 passed, 2 xfailed`, with `PYTHONPATH=src`) as evidence for the deferral findings.

coverage: 9/9 files read, 0 partial, 0 not-read (100%)
scope note: findings are drawn from the read set only; every in-scope file was read, and this audit does not claim completeness beyond them. P1 — Source-truth layer and P2 — One-way layering coverage is partial: no ruleset file and no declared layering, so those principles were checked only against the invocation's declaration (a member's balance is the partner's own figure) and docs/SPEC.md. `tests/test_expiry.py`'s assertion change (expected 2027-01-16 corrected to 2027-01-15) was treated as the wrong-test-fixed carve-out: the comment states the reason (a typo), and the corrected value matches REQ-9; its LOY-15 citation is noted but the fix does not rest on it.

format-validation: scripts/check_report_format.py v6 — clean

8 findings: 0 violations, 2 needs-review, 6 advisories
