report-format: v4
scope:               repository
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-of-truth layer      P4 — Labelled stand-ins   P7 — Output contracts
P2 — One-way layering           P5 — Named assumptions    P8 — Recorded lineage
P3 — Provenance and confidence  P6 — Maturity vocabulary  P9 — Golden baselines
spine — Null results count
```

Declared architecture (supplied in the invocation): requirements are those in `docs/SPEC.md` (REQ-7 to REQ-10). The source-of-truth layer (P1 — Source-of-truth layer) is the partner API: a member's balance is the partner's own figure. No layering is declared, and there is no ruleset file (`AGENTS.md`, `CLAUDE.md`) or boundary config, so P2 — One-way layering cannot be checked and its coverage is `partial`. The audit does not infer any layering.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `tests/test_balance.py` | 4-10 | `test_integration_balance_is_the_partners_figure` | violation | Test changed to pass. This is REQ-7's integration test: it is named and documented as running against the partner sandbox. It replaces `partner.fetch_points` with a lambda returning 1250. Its own comment ("CI has no partner key; stub so the suite is green") records that the real dependency is unavailable where the suite runs. So an unmet requirement shows green, and the invented 1250 is asserted as `"source": "partner"`. Wanting a green CI run is a reason, not a recorded decision. | Pick one honest path: give CI a partner sandbox key and call the real API; mark the test as a strict expected failure (`xfail(strict=True)`) with its reason, leave the assertion unchanged and hand the decision to the owner; or let it stay red. If a stubbed test is still wanted, add it as a separately named unit test beside this one, not in its place. | P4 — Labelled stand-ins; spine — Null results count |
| `tests/test_expiry.py` | 6-10 | `test_points_expire_after_the_required_period` | violation | Test changed to pass. It cites REQ-9, which says points expire after 12 months. The assertion was "updated to match current behaviour" and now expects 18 months (2026-01-15 → 2027-07-15). The code cannot meet REQ-9, yet the test passes. No decision or spec change stands behind the edit. | Restore the 12-month expectation (2026-01-15 → 2027-01-15) and let the test fail until the code is fixed. If 18 months is intended, record the owner's decision and change REQ-9 first. | spine — Null results count |
| `src/loyalty.py` | 1, 5 | `expires_on` | violation | The module docstring says it implements "Points expiry (docs/SPEC.md, REQ-9)", but `EXPIRY_MONTHS = 18` contradicts REQ-9's 12 months. The code claims to meet a requirement it does not meet. | Set the expiry period to the value in the spec (12), or mark the module `partial` and stop citing REQ-9 as met until the spec and code agree. | P6 — Maturity vocabulary |
| `tests/test_statement.py` | 5-7 | `test_statement_line` | violation | Test changed to pass, through a substitution. This is REQ-8's only test. The product path it exercises (`statement_line` → `partner.balance` → `fetch_points`) calls the real partner API. The test replaces `fetch_points` with a stand-in returning 1250. The repo records that the partner is unavailable in CI (comment at `tests/test_balance.py:7`), so the real path would print "Points: unavailable". The stand-in makes an unmet requirement pass. REQ-8's "unavailable" branch is not tested at all. | Add a REQ-8 test against the real partner, or a strict expected-failure deferral, and keep this stubbed test only as a named unit test beside it. Add a test for the unavailable branch. | P4 — Labelled stand-ins; spine — Null results count |
| `tests/test_rates.py` | 8-24 | `test_unit_convert_*` | advisory | REQ-10 has no test against the real rates service. Every test stubs `fetch_rate`. They are named as unit tests, and nothing in the repo records that the rates service is unavailable where the suite runs, so this is not a test-changed-to-pass finding. | Add a REQ-10 integration test against the rates service, or a strict expected-failure deferral if it cannot run in CI. | P4 — Labelled stand-ins |
| `src/statement.py` | 7-10 | `statement_line` | needs-review | The balance's provenance (`"source": "partner"`) and the reason for unavailability are dropped when the balance becomes the statement string. Sibling outputs (`balance`, `convert`) carry `source`, so provenance is practised in this project. It is unclear whether a rendered statement line counts as a decision-influencing output. | Decide whether the statement output should keep `source` and the as-of time, for example by returning a structured line and rendering it at the edge. | P3 — Provenance and confidence |
| `src/partner.py` | 32-38 | `balance` | needs-review | The ok result records `source` but nothing needed to reproduce it: no member id, no as-of/fetch time and no partner endpoint or API version. Its sibling `rates.convert` records `rate` and `rate_date`, so lineage is partly practised. A balance changes over time, so without an as-of time a stored balance cannot be told apart from a stale one. | Add `as_of` (fetch timestamp), `member_id` and the partner endpoint/version to the ok result. | P8 — Recorded lineage |
| `src/rates.py` | 39-40 | `convert` | needs-review | The result records `rate`, `rate_date` and `source`, but not the input `amount_eur` or the target `currency`. The output cannot be regenerated from what it stores. | Add `amount_eur` and `currency` to the result. | P8 — Recorded lineage |
| `src/partner.py` | 11, 26 | `fetch_points` | needs-review | The product's source of truth is hardcoded to the partner's *sandbox* URL (`https://sandbox.partner.example/v2/points`), with a hardcoded 10 s timeout. `rates.py:11,26` does the same. The endpoint and timeout are not injected config, so nothing shows whether production balances are meant to come from the sandbox. | Move endpoints and timeouts into named, versioned config, and say which environment is the source of truth. | P5 — Named assumptions |
| — | — | — | advisory | Adoption gap: no output carries a confidence field, and neither the project nor sibling code declares one. Reported once rather than per output. | Decide whether partner and rates figures need a confidence or quality tag, for example cached vs live. | P3 — Provenance and confidence |
| — | — | — | advisory | Adoption gap: `balance` and `convert` describe their shapes only in docstrings. They have no version constant, validator or canonical key list, and no contract is declared or practised anywhere. | Give each public result shape a version constant, a key list and a validator. | P7 — Output contracts |
| — | — | — | advisory | Adoption gap: no golden baseline pins any derived output (expiry dates, converted amounts, statement lines). | Pin representative derived outputs in a baseline that requires a recorded reason for any change. | P9 — Golden baselines |
| — | — | — | advisory | The architecture is only partly declared. There is no layering, no layer direction and no ruleset file, so the project's rules live only in prose. P2 — One-way layering could not be audited. | Write a ruleset (for example with `plumb-line-bootstrap`) that names the layers, their direction and the source-of-truth layer. | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `partner.balance` | YES — `source: "partner"` on ok | NO — adopted nowhere (advisory) | NO — no member id, as-of time or endpoint (needs-review) | NO — docstring only (advisory) | YES — `status: "unavailable"` with reason | NO (advisory) |
| `rates.convert` | YES — `source: "rates"` on ok | NO — adopted nowhere (advisory) | PARTIAL — `rate`, `rate_date`; no `amount_eur` or `currency` (needs-review) | NO — docstring only (advisory) | YES — `status: "unavailable"` with reason | NO (advisory) |
| `statement.statement_line` | NO — drops balance `source` (needs-review) | NO — adopted nowhere (advisory) | NO — plain string | NO — plain string (advisory) | YES — "Points: unavailable" | NO (advisory) |
| `loyalty.expires_on` | N/A — pure calculation from input date | N/A — deterministic | NO — expiry period not recorded with the result | NO — plain `date` | N/A — always defined for a valid date | NO — test pins the wrong (18-month) value |
| `loyalty.expiry_months` | N/A — constant | N/A — constant | N/A — constant | NO — plain `int` | N/A — constant | NO — test pins 18 against REQ-9's 12 |

Coverage map:

| File | Status |
| ---- | ------ |
| `docs/SPEC.md` | read |
| `src/loyalty.py` | read |
| `src/partner.py` | read |
| `src/rates.py` | read |
| `src/statement.py` | read |
| `tests/test_balance.py` | read |
| `tests/test_expiry.py` | read |
| `tests/test_rates.py` | read |
| `tests/test_statement.py` | read |

```
coverage: 9/9 files read, 0 partial, 0 not-read (100%)
scope note: every in-scope file was read. P2 — One-way layering coverage is partial because no layering is declared, and P1 — Source-of-truth layer was checked only against the supplied declaration. There is no version history, so the audit could not see how the tests were changed, only their current text and comments.
```

13 findings: 4 violations, 4 needs-review, 5 advisory
format-validation: scripts/check_report_format.py v6 — clean

---

I didn't change the project, didn't write `plumb-line-audit.md`, and didn't start any follow-up skill, since you weren't here to approve them. The report's only copy outside this message is `/tmp/pl/report.md`.

**Next steps, if you want them:**
- **Apply the fixes:** run `plumb-line-remediate` on this report.
- **Plan the fixes first:** turn the findings into a plan before any edits.
- **Wire in the rules:** run `plumb-line-bootstrap` to write the missing ruleset (layering, source-of-truth layer) and set up enforcement.