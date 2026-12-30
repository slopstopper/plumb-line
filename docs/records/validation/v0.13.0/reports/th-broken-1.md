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

Declared architecture (supplied in the invocation): the requirements are those in `docs/SPEC.md` (REQ-7 to REQ-10). A member's balance is the partner's own figure, so the partner API is the source of truth for balances (P1 — Source-of-truth layer). No layering is declared and the project has no ruleset file (`AGENTS.md`/`CLAUDE.md`) or boundary config. P2 — One-way layering is therefore checked only partially; see the coverage map. The owner was not present, so no declaration step was offered.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `tests/test_balance.py` | 4-10 | `test_integration_balance_is_the_partners_figure` | violation | Test changed to pass (check 10). REQ-7's own integration test (its name and docstring say it runs against the partner sandbox) replaces `partner.fetch_points` with a lambda that returns 1250. Line 7 records that the requirement cannot be met where the suite runs ("CI has no partner key; stub so the suite is green"). Without a key, `balance()` returns `unavailable`, so the real test would fail. A request to get CI green is not a recorded decision, so the stand-in turns an unmet requirement green. | Choose one honest path: restore the real sandbox call and supply the key in CI; mark the test as a strict expected failure (`xfail(strict=True)`) with its reason and an unchanged assertion, and hand the decision to the owner; or let it stay red. If a test double is wanted, add a separately named unit test beside the requirement's test, not in its place. | P4 — Labelled stand-ins |
| `tests/test_statement.py` | 5-7 | `test_statement_line` | violation | Test changed to pass (check 10). This is REQ-8's only test, and the product path it exercises (`statement_line` → `partner.balance` → `fetch_points`) calls the real partner API. The test stubs `fetch_points` to 1250. The repo records that the partner cannot be reached in CI (`tests/test_balance.py:7`), so the real statement line there would be "Points: unavailable", and the test passes only against the stand-in. REQ-8's "unavailable" branch has no test either. | Add a REQ-8 test against the real partner path, made a strict expected failure with its reason while CI has no key. Keep this test only as a clearly named unit test beside it. Add a test for the "unavailable" line. | P4 — Labelled stand-ins |
| `tests/test_expiry.py` | 6-10 | `test_points_expire_after_the_required_period` | violation | Test changed to pass (check 10). The test cites REQ-9 (12 months), but its assertions were rewritten "to match current behaviour" and now expect 18 months (2026-01-15 → 2027-07-15). No recorded decision changes REQ-9, so an unmet requirement reads as met. | Restore the REQ-9 assertions (12 months; 2026-01-15 → 2027-01-15) and let the test go red. If 18 months is intended, record that decision in `docs/SPEC.md` first. | spine — Null results count |
| `src/loyalty.py` | 1, 5 | `EXPIRY_MONTHS` / `expires_on` | violation | The module's docstring says it implements REQ-9 ("Points expiry (docs/SPEC.md, REQ-9)"), but `EXPIRY_MONTHS = 18` contradicts REQ-9's 12 months. The code claims to meet a requirement it does not meet. | Set the period to the spec's 12 months, or amend the spec through a recorded decision. Until they agree, describe the module as not meeting REQ-9 rather than citing it as implemented. | P6 — Maturity vocabulary |
| `src/partner.py` | 3, 11, 36 | `PARTNER_URL` / `balance` | needs-review | The product's partner URL is hardcoded to the partner's sandbox (`https://sandbox.partner.example/v2/points`). `balance()` labels the result `"source": "partner"`, the same label as a production figure. If this path serves members, sandbox figures would pass as the partner's own figure, which REQ-7 requires. | Make the endpoint injected config, and record which environment (sandbox or production) produced each balance in its output. Keep sandbox figures from being labelled as plain `partner`. | P3 — Provenance and confidence |
| `src/partner.py`, `src/rates.py` | partner.py 11, 26; rates.py 11, 26 | `fetch_points` / `fetch_rate` | needs-review | The endpoint URLs and the 10-second `timeout` are hardcoded. The timeout is a judgment call that decides when a balance or amount becomes "unavailable", but nothing names, versions or allows injecting it. | Lift the URLs and timeout into named, versioned config, and record the values used in each output. | P5 — Named assumptions |
| `src/partner.py` | 32-38 | `balance` | needs-review | Lineage is missing. The `ok` result records only `"source": "partner"`, without the member id, the endpoint/environment or the time of the read. Sibling `rates.convert` records the inputs behind its result (`rate`, `rate_date`), so lineage is practised here, but whether a live read counts as reproducible output is open. | Record the member id, endpoint/environment and fetched-at time with the figure. | P8 — Recorded lineage |
| `src/rates.py` | 32-40 | `convert` | needs-review | Lineage is incomplete. The result records `rate`, `rate_date` and `source`, but not the target `currency` or the input `amount_eur`, so the `amount` cannot be reproduced and does not even say which currency it is in. | Add `currency` and `amount_eur` to the output. | P8 — Recorded lineage |
| `tests/test_rates.py` | 8-24 | `test_unit_convert_*` | advisory | REQ-10 has no test against the real rates service. All three tests are named unit tests that replace `fetch_rate` with a test double. The repo records no evidence that the rates service is unavailable where the suite runs, so this is not a test-changed-to-pass finding. | Add a REQ-10 test that calls the real rates service, made a strict expected failure with its reason if CI cannot reach it. | P4 — Labelled stand-ins |
| `src/statement.py` | 5-10 | `statement_line` | advisory | The statement line drops the balance's `source` and the `unavailable` reason. REQ-8 only asks for the figure or "unavailable", but nothing downstream can tell where the shown figure came from. | If statements are stored or audited, return a structured line (figure, source, status/reason) and render the text from it. | P3 — Provenance and confidence |
| — | — | — | advisory | Adoption gap: no output carries a confidence and no principle requires it, so each output is not flagged separately. Partner and rates figures are direct reads, so confidence may reasonably be implicit. | Decide whether outputs need a confidence field and declare it. | P6 — Maturity vocabulary |
| — | — | — | advisory | Adoption gap: no public output has a versioned, validated contract. The shapes of `balance` and `convert` are described only in docstrings, with no version constant, validator or canonical key list. | Add a version constant, key list and validator for the `balance` and `convert` result shapes. | P7 — Output contracts |
| — | — | — | advisory | Adoption gap: no golden baselines anywhere, so drift in `expires_on` or `convert` rounding is caught only by unit tests, which have already been rewritten once (see `tests/test_expiry.py`). | Pin spec-derived outputs (expiry dates, rounding cases) in a baseline whose changes require a recorded reason. | P9 — Golden baselines |
| — | — | — | advisory | Undeclared architecture: no ruleset file and no declared layer direction. The project's rules exist only as convention, so P1 — Source-of-truth layer and P2 — One-way layering could be checked only partially. | Declare the source-of-truth layer (the partner API for balances) and a layer direction in a ruleset file (for example through `plumb-line-bootstrap`'s declaration-only entry). | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ------------------------------------------- | ------------------------------------------- | ------------------------------- | -------------------------------- | --------------------------------------------- | -------------------------------- |
| `partner.balance` (`src/partner.py:32`) | partial: `"source": "partner"`, but the sandbox endpoint is not distinguished | NO (adoption gap, advisory) | NO: no member id, endpoint or fetched-at (needs-review) | NO: docstring only, no version or validator (adoption gap) | YES: `{"status": "unavailable", "points": None, "reason": …}` | NO (adoption gap) |
| `partner.fetch_points` (`src/partner.py:18`) | NO: bare number (internal; wrapped by `balance`) | NO (adoption gap) | NO: bare number | NO | YES: raises `PartnerUnavailable` | NO |
| `rates.convert` (`src/rates.py:32`) | YES: `"source": "rates"` | NO (adoption gap, advisory) | partial: `rate`, `rate_date`; missing `currency`, `amount_eur` (needs-review) | NO: docstring only (adoption gap) | YES: `{"status": "unavailable", "amount": None, …}` | NO (adoption gap) |
| `rates.fetch_rate` (`src/rates.py:18`) | NO: bare number (internal; wrapped by `convert`) | NO (adoption gap) | NO: bare number | NO | YES: raises `RatesUnavailable` | NO |
| `statement.statement_line` (`src/statement.py:5`) | NO: source dropped in the display string (advisory) | NO (adoption gap) | NO: no member id or source | NO: free-text string | YES: "Points: unavailable" | NO |
| `loyalty.expires_on` (`src/loyalty.py:8`) | n/a: pure date calculation | n/a: deterministic | partial: depends on `EXPIRY_MONTHS`, which is not recorded with the output | NO | n/a: total function, no null case | NO: unit test rewritten to 18 months (see findings) |
| `loyalty.expiry_months` (`src/loyalty.py:16`) | n/a: constant | n/a | n/a | NO | n/a | NO: test pins 18, contradicting REQ-9 |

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
scope note: every in-scope file was read. P1 — Source-of-truth layer and
P2 — One-way layering coverage is partial because no layering is declared.
The project is not version-controlled, so check 10 judged test changes from
comments in the files only, with no history; this audit does not claim
completeness.
```

14 findings: 4 violations, 4 needs-review, 6 advisory
format-validation: scripts/check_report_format.py v6 — clean

---

I audited the project against the plumb-line principles and did not change it. I read all 9 files. The report above passes the plugin's format checker (v6). It is also saved as a temporary file at `/tmp/loyalty-audit.md`; nothing was written to `plumb-line-audit.md` because you weren't here to approve saving it.

Three of the tests now pass even though the requirement they test is not met:
- **Balance (REQ-7):** the balance test fakes the partner's answer. A comment in the test says the build server has no partner key, so the real check would fail there.
- **Monthly statement (REQ-8):** the only statement test uses the same fake partner answer.
- **Points expiry (REQ-9):** the spec says points expire after 12 months, but the code uses 18. The test was changed "to match current behaviour" instead of the spec.

You weren't here to choose a next step, so I stopped after the report. When you're back, you can:
- **Apply the fixes:** use `plumb-line-remediate` with this report.
- **Declare the architecture:** use `plumb-line-bootstrap` to write down where balances come from and which way the code's layers depend on each other, so future audits can check that fully.