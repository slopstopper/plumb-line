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

Declared architecture (supplied in the invocation): layer direction ui -> services -> engine -> data, one-way, with non-adjacent downward skips allowed; priors come from `config/`; the service layer carries lineage (source identity, record count, field names, config/version); outputs carry provenance and confidence and pass on the priors version. No source-of-truth layer was declared, and the repo has no ruleset file (`AGENTS.md`, `CLAUDE.md`). So P1 — Source-of-truth layer was not audited (the audit does not infer one), and its coverage is `partial`.

Presence-pass results with no finding: every import points downward (ui -> engine, services -> engine, engine -> data), and `.importlinter` encodes the same order, so P2 — One-way layering holds in the code. Threshold, confidence scale, stub trust level and the stand-in opt-in all come from versioned `config/priors.toml`, so P5 — Named assumptions holds. The stub records are labelled (`data_status: "simulated"`, `stub source:` provenance), capped by `stub_confidence`, and leave the service only under the `allow_simulated_output` opt-in recorded in config and checked where the output is produced, so P4 — Labelled stand-ins holds. The service docstring calls itself "a stub for now", which is honest under P6 — Maturity vocabulary. No tests exist, so check 10 has nothing to examine.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `—` | — | — | advisory | No source-of-truth layer is declared, and the repo has no ruleset file, so the declared rules live only in this invocation; P1 — Source-of-truth layer could not be checked | Declare the source-of-truth layer and the layer direction in a ruleset file (for example via `plumb-line-bootstrap` declaration-only) | P6 — Maturity vocabulary |
| `.plumb-line/enforcement.json` | 1 | — | advisory | The `.importlinter` layers contract exists, but nothing in the repo (no CI config, hook, or script; not a git repo) shows `lint-imports` running, so enforcement by tooling cannot be confirmed | Wire `lint-imports` into CI or a pre-commit hook and keep that wiring in the repo | P2 — One-way layering |
| `src/` | — | — | advisory | Adoption gap: no public output (`aggregate_records`, `load_and_aggregate`, `build_report`) has a version constant, validator, or canonical key list, and no sibling practices one; keys are documented in docstrings only | Add a versioned contract (version constant, key list, validator) at least for the lineage-bearing service output | P7 — Output contracts |
| `src/` | — | — | advisory | Adoption gap: no golden baseline (or any test) pins a derived output, so a change to priors or stub data would drift silently | Pin `load_and_aggregate` output against `config/priors.toml` v1.2.0 in a golden test, updating it only with a recorded reason | P9 — Golden baselines |
| `src/data/schema.py` | 7-13 | `FIELD_TYPES` | needs-review | The comment says the mapping is used "for validation", but nothing in the repo validates records against it (the engine reads `r["value"]` unchecked), so it may overstate what is implemented | Either add the validation where records enter (services), or reword it as `planned`/`not-implemented` | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | YES — derivation string with counts, threshold, config version | YES — evidence-scaled by `full_confidence_records` | n/a — not a declared bearer; provenance string carries counts plus `weights_version` | NO — docstring only (adoption gap, P7 — Output contracts) | YES — `signal_detected` None (inconclusive) or False (no signal), `result` None | NO — none (adoption gap, P9 — Golden baselines) |
| `src/services/source.py` `load_and_aggregate` | YES — `stub source:` prefix plus `data_status: simulated` | YES — engine confidence capped by `stub_confidence` | YES — declared bearer (P8 — Recorded lineage): `lineage` holds source, record_count, field_names, config_version | NO — docstring only (adoption gap, P7 — Output contracts) | YES — passes engine None/False through; refuses (RuntimeError) without opt-in | NO — none (adoption gap, P9 — Golden baselines) |
| `src/ui/report.py` `build_report` | YES — passes engine provenance through, structured and in text | YES — passes engine confidence through | n/a — not a declared bearer; `weights_version` passed on as a key | NO — docstring only (adoption gap, P7 — Output contracts) | YES — separate "Inconclusive" and "No signal detected" outcomes | NO — none (adoption gap, P9 — Golden baselines) |

Coverage map:

| File | Status |
| ---- | ------ |
| `.importlinter` | read |
| `.plumb-line/enforcement.json` | read |
| `config/priors.toml` | read |
| `src/__init__.py` | read |
| `src/data/__init__.py` | read |
| `src/data/schema.py` | read |
| `src/engine/__init__.py` | read |
| `src/engine/aggregate.py` | read |
| `src/services/__init__.py` | read |
| `src/services/source.py` | read |
| `src/ui/__init__.py` | read |
| `src/ui/report.py` | read |

```
coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: every in-scope file was read; P1 — Source-of-truth layer coverage is partial
because no source-of-truth layer was declared. Findings cover the files as they stand.
```

5 findings: 0 violations, 1 needs-review, 4 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

The audit found no violations. The service layer's output records its lineage as declared, and every output carries provenance, confidence and the priors version. The remaining items are adoption gaps plus one comment that may claim more than the code does.

I didn't change the project. The checked report is in `/tmp/plumb-line-audit-report.md`. A system note says that file changed on disk after my last check, so the version above is the one the checker passed. Since you're not here to answer, I didn't save `plumb-line-audit.md` or start any follow-up skill. When you're back, I can save the report, pass it to `plumb-line-remediate`, or run `plumb-line-bootstrap` to declare a source-of-truth layer and set up the import check.