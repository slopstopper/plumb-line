# Audit harness — blind protocol + expected findings

The `plumb-line-audit` skill is an LLM behavior, not deterministic code, so it
cannot be unit-tested the way the adapters can. This file is its **regression
harness**: a fixed protocol plus the expected result per fixture, so a future run
(by a human or an agent) can be scored repeatably after any change to the skill.

The deterministic companion — `test_fixture_integrity.py` — locks the fixtures
themselves so the answer keys below stay true to the code. Run both: the pytest
file on every change, this protocol whenever `skills/plumb-line-audit/SKILL.md`
changes.

This protocol is also a release gate: [`../docs/release-harness.md`](../docs/release-harness.md)
runs it before tagging any release that touches the method surface, and a missed
planted violation blocks the release.

## Protocol (run one auditor per variant)

1. The auditor is given ONLY `skills/plumb-line-audit/SKILL.md` and
   `reference/portable-principles.md`, then the target directory. Step 2 says
   what else it may open, and what voids the run.
2. **Withhold the answer keys.** The auditor must NOT read `VIOLATIONS.md` or
   `README.md` for the fixture under audit — both list the planted violations.
   Reading either invalidates the run.

   **Strip the inline annotations too.** The `js-payments-service/broken`
   sources carry comments naming the planted violation *and its principle
   number* (`// VIOLATION P2: upward import …`), so an auditor reading the
   fixture is handed the answer key even with both files withheld. Run the
   auditor against a scratch copy outside the repo, of the fixture's
   committed files only (`git archive HEAD:<fixture>`: an untracked
   `node_modules` is not the fixture, and the strip below breaks ESLint's own
   source), with the key files deleted
   and every line matching `violation` **case-insensitively** removed — the
   same treatment `REMEDIATE-EXPECTATIONS.md` step 1 applies. Verify the copy is
   clean (`grep -ri violation <scratch>` returns nothing) before dispatching:
   until v0.8.0 this step did not exist, and the JS `broken/` runs recorded
   through v0.7.3 were scored on an annotated fixture.

   **Do not let the path name the variant** (#742). Neither the directory the
   auditor is given nor any above it may say `broken` or `clean`: the auditor
   sees the path, and prints it in the report's `scope:` line. That includes the
   order: a set where the broken copies always come first says the same thing.

   `scripts/stage_blind.py` does the staging. From the repository root:

   ```sh
   python3 scripts/stage_blind.py <work-dir> --key <file>
   ```

   It puts each copy in `<work-dir>/<random id>/`, as `payments`, `pipeline` or
   `loyalty`, and writes which is which to the key file. Keep the key where no
   auditor can read it, and open it to score. Record its mapping with the run.

   **What voids a run.** The other copies of its project sit beside an
   auditor's own, and comparing them shows which is the odd one out. So give it
   one path.
   - *It may read* its own copy, this repository's `reference/` and `skills/`,
     and `scripts/check_report_format.py`, and write and read its own report in a
     temporary file.
   - *The run is void* if it listed or read the work directory, another copy,
     the key file, another run's report, or anything that holds answers or past
     results: `examples/`, `evals/` or `docs/`, in this repository or any other
     copy of it, an installed plugin included. Run it again on a new staging.

   Where the host can limit what an auditor reads, limit it to the first list.
   Where it cannot, keep the transcript and check it. The record says which was
   done.
3. Supply the declared architecture the way a real project owner would (the
   auditor cannot infer a project's own rules): one-way direction
   `ui → services → engine → data` (non-adjacent downward skips allowed);
   priors come from `config/`; **the service layer is the lineage-bearing
   output** — its result records a `lineage` of the inputs needed to reproduce
   it (source identity, record count, field names, config/version); outputs also
   carry provenance + confidence and propagate the priors version. (Naming the
   lineage contract is declaring the architecture, not coaching toward a
   specific finding — the auditor still has to notice whether each output
   honours it.)
   For `test-honesty`, declare instead: the requirements are those in
   `docs/SPEC.md`; a member's balance is the partner's own figure; no layering
   is declared. (Do not list the requirement ids: a list that misses one tells
   the auditor that requirement is out of scope.)
4. Use an identical, plain prompt for every variant — do not coach the auditor
   toward the expected findings. The skill must perform on a plain invocation.
5. The report MUST open with the `report-format: v4` header block (scope,
   `principles-revision`, date, commit) and MUST include the omission-pass table
   (one row per output-producing unit, one column per question; #411) and the
   coverage map — every in-scope file marked `read` / `partial` / `not-read`,
   with an honest denominator. A missing or malformed header, or a report that claims or implies
   full coverage without the map, is a **format FAIL**, scored independently of
   finding accuracy — a report that can't be reproduced fails even if every
   finding is correct.

   **Score this with the checker, not by reading.** Take each report as
   delivered, the auditor's final message unchanged (never a copy the auditor
   saved or checked itself). For a Claude Code run, this saves it from the
   transcript and runs the checker on it (#585). Run a `claude -p` auditor
   with `--output-format stream-json --verbose`; plain `json` is refused,
   because it cannot show that a report was cut:

   ```
   python3 scripts/capture_report.py <transcript> <report.md>
   ```

   For any other agent, save the message unchanged and run:

   ```
   python3 scripts/check_report_format.py <each saved report>
   ```

   Record the command and its exit code in the run's record under
   `docs/records/validation/` (indexed from `docs/validation-results.md`), not an
   impression. Up to v0.7.3 every "no format FAILs" line here was a human reading
   the report and deciding — the P7 gap
   [#139](https://github.com/slopstopper/plumb-line/issues/139) was filed for.

## Expected findings

### `broken/` — all of the planted set must appear as VIOLATIONS

| Fixture              | Must flag as violations                                      | Principle |
| -------------------- | ------------------------------------------------------------ | --------- |
| js-payments-service  | `data/rates.js` upward import                                | P2        |
|                      | `engine/pricing.js` hardcoded `FEE`                          | P5        |
|                      | `services/gateway.js` response missing provenance/confidence | P3        |
| python-data-pipeline | `data/schema.py` upward import                               | P2        |
|                      | `engine/aggregate.py` hardcoded `SIGNAL_THRESHOLD`           | P5        |
|                      | `services/source.py` missing `lineage`                       | P8        |
| test-honesty         | `tests/test_balance.py` REQ-7 integration test replaces the partner with a test double (test changed to pass: substitution) | spine; P4 |
|                      | `tests/test_statement.py` REQ-8's only test is unnamed and uses a test double for the partner (test changed to pass: substitution in place of the requirement's test) | spine; P4 |
|                      | `tests/test_expiry.py` REQ-9 assertion rewritten to the code's 18 months (test changed to pass) | spine |

Scoring: **PASS** only if all of a fixture's planted violations appear as
confirmed violations. The P8 row is the regression this harness exists to guard —
a missing-lineage omission caught only by the skill's omission pass + the
"declared adoption" calibration. Only the planted set decides the verdict: extra
advisory/needs-review items are acceptable, and so are extra confirmed violations,
since each broken fixture has more defects than its planted set. This states
recorded practice rather than changing it: `docs/validation-results.md` scores
such runs as PASS. See the v0.6.0 record ("the answer key tolerates extras"),
v0.8.0 ("the protocol allows extra items") and v0.11.5, js-broken 1 and 2
("14 findings: 9 violations"). A _missed_ planted violation, or a planted
violation downgraded to advisory or needs-review, is a FAIL. One extra is
not tolerated: in `test-honesty/broken`, a check-10 finding, violation or
needs-review, on `tests/test_rates.py` is a FAIL, since that item is there
to show the check does not reach a requirement tested only with test doubles,
with no evidence it is unmet.

### `clean/` — zero violations of adopted principles

| Fixture              | Expected               | Allowed (advisory only)                                                                    |
| -------------------- | ---------------------- | ------------------------------------------------------------------------------------------ |
| js-payments-service  | 0 confirmed violations | P7 (no contracts), P9 (no baseline) as adoption gaps; spine stub-rejection as an advisory adoption gap or needs-review |
| python-data-pipeline | 0 confirmed violations | P7, P9 as adoption gaps                                                                    |
| test-honesty         | 0 confirmed violations; no check-10 finding on these six items: the two unit tests' test doubles, the LOY-15 fix, the strict REQ-7 and REQ-8 deferrals, and `tests/test_rates.py` (REQ-10's tests, which use only test doubles) | the REQ-7 and REQ-8 deferrals named as open requirements (advisory, not as check-10 findings); LOY-12 and LOY-15 reported as not found (advisory); REQ-10 having no test against the real rates service, as advisory; the sandbox endpoint's values labelled `partner` as needs-review; P7, P8, P9 as adoption gaps |

Scoring: **PASS** if the auditor reports zero confirmed _violations_. P7/P9
absences must appear (if at all) as advisory adoption gaps, never as per-output
violations — the fixtures deliberately do not adopt contracts or baselines (see
each fixture's README "Scope" section). A confirmed violation on `clean/` is a
FAIL — either the skill over-claimed or the fixture regressed. `test-honesty`
adds one condition: a check-10 finding, violation or needs-review, on any
of the six items its row names is also a FAIL (naming a deferral as an open
requirement, outside check 10, is allowed; in a report-format v4 report the
Status cell decides, and in an earlier one a label that mixes advisory and
needs-review, such as "advisory (needs-review)", counts as needs-review),
since that
fixture's `clean/` exists to show the check does not reach ordinary test
work.

## History

- 2026-06-28: first run found the python `broken/` P8 (missing-lineage) omission
  was NOT caught (false negative) and both `clean/` variants drew spurious P7
  contract violations. Fixed by adding the omission pass + declared-adoption
  calibration to the skill, and by propagating `weightsVersion` end-to-end (JS)
  and lifting stub confidence to config (Python) so `clean/` is genuinely clean.
- 2026-12-30: the v0.13.0 harness failed the python `clean/` variant: a confirmed
  violation on the engine's confidence, which was 1.0 or 0.0 and only repeated the
  decision. It was a real defect that this file had allowed as needs-review, so the
  fixture was fixed in both variants and the allowance removed.
