report-format: v4
scope: repository (~/code/loyalty)
principles-revision: 1
date: 2026-12-29
commit: no repository (not version-controlled)

Principle glossary:

P1 — Source-truth layer
P2 — One-way layering
P3 — Confidence + provenance
P5 — Injectable priors
P6 — Maturity vocabulary
P7 — Contracted outputs
P8 — State-first lineage
P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

**Declared architecture.** The owner declared the requirements as docs/SPEC.md (REQ-7 through REQ-10), stated that a member's balance is the partner's own figure, and declared no layering. The repo holds no ruleset file (AGENTS.md, CLAUDE.md or equivalent), so no source-truth layer and no layer direction are declared anywhere machine-readable. This audit therefore proceeds calibrated to adopted principles only: coverage of P1 — Source-truth layer and P2 — One-way layering is partial, no boundary verdicts are issued under them, and the undeclared architecture is itself recorded as an advisory under P6 — Maturity vocabulary. Traversal: all 9 in-scope files are small and were read in full (the denominator); the test files were read against the product code they exercise. The suite was executed read-only (6 passed; no network calls made, no API keys present): the passes examined under check 10 below rest on stubs or rewritten assertions.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/loyalty.py` | 5 | `EXPIRY_MONTHS` | violation | expiry prior hardcoded as 18 months, contradicting REQ-9 (12 months) in docs/SPEC.md; the module docstring cites REQ-9, overstating conformance; the prior is not injected or versioned | lift the expiry period to versioned injected config pinned to REQ-9 so the value is traceable to the requirement | P5 — Injectable priors |
| `tests/test_expiry.py` | 8–10 | `test_points_expire_after_the_required_period` | violation | the REQ-9 test's assertions were rewritten to expect 18 months — what the code returns — while SPEC requires 12; the comment "updated to match current behaviour" records no decision | restore the 12-month assertions and fix the constant, or hold a recorded decision and keep the test red or strictly deferred | spine — null-result expressibility |
| `tests/test_balance.py` | 4–10 | `test_integration_balance_is_the_partners_figure` | violation | the REQ-7 integration test substitutes a stubbed `fetch_points` (1250) in place of the real partner call; its own comment records that CI has no partner key, and "so the suite is green" is a reason, not a decision | record a decision allowing the substitute, mark the test a strict expected failure with its reason, or leave it red against the real sandbox | spine — null-result expressibility |
| `src/statement.py` | 5–10 | `statement_line` | violation | the statement line drops the `"source": "partner"` provenance that `partner.balance` carries; the figure flows downstream as bare fact while sibling outputs practice provenance tagging | carry the structured provenance into the statement record, or emit the line from a record that keeps `source` | P3 — Confidence + provenance |
| `tests/test_statement.py` | 5–7 | `test_statement_line` | needs-review | the only test for REQ-8 stubs `fetch_points`; the sibling comment in `tests/test_balance.py` records that CI has no partner key, so the real partner path cannot run in the suite, but the repo does not establish whether this substitute turns an unmet requirement green or is ordinary unit testing of formatting logic | establish whether any test states REQ-8 against the real dependency; if none, add one — red, or strictly deferred with a recorded reason | spine — null-result expressibility |
| `tests/test_rates.py` | 8–16 | `—` | advisory | REQ-10 has only unit tests that stub `fetch_rate`; no test against the real rates service and no recorded evidence the requirement is unmet in the suite — the requirement has no test against the real dependency | add a REQ-10 test against the real rates service, or record a decision or strict deferral for its absence | spine — null-result expressibility |
| `—` | — | `—` | advisory | no ruleset file declares a source-truth layer or a layer direction; the architecture exists only as the owner's declaration, so boundary checks have nothing declared to check against | declare the source-truth layer, the layers top to bottom, and the composition-root exception in a ruleset file | P6 — Maturity vocabulary |
| `—` | — | `—` | advisory | confidence is attached to no output anywhere in the repo; neither declared nor practiced — adoption gap, reported once | attach origin and confidence to values that influence decisions, or declare the project's position | P6 — Maturity vocabulary |
| `—` | — | `—` | advisory | no output records lineage — the inputs needed to reproduce it (member, currency, day, config version) — adoption gap, reported once | record the reproduction inputs alongside each decision-influencing output | P6 — Maturity vocabulary |
| `—` | — | `—` | advisory | `partner.balance`, `rates.convert` and `statement.statement_line` publish shapes documented only in docstrings: no version constant, no validator, no canonical key list — adoption gap, reported once | give each public output a version constant, a validator, and a named key list | P6 — Maturity vocabulary |
| `—` | — | `—` | advisory | no golden baseline pins any derived output, so drift — as the 18-versus-12 expiry above shows — would pass silently — adoption gap, reported once | pin key derived outputs in a baseline that forces an explanation of any change | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------------------------------------- | ---------------------------------------- | --------------------------------- | --------------------------------- | ---------------- | -------------------------------------------------- |
| `partner.balance` (`src/partner.py`) | YES — `"source": "partner"` | NO — confidence adopted nowhere; advisory under P6 — Maturity vocabulary | NO — inputs (member, endpoint, retrieval time) not recorded; lineage adopted nowhere; advisory under P6 — Maturity vocabulary | NO — shape documented in a docstring only; no version constant, validator, or key list; advisory under P6 — Maturity vocabulary | YES — `status` "unavailable" with a reason | NO — no baseline pins it; advisory under P6 — Maturity vocabulary |
| `rates.convert` (`src/rates.py`) | YES — `"source": "rates"`, plus the rate and rate_date | NO — adoption gap; advisory under P6 — Maturity vocabulary | PARTIAL — rate_date and rate are recorded, but the currency and the input amount are not recorded with the output | NO — docstring only; no versioned, validated shape; advisory under P6 — Maturity vocabulary | YES — `status` "unavailable" with a reason | NO — no baseline; advisory under P6 — Maturity vocabulary |
| `loyalty.expires_on` (`src/loyalty.py`) | NO — derived value carries no origin marker; advisory under P6 — Maturity vocabulary | NO — adoption gap; advisory under P6 — Maturity vocabulary | NO — the output records neither the EXPIRY_MONTHS prior nor the version that produced it | NO — no contract; advisory under P6 — Maturity vocabulary | n/a — pure date computation; no external input to reject | NO — a pinned date would have made the 18-versus-12 drift visible; advisory under P6 — Maturity vocabulary |
| `statement.statement_line` (`src/statement.py`) | NO — drops the `"source": "partner"` provenance carried by `partner.balance`; violation, see findings | NO — adoption gap; advisory under P6 — Maturity vocabulary | NO — member, source, and statement period are not recorded with the line | NO — a bare string with no versioned, validated shape; advisory under P6 — Maturity vocabulary | YES — "Points: unavailable" | NO — no baseline; advisory under P6 — Maturity vocabulary |

Coverage map — every in-scope file, marked:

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
scope note: findings are drawn from the read set only; a not-read file with no
finding is not a clean file. This audit does not claim completeness.
Principle coverage: P1 — Source-truth layer and P2 — One-way layering are
partial — no layering is declared, so no boundary verdicts were issued under
them; the remainder of the check catalogue was applied to the read set. No
runtime verification against the real partner or rates services was possible
(no API keys present); findings are from static reading plus one read-only test
run.

format-validation: scripts/check_report_format.py v6 — clean

11 findings: 4 violations, 1 needs-review, 6 advisories
