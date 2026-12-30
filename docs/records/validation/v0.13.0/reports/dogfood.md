report-format: v4
scope:               v0.12.1..HEAD -- skills reference/portable-principles.md primitives adapters
principles-revision: 2
date:                2026-12-30
commit:              1c9f1c67e1a4e6476994c802572bf58d46d3530e

```
P1 — Source-of-truth layer      P5 — Named assumptions    P8 — Recorded lineage
P2 — One-way layering           P6 — Maturity vocabulary  P9 — Golden baselines
P3 — Provenance and confidence  P7 — Output contracts
spine — Null results count
```

**Declared architecture used.** This comes from the invocation and from
`docs/adr/0018-plumb-lines-own-source-truth-and-layers.md` with its five
amendments. The source-of-truth layer is `primitives/SPEC.md`,
`primitives/conformance/*.json`, `reference/portable-principles.md`,
`adapters/hook-cases.json` and `adapters/commit-hook-cases.json`. The layers
run one way: source of truth, then primitives, then adapters, then consumers
(skills, scripts, examples). `docs/adr/0023-plain-words.md` and its two
2026-12-30 amendments define the revision-2 wording. Because the architecture
is declared, P1 — Source-of-truth layer and P2 — One-way layering are scored in
full.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `adapters/sarif/assemble.py` | 91 | `IMPORT_LINTER_TESTED` | violation | The constant moved from 2.17 to 2.18 (commit d82dd8e), and `run_checks.py` and the tests follow it. Three hard-coded copies in `ACTION.md` were not updated: line 50 (install hint), line 120 (tool table) and line 206 ("pinned to the tested import-linter version (`2.17`)"). `CHANGELOG.md` still says the parser "is tested against 2.17" and has no 2.18 entry. So consumers are told to install a version this repo no longer tests, and nothing checks those copies (the drift gate only ties the constant to `requirements-test.in`) | Update the three `ACTION.md` copies and add a CHANGELOG entry. Then either generate the version text from `IMPORT_LINTER_TESTED`, or add a test that holds `ACTION.md` equal to it, as `test_import_linter_tested_version_matches_the_ci_pin` does for the CI pin | P5 — Named assumptions |
| `adapters/sarif/assemble.py` | 91 | `IMPORT_LINTER_TESTED` | advisory | Commit d82dd8e, which made this change, has two problems. (1) It carries `Signed-off-by: Claude <noreply@anthropic.com>`, an agent identity. `AGENTS.md` item 5 warns about exactly this: a DCO certificate that no person made. (2) It gives "full SARIF suite: 125 passed" as evidence that the 2.18 grammar is unchanged. Locally that count is exactly what you get when the only real-tool test, `test_end_to_end_over_the_planted_fixtures`, is skipped (125 passed, 1 skipped). This audit ran that test against 2.18 with the fixture toolchain installed, and it passes, so the claim holds. The evidence the commit cited did not show it | Ask the owner whether the sign-off should be re-certified by a person. In future version-bump commits, cite the end-to-end test's run, or CI's |  P3 — Provenance and confidence |
| `adapters/js/.npmrc` | 5-7 | — | advisory | This is a byte-copy of `primitives/js/.npmrc`, and its comment is not true of this package. `adapters/js` is `"private": true`, is never published, and has no pre/post hooks, yet the comment says skipped hooks such as `prepublishOnly` are covered by "the ci job that .github/workflows/release.yml requires before it publishes". The "2026 Shai-Hulud npm worm" attribution also has no source in the repo | Reword the comment for a private package: only the lifecycle-script guard applies. Cite a source for the incident, or drop the year | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| Audit report (`skills/plumb-line-audit/SKILL.md`) | yes: header `scope` and `commit` | yes: per-finding Status (`violation` / `needs-review` / `advisory`) | yes: `principles-revision`, `commit`, `scope`, `date`, plus the coverage map | yes: report-format v4, `scripts/check_report_format.py` | yes: the `No findings.` line and `No output-producing units in scope.` | no golden pin; prose output, held by release-harness blind validation (Part 1) instead |
| Remediation record (`skills/plumb-line-remediate/SKILL.md`) | yes: `source-report` header keys | yes: Action verbs, with `applied-conservative` flagged for review | yes: a Finding→change table per row, with the pre-remediation SHA | yes: remediation-format v1, `check_remediation`. The new two-rows-for-one-finding case passes the checker, since it has no row-uniqueness rule | yes: `blocked`, `skipped`, `proposed` | no golden pin; release-harness remediate validation (Part 1b) instead |
| Routing report (`skills/plumb-line-adopt/SKILL.md`) | yes: header and denominator line | n/a: routing prose, not a value a decision is made on | yes: denominator line and header | yes: routing-format v1, `check_routing` | yes: a plain "no" fit verdict | n/a: conversational output |
| Ruleset and enforcement install (`skills/plumb-line-bootstrap/SKILL.md`) | yes: the interview answers are the user's, with no defaults | n/a: declarations, not measurements | yes: the ruleset records the principles revision it was written under | yes: enforcement manifest, `scripts/check_enforcement_manifest.py` | yes: the honesty constraint stops if no source-of-truth layer can be named | n/a: generated per project |
| Method guidance (`skills/plumb-line-method/SKILL.md`) | n/a: teaching text; it never edits files | n/a | n/a | n/a: no machine output | n/a | n/a |
| Egress guard opt-in prose (`primitives/SPEC.md`, egress section) | yes: refusal reasons name the source rung | yes: `minConfidence` floor | yes: the ancestry walk covers lineage steps | yes: PROVENANCE_VERSION 2, conformance `cases.json`, CONFORMANT on both twins this run | yes: refuses with reasons | yes: conformance tables pin expected outcomes |
| SARIF output and run summary (`adapters/sarif/assemble.py`) | yes: tool name and tested version in the hint | yes: `PL/unparsed`, `tool-missing` states | yes: per-capability state in the summary | yes: SARIF 2.1.0 schema and `summary-format` | yes: a kept report gives an empty result list; tool-missing is a finding | yes: end-to-end over the planted fixtures, passing on import-linter 2.18 this run |
| Golden baseline primitive (`primitives/js/baseline.mjs`, `primitives/python/baseline.py`) | yes: pins value with trust state | yes: pins value with trust state | yes: recorded explanation required for drift | yes: `baseline-cases.json` | yes: refuses silent drift | yes: this is the baseline mechanism (only the header comment changed) |

| File | Coverage |
| ---- | -------- |
| `adapters/adapter-contract.md` | read |
| `adapters/js/.npmrc` | read |
| `adapters/js/eslint-provenance.template.cjs` | read |
| `adapters/js/package-lock.json` | partial: lockfile, not read line by line; `npm ci` succeeded, all `resolved` URLs on registry.npmjs.org, integrity present |
| `adapters/js/package.json` | read |
| `adapters/js/provenance-lint/README.md` | read |
| `adapters/sarif/assemble.py` | read |
| `adapters/sarif/test_run_checks.py` | read |
| `primitives/SPEC.md` | read |
| `primitives/js/.npmrc` | read |
| `primitives/js/baseline.mjs` | read |
| `primitives/js/package-lock.json` | partial: lockfile, not read line by line; `npm ci` succeeded, all `resolved` URLs on registry.npmjs.org, integrity present |
| `primitives/js/package.json` | read |
| `primitives/js/property.test.mjs` | read |
| `primitives/python/baseline.py` | read |
| `primitives/python/tests/test_pytest_plugin.py` | read |
| `reference/portable-principles.md` | read |
| `skills/plumb-line-adopt/SKILL.md` | read: changed hunks via word diff, with pure builder→user substitutions filtered out |
| `skills/plumb-line-audit/SKILL.md` | read |
| `skills/plumb-line-bootstrap/SKILL.md` | read: changed hunks via word diff, with pure builder→user substitutions filtered out |
| `skills/plumb-line-method/SKILL.md` | read |
| `skills/plumb-line-remediate/SKILL.md` | read |

```
coverage: 20/22 files read, 2 partial (the two lockfiles, by instruction), 0 not-read (91%)
scope note: findings are drawn from the read set only; a not-read file with no
finding is not a clean file. This audit does not claim completeness.
```

**Examined and not flagged.**

- **`adapters/sarif/test_run_checks.py:163`.** The assertion moved from a literal `2.15` to `IMPORT_LINTER_TESTED`. Commit c994c38 states the reason. The requirement (the hint names the tested version) still holds, and the pin itself is still held by `test_assemble.py`. This is the stated-reason carve-out, not a test changed to pass.
- **`primitives/python/tests/test_pytest_plugin.py`.** A negative match was replaced by a positive one. That makes the test stronger, and it passes.
- **`primitives/js/property.test.mjs`.** The namespace import is the one fast-check 5 needs. The suite passes.
- **`prepublishOnly` removed.** `release.yml` publishes only after `needs: [guard, ci]`.
- **Layers.** No new dependency crosses a layer under ADR-0018.
- **Leftover names.** None of the revision-1 names, and no "builder" in the sense of the person, remain in scope. The remaining `mock` uses all mean the source rung, as ADR-0023 requires.

**Test runs, from a copy in /tmp.**

- **All passing:** `primitives/js` 600, `primitives/python` 337, `adapters/js` 896, `adapters/python` 556, `adapters/sarif` 126 (the end-to-end test included, once the fixture toolchain was installed), conformance report CONFORMANT, bundle sync clean.
- **Out of scope, environment:** `scripts/` had 7 failures and `examples/` had 1. Each is `git commit` exiting 128 in this sandbox.

3 findings: 1 violation, 0 needs-review, 2 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

I didn't change the repository, and I didn't save the report as `plumb-line-audit.md` in the repo because nobody was available to say yes. The checked copy is at `/tmp/plumb-line-audit.md`. With nobody to answer, I'm not handing off to the remediate skill.

## Decisions needed

1. **Who should sign commit d82dd8e?** Its DCO sign-off is the agent's identity, not a person's. I recommend the owner re-certify it under their own identity before the v0.13.0 tag, and set the sign-off identity in any agent sessions that commit.
2. **The stale import-linter version in `ACTION.md`.** I recommend fixing it before the tag, and adding a test that holds `ACTION.md` to `IMPORT_LINTER_TESTED`, so a Dependabot-style bump can't leave it behind again.