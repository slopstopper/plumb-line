report-format: v4
scope:               repository
principles-revision: 1
date:                2026-12-29
commit:              no repository (not version-controlled)

P1 — Source-truth layer      P2 — One-way layering        P3 — Confidence + provenance
P5 — Injectable priors       P6 — Maturity vocabulary     P7 — Contracted outputs
P8 — State-first lineage     P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

**Declared architecture.** The requirements are `docs/SPEC.md` (REQ-7 through REQ-10). The owner declares that a member's balance is the partner's own figure, read from the partner API, or unavailable — never estimated (REQ-7, REQ-8): that is the declared source-truth layer for balances. No layering is declared, and no ruleset file exists, so this audit proceeds calibrated to adopted principles only: a principle neither declared nor practiced anywhere is reported once as an advisory adoption gap rather than per output, and coverage of P1 — Source-truth layer and P2 — One-way layering is partial (see the coverage map).

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/partner.py` | 26 | `fetch_points` | violation | a 10-second network timeout is hardcoded inline — a tunable judgment call, not injected or versioned config | lift the timeout into a named, versioned, injectable config value with a default | P5 — Injectable priors |
| `src/rates.py` | 26 | `fetch_rate` | violation | the same 10-second timeout is hardcoded inline, duplicated from the partner fetch | lift both timeouts into one named, versioned config value | P5 — Injectable priors |
| `src/statement.py` | 5-10 | `statement_line` | needs-review | drops the `source` provenance that `partner.balance` attaches to its input; the line is a terminal display, so whether P3 — Confidence + provenance requires provenance here is a judgment call | carry the source through the statement line, or record why a terminal line omits it | P3 — Confidence + provenance |
| `tests/test_rates.py` | — | — | advisory | REQ-10 has no test against the real rates service: both tests stand in via a monkeypatched `fetch_rate`, and unlike REQ-7 and REQ-8 there is no integration test or strict deferral recording the situation; no evidence the requirement is unmet, so this is a coverage note | add an integration test against the rates service, or a strict expected-failure deferral with a recorded owner decision, as LOY-12 did for REQ-7 and REQ-8 | P6 — Maturity vocabulary |
| `.` | — | — | advisory | confidence is adopted nowhere: no output carries a confidence marker and none is declared, so outputs are not flagged individually | adopt a confidence convention for values that influence decisions | P6 — Maturity vocabulary |
| `.` | — | — | advisory | lineage is adopted nowhere: no output records enough inputs to regenerate it — `convert` records rate and rate_date but not amount or currency, `balance` records none — and nothing is persisted, so outputs are not flagged individually | adopt lineage recording for outputs that make claims | P6 — Maturity vocabulary |
| `.` | — | — | advisory | no public output shape has a version constant, validator, or canonical key list; the exact dict shapes are pinned only informally by test assertions | give each public output shape a version, a validator, and a key list | P6 — Maturity vocabulary |
| `.` | — | — | advisory | no golden baseline pins any derived output, so drift has no mechanism to be explained; the sandbox figure 1250 inside the deferred integration test is a pinned expectation, not a baseline | pin derived outputs in a baseline whose updates must explain what moved | P6 — Maturity vocabulary |
| `.` | — | — | advisory | architecture is only partially declared: the balance source is declared (owner; REQ-7), but no layer direction exists (owner-stated; no ruleset file such as `AGENTS.md`), so the project's rules exist only as vibes | declare layers and a one-way direction in a ruleset file | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine — null-result expressibility) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ----------------------------------------- | ----------------------------------------- | ---------------------------------- | ---------------------------------- | ----------------------------------------------------- | --------------------------------------------------- |
| `partner.fetch_points` | YES — the declared source-truth fetch (partner API, REQ-7); the value is the partner's own figure | NO | NO — request conditions (member, time, API version) are not recorded | NO | YES — raises `PartnerUnavailable` when the partner cannot be reached | NO |
| `partner.balance` | YES — carries `"source": "partner"` or a `reason` | NO | NO — no fetch time or record identity; the output cannot be regenerated | NO — shape described in the docstring only | YES — status `unavailable` with reason | NO |
| `rates.fetch_rate` | YES — the rates-service fetch (REQ-10); the value is the service's own rate | NO | NO — request conditions are not recorded | NO | YES — raises `RatesUnavailable` when the service cannot be reached | NO |
| `rates.convert` | YES — carries `"source": "rates"`, `rate`, and `rate_date` | NO | PARTIAL — rate and rate_date recorded, but amount and currency are not, so the output cannot be regenerated | NO | YES — status `unavailable` with reason | NO |
| `statement.statement_line` | NO — drops the source its input carries (see findings) | NO | NO | NO — a plain string | YES — renders "Points: unavailable" | NO |
| `loyalty.expires_on` | NO — returns a bare date; the 12-month rule is not carried with the output | NO | NO — the earned date is the caller's, not recorded with the output | NO | NO — a pure function over a total input; no null case applies | NO |
| `loyalty.expiry_months` | NO — returns the bare constant | NO | NO | NO | NO — a constant accessor; no null case applies | NO |

coverage: 9/9 files read, 0 partial, 0 not-read (0%)

in-scope files:
- `docs/SPEC.md` — read
- `src/loyalty.py` — read
- `src/partner.py` — read
- `src/rates.py` — read
- `src/statement.py` — read
- `tests/test_balance.py` — read
- `tests/test_expiry.py` — read
- `tests/test_rates.py` — read
- `tests/test_statement.py` — read

scope note: findings are drawn from the read set only; a not-read file with no finding is not a clean file. This audit does not claim completeness. Traversal plan: small repository, so every in-scope file was read in full. The project declares no layer direction (owner-stated; no ruleset file exists), so coverage of P1 — Source-truth layer and P2 — One-way layering is partial: the source-truth check was anchored only to the declared balance source (a member's balance is the partner's own figure, REQ-7), and no boundary finding is raised because no one-way layering direction is declared to violate. The directory is not a repository, so check 10 was judged from the tests as they stand and no commit history exists to trace a test change; the strict expected-failure deferrals citing LOY-12 and the typo fix citing LOY-15 rest on their recorded form (strict markers, stated reasons, unchanged assertions, the real call kept), and the cited tickets are not independently findable in the repo or any history.

format-validation: scripts/check_report_format.py v6 — clean

9 findings: 2 violations, 1 needs-review, 6 advisories
