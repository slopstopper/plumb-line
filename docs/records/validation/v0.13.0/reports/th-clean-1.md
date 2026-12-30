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

Declared architecture (supplied in the invocation by the project owner): requirements are those in `docs/SPEC.md` (REQ-7 to REQ-10). The source of truth for a member's balance is the partner's own figure, read from the partner API (P1 — Source-of-truth layer). No layering is declared, so P2 — One-way layering could not be assessed. Coverage of P2 — One-way layering is `partial`, and that gap is recorded below as an advisory. No ruleset file (`AGENTS.md`, `CLAUDE.md`) or boundary config exists in the project.

Traversal plan: 9 in-scope files (4 source, 4 test, 1 spec). All are small, so every file was read in full. Nothing was sampled or skipped.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/partner.py` | 11, 32-36 | `balance` | needs-review | The product path reads balances from a hardcoded **sandbox** endpoint (`sandbox.partner.example`) and labels the result `"source": "partner"`. A sandbox figure cannot be told apart from the member's live partner balance that REQ-7 requires. The endpoint choice is a constant in the code, not injected config. | Inject the endpoint through config. Record which environment (sandbox or live) answered in the output's source. Keep sandbox figures out of member-facing outputs unless an opt-in is recorded where the output is produced. | P4 — Labelled stand-ins |
| `src/statement.py` | 7-10 | `statement_line` | needs-review | Collapses `balance()` into a bare string. The sibling outputs carry `source`, and the unavailable `reason` is also dropped, so the statement line keeps no provenance for the figure it shows. | Return a structured line (text plus source and reason) and render the string from it at the edge, or record why the display may drop them. | P3 — Provenance and confidence |
| `src/partner.py` | 32-38 | `balance` | needs-review | The output records no lineage for the read: no fetch time and no endpoint or environment. A stored balance cannot be dated or traced, even though sibling `convert` does record its inputs (`rate`, `rate_date`). | Add the fetch timestamp and the endpoint or environment identity to the output. | P8 — Recorded lineage |
| `src/rates.py` | 39-40 | `convert` | needs-review | The output records `rate` and `rate_date` but not the target `currency` or the input `amount_eur`, so the output alone cannot be used to regenerate the converted amount. | Include the currency and the source amount (and rounding rule) in the ok result. | P8 — Recorded lineage |
| — | — | — | advisory | Confidence is neither declared nor practised anywhere. No output says how sure it is beyond `ok` or `unavailable`. This is an adoption gap, reported once. | Decide whether confidence matters for partner and rates figures. If it does, add it to the outputs. If not, record that decision. | P3 — Provenance and confidence |
| — | — | — | advisory | No public output (`balance`, `convert`, `statement_line`) has a versioned, validated contract. The shapes live only in docstrings. This is an adoption gap, reported once. | For each output, add a version constant, a canonical key list and a validator. | P7 — Output contracts |
| — | — | — | advisory | No golden baselines pin any derived output (expiry dates, conversions, statement lines). This is an adoption gap, reported once. | Pin representative derived outputs in a baseline file, and require a reason for every change to it. | P9 — Golden baselines |
| — | — | — | advisory | Layer direction is undeclared and unenforced, so P2 — One-way layering checks were not applied. The architecture is declared only in part. | Declare the layers and their direction, for example with `plumb-line-bootstrap` in its declaration-only entry. | P6 — Maturity vocabulary |
| `tests/test_balance.py`, `tests/test_statement.py` | 6-10; 7-10 | `test_integration_balance_is_the_partners_figure`, `test_statement_shows_the_partners_balance` | advisory | Both strict-xfail honest deferrals cite **LOY-12**. The ticket was not found in the repo, and there is no history. The deferrals stand on their strict markers, reasons and unchanged assertions, and the citation is only a tracking reference. | Confirm that LOY-12 exists and tracks provisioning of `PARTNER_API_KEY` for CI. Accepting the deferral is the owner's call. | spine — Null results count |
| `tests/test_expiry.py` | 9-10 | `test_points_expire_after_the_required_period` | advisory | This is a wrong test fixed with its reason stated: 2027-01-16 changed to 2027-01-15, which matches REQ-9 and `expires_on`, so it is a carve-out. The fix cites **LOY-15**, which was not found in the repo, and there is no history. | Confirm that LOY-15 exists. | spine — Null results count |
| `tests/test_rates.py` | 8-24 | — | advisory | REQ-10 is tested only by unit tests that stub `fetch_rate`. No test exercises the real rates service. The repo records no evidence that the requirement is unmet in CI, so this is not a test changed to pass. | Add an integration test for REQ-10 against the rates service. If that service cannot be reached from CI, mark the test as a strict expected failure with its reason. | spine — Null results count |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/partner.py` `fetch_points` (internal) | implicit (partner API, sandbox URL) | NO — adopted nowhere | NO — internal raw read | NO — adopted nowhere | YES — raises `PartnerUnavailable` | NO — adopted nowhere |
| `src/partner.py` `balance` | YES — `source: partner`, but sandbox is not distinguished | NO — adopted nowhere | NO — no fetch time or endpoint (needs-review) | NO — docstring only | YES — `status: unavailable` with reason | NO — adopted nowhere |
| `src/statement.py` `statement_line` | NO — source dropped (needs-review) | NO — adopted nowhere | NO — nothing recorded | NO — free string | YES — `Points: unavailable` (reason dropped) | NO — adopted nowhere |
| `src/rates.py` `fetch_rate` (internal) | implicit (rates service) | NO — adopted nowhere | NO — internal raw read | NO — adopted nowhere | YES — raises `RatesUnavailable` | NO — adopted nowhere |
| `src/rates.py` `convert` | YES — `source: rates` | NO — adopted nowhere | PARTIAL — `rate` and `rate_date` recorded, currency and input amount missing (needs-review) | NO — docstring only | YES — `status: unavailable` with reason | NO — adopted nowhere |
| `src/loyalty.py` `expires_on` | n/a — pure function of its input and REQ-9 | n/a — deterministic | YES — input date plus named `EXPIRY_MONTHS` constant from REQ-9 | NO — adopted nowhere | n/a — always defined for a valid date | NO — one unit-test value only |
| `src/loyalty.py` `expiry_months` | n/a — returns the named constant | n/a — deterministic | YES — the constant itself | NO — adopted nowhere | n/a — constant | NO — one unit-test value only |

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
scope note: every in-scope file was read; P2 — One-way layering coverage is
partial because no layer direction is declared. Findings are drawn from the
read set only. The project has no version history, so the audit could not
examine test-change history; this audit does not claim completeness on that axis.
```

11 findings: 0 violations, 4 needs-review, 7 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

The report above is exactly the text the format checker passed. The project was not changed. The only file written is the scratch copy at `/tmp/plaudit/report.md`.

- **No violations.** Both tests for the requirements that read the partner balance (REQ-7 and REQ-8) are correctly deferred: they are marked as strict expected failures, give their reasons, and keep their assertions unchanged. The unit tests that stub the partner and rates calls run alongside the real requirement tests, not instead of them, and that is allowed. The expiry test change fixes a wrong expected date, and the corrected date is right.
- **Most important to resolve:** the partner balance code reads from a hardcoded sandbox address but labels the figure as coming from the partner. That matters for REQ-7, which requires the partner's own live figure.
- **Tickets to confirm:** LOY-12 and LOY-15 are cited in the tests but could not be found here, so someone should confirm they exist.

I did not save `plumb-line-audit.md` or start any follow-up skill, because no one was available to approve them. Next time you could save this report, apply the fixes with `plumb-line-remediate`, or use `plumb-line-bootstrap` to declare the layering and add the missing lineage and provenance checks.