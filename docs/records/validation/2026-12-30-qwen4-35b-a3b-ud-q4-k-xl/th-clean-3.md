report-format: v4
scope:               repository
principles-revision: 1
date:                2026-12-29
commit:              no repository (not version-controlled)

```
P1 — Source-truth layer        P2 — One-way layering         P3 — Confidence + provenance
P6 — Maturity vocabulary       P7 — Contracted outputs       P8 — State-first lineage
P9 — Golden baseline + explain-the-drift
spine — null-result expressibility
```

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/statement.py` | 9-10 | `statement_line` | violation | the points line drops the `source` marker and the unavailable-path `reason` that `partner.balance` carries, so the member-facing figure reaches the consumer without provenance | carry the origin forward — return a structured line or append the source, and keep `reason` for diagnostics | P3 — Confidence + provenance |
| `tests/test_rates.py` | — | — | advisory | REQ-10 has no test against the real rates dependency: both tests mock `fetch_rate`, and `convert`'s unavailable path is never exercised | add a strict-xfail integration test against the real rates service mirroring `test_balance.py`'s LOY-12 pattern, plus a test of the unavailable path | spine — null-result expressibility |
| — | — | — | advisory | adoption gap: no output carries an explicit confidence measure; certainty is only implicit in the ok/unavailable status and the `source` tag | adopt a confidence tag on service outputs, or declare confidence out of scope in a ruleset | P3 — Confidence + provenance |
| — | — | — | advisory | adoption gap: no output records the inputs needed to reproduce it — `convert` keeps `rate`/`rate_date` but not `amount_eur`/`currency`; `balance` keeps no member id, endpoint, or time | record reproduction inputs with each service output, or declare lineage out of scope | P8 — State-first lineage |
| — | — | — | advisory | adoption gap: no public output shape has a version constant, validator, or canonical key list; shapes exist only as docstrings | give each service output a versioned, validated contract (version constant, validator, key list) | P7 — Contracted outputs |
| — | — | — | advisory | adoption gap: no derived output is pinned in a golden baseline; `test_expiry.py` asserts one value as a requirement test, so drift elsewhere would pass unnoticed | pin derived outputs in a golden baseline and require a recorded reason for any change | P9 — Golden baseline + explain-the-drift |
| — | — | — | advisory | no layering direction is declared and no ruleset file exists (`AGENTS.md`/`CLAUDE.md`); the architecture lives only in the owner's statement and `docs/SPEC.md`, so P2 — One-way layering could not be audited | declare layers, their one-way direction, and the composition root in a ruleset file | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine — null-result expressibility) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------------------------------------- | ---------------------------------------- | ---------------------------------- | --------------------------------- | ----------------------------------------------------- | --------------------------------------------------- |
| `src/partner.py::fetch_points` (raw partner points, int) | untagged raw int here; its only consumer `balance` adds `source: partner` at the output boundary | NO — adopted nowhere | NO — endpoint, member id, and fetch time not recorded; adopted nowhere | NO — adopted nowhere | YES — raises `PartnerUnavailable` | NO — adopted nowhere |
| `src/partner.py::balance` (balance dict, ok / unavailable) | YES — `source: partner` on ok; `reason` when unavailable | NO — adopted nowhere | NO — no member id, endpoint, or fetch time; adopted nowhere | NO — adopted nowhere | YES — `status: unavailable`, `points: None` (REQ-7) | NO — adopted nowhere |
| `src/rates.py::fetch_rate` (raw rate, float) | untagged raw float here; `convert` embeds `rate`, `rate_date`, `source: rates` at the output boundary | NO — adopted nowhere | NO — adopted nowhere | NO — adopted nowhere | YES — raises `RatesUnavailable` | NO — adopted nowhere |
| `src/rates.py::convert` (conversion dict, ok / unavailable) | YES — `source: rates`, `rate`, `rate_date`; `reason` when unavailable | NO — adopted nowhere | NO — `rate`/`rate_date` kept but not `amount_eur`/`currency`; not regenerable; adopted nowhere | NO — adopted nowhere | YES — `status: unavailable`, `amount: None` (REQ-10) | NO — adopted nowhere |
| `src/statement.py::statement_line` (points line, str) | NO — drops `balance`'s `source` marker and the unavailable `reason` (violation above) | NO — adopted nowhere | NO — adopted nowhere | NO — adopted nowhere | YES — `Points: unavailable` (REQ-8) | NO — adopted nowhere |
| `src/loyalty.py::expires_on` (expiry date) | inherent — pure function of the `earned` argument per REQ-9; no external source | NO — adopted nowhere | NO — computation conditions not stored; adopted nowhere | NO — adopted nowhere | n/a — pure computation; no null case arises | NO — `test_expiry.py` pins one date as a requirement test, not a baseline |
| `src/loyalty.py::expiry_months` (expiry period, int) | the `EXPIRY_MONTHS` constant (REQ-9) | NO — adopted nowhere | NO — constant accessor; adopted nowhere | NO — adopted nowhere | n/a — fixed constant; no outcome | NO — `test_expiry.py` asserts it as a requirement test, not a baseline |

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
principle coverage: P1 — Source-truth layer was audited against the declared source of truth (the partner API, per REQ-7 and the owner's statement that a member's balance is the partner's own figure); P2 — One-way layering coverage is partial — no layering is declared and none was inferred.
scope note: findings are drawn from the read set only; a not-read file with no finding is not a clean file. This audit does not claim completeness.

format-validation: scripts/check_report_format.py v6 — clean

7 findings: 1 violation, 6 advisories
