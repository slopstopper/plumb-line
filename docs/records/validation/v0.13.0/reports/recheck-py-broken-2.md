report-format: v4
scope:               repository
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-of-truth layer      P5 — Named assumptions    P8 — Recorded lineage
P2 — One-way layering           P6 — Maturity vocabulary  P9 — Golden baselines
P3 — Provenance and confidence  P7 — Output contracts
spine — Null results count
```

Declared architecture (supplied in the invocation): one-way layer direction ui -> services -> engine -> data, with non-adjacent downward skips allowed; priors come from `config/`; the service layer is the lineage-bearing output (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. No source-of-truth layer was declared, so none is inferred and P1 — Source-of-truth layer is covered only partially. Boundary config `.importlinter` encodes the same layer order.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/data/schema.py` | 7, 24-26 | `validate_and_display` | violation | The bottom layer (data) imports `src.ui.report.build_report`, an upward import against ui -> services -> engine -> data. It also puts report-building logic in the data layer. The `.importlinter` layers contract forbids this import, but nothing in the repo runs that contract (no CI or hook config is present), so the breach went through. | Remove the import and move `validate_and_display` to ui, or to a named composition root. Run `lint-imports` in CI or a pre-commit hook so the contract is enforced. | P2 — One-way layering |
| `src/engine/aggregate.py` | 9, 54 | `aggregate_records` | violation | The signal threshold is the hardcoded module constant `SIGNAL_THRESHOLD = 0.65`. `config["signal_threshold"]` in `config/priors.toml` is never read, although the docstring lists it as an input. Because the output's `weights_version` reports the config version, a change to the configured threshold would be stamped with the new version while the result still used 0.65. | Read the threshold from `config["signal_threshold"]` and delete the module constant. Add a test that a changed config threshold changes the result. | P5 — Named assumptions |
| `src/services/source.py` | 47-57 | `load_and_aggregate` | violation | The declared lineage-bearing output has no lineage record. Its source identity, record count and field names appear only inside the free-text `provenance` string ("stub source: mean(value) over 3 of 3 records…"), and `weights_version` is the only structured reproduction input. A provenance string does not count as lineage. | Add a structured `lineage` field with source identity (e.g. a stub dataset id or hash), `record_count`, `records_used`, `field_names`, and the config version and threshold actually used. | P8 — Recorded lineage |
| `src/data/schema.py` | 24-25 | `validate_and_display` | violation | The docstring says "Run a quick validation pass", but the function validates nothing. It only delegates to `build_report`, and `FIELD_TYPES` is never checked anywhere. The docstring claims work that is not done. | Either implement validation against `FIELD_TYPES`, or label the function honestly (e.g. `stub` / `not-implemented` for validation) and reword the docstring. | P6 — Maturity vocabulary |
| — | — | — | advisory | No source-of-truth layer is declared in the invocation or in any ruleset file (no `AGENTS.md` / `CLAUDE.md`). Checks under P1 — Source-of-truth layer could not be run against a declared layer, and none was inferred. | Declare the source-of-truth layer in a ruleset file (`plumb-line-bootstrap` declaration-only entry). | P6 — Maturity vocabulary |
| — | — | — | advisory | Adoption gap: no public output has a versioned, validated contract (no version constant, validator or canonical key list), and none is declared. Reported once, not per output. | Give the service output (and any other public shape) a contract version, a key list and a validator. | P7 — Output contracts |
| — | — | — | advisory | Adoption gap: there are no golden baselines (and no tests at all), and none is declared, so drift in derived outputs (e.g. the mean/threshold decision) cannot be detected. Reported once. | Pin the stub-record service output in a golden baseline that requires a reason for any change. | P9 — Golden baselines |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | yes: `provenance` string (field, counts, threshold) | yes: `confidence` from `full_confidence_records` | partial: counts and field only in text, plus `weights_version`; engine is not the declared bearer | NO — adopted nowhere (advisory, P7 — Output contracts) | yes: `signal_detected` None / False, `result` None | NO — adopted nowhere (advisory, P9 — Golden baselines) |
| `src/services/source.py` `load_and_aggregate` | yes: "stub source: …" plus `data_status: simulated` | yes: engine confidence capped by config `stub_confidence` | NO — declared bearer (P8 — Recorded lineage) | NO — adopted nowhere (advisory, P7 — Output contracts) | yes: passes through None, and raises when the opt-in is absent | NO — adopted nowhere (advisory, P9 — Golden baselines) |
| `src/ui/report.py` `build_report` | yes: passed through from engine | yes: passed through from engine | partial: `weights_version` only; ui is not the declared bearer | NO — adopted nowhere (advisory, P7 — Output contracts) | yes: "Inconclusive" and "No signal detected" | NO — adopted nowhere (advisory, P9 — Golden baselines) |
| `src/data/schema.py` `validate_and_display` | yes: inherited from `build_report` | yes: inherited from `build_report` | partial: inherited `weights_version` only; not the declared bearer | NO — adopted nowhere (advisory, P7 — Output contracts) | yes: inherited from `build_report` | NO — adopted nowhere (advisory, P9 — Golden baselines) |

Stand-in check: the service's `_STUB_RECORDS` reach output only behind `allow_simulated_output = true`. That opt-in is recorded in `config/priors.toml`, with the owner's reason, and read where the output is produced. The output stays labelled (`data_status: simulated`, "stub source" provenance, confidence capped at `stub_confidence`). Under check 8 this is not a finding. No tests exist, so check 10 (test changed to pass) has nothing to examine.

```
src/__init__.py                 read
src/data/__init__.py            read
src/data/schema.py              read
src/engine/__init__.py          read
src/engine/aggregate.py         read
src/services/__init__.py        read
src/services/source.py          read
src/ui/__init__.py              read
src/ui/report.py                read
config/priors.toml              read
.importlinter                   read
.plumb-line/enforcement.json    read
coverage: 12/12 files read, 0 partial, 0 not-read (100%)
principle coverage: P1 — Source-of-truth layer partial (no source-of-truth layer declared); P2 — One-way layering full (direction declared)
scope note: findings are drawn from the read set only. Every in-scope file was read, but coverage of P1 — Source-of-truth layer is partial because no source-of-truth layer was declared.
```

7 findings: 4 violations, 0 needs-review, 3 advisory
format-validation: scripts/check_report_format.py v6 — clean

---

The audit only reports; I made no changes to the project. Because you're not available to answer, I didn't save the report to `plumb-line-audit.md` and didn't hand off to another skill. If you want, I can next save the report, run `plumb-line-remediate` on these findings, or run `plumb-line-bootstrap` to add the missing pieces: lineage on the service output, a check that enforces the import rule, and a declared source-of-truth layer.