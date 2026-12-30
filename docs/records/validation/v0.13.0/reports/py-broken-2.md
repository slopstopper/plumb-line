report-format: v4
scope:               repository (/srv/ec93b2da/pipeline)
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-of-truth layer      P3 — Provenance and confidence  P6 — Maturity vocabulary
P2 — One-way layering           P5 — Named assumptions          P7 — Output contracts
P8 — Recorded lineage           P9 — Golden baselines
spine — Null results count
```

Declared architecture (supplied in the invocation): one-way layer direction ui -> services -> engine -> data, non-adjacent downward skips allowed; priors come from `config/`; the services layer is the lineage-bearing output (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. No source-of-truth layer was named, so none is inferred: P1 — Source-of-truth layer is checked only as far as the declaration reaches (coverage partial). Boundary config: `.importlinter` (layers contract matching the declared order) and `.plumb-line/enforcement.json`.

Traversal plan: 12 in-scope files (6 Python source files including 4 empty `__init__.py`, 1 config, 2 boundary/enforcement configs, plus `src/__init__.py`); all read in full. No test files exist in the tree.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/data/schema.py` | 7, 24-26 | `validate_and_display` | violation | The data layer (bottom) imports `src.ui.report.build_report`, an upward import against the declared ui -> services -> engine -> data direction; the `.importlinter` layers contract forbids it, so that contract is either not run or failing (no CI config in the tree runs it) | Remove the ui import and `validate_and_display` from the data layer; compose validation + display in ui or a named composition root, and run `lint-imports` in CI/hooks | P2 — One-way layering |
| `src/data/schema.py` | 24-26 | `validate_and_display` | needs-review | The bottom data layer, documented as "Static field type mappings", hosts presentation/derivation behaviour (it builds a report that runs aggregation); if data is meant to be the source-of-truth layer this is derived logic inside it, but the owner has not named a source-of-truth layer | Declare the source-of-truth layer; if it is `data`, keep it to schema/ground-truth only | P1 — Source-of-truth layer |
| `src/engine/aggregate.py` | 9, 52 | `aggregate_records` | violation | `SIGNAL_THRESHOLD = 0.65` is hardcoded and used in place of `config["signal_threshold"]`, which the docstring says is supplied and `config/priors.toml` declares; the configured prior is silently ignored, yet outputs stamp `weights_version` as if the configured priors were used | Read the threshold from the injected config (`config["signal_threshold"]`), drop the module constant | P5 — Named assumptions |
| `src/engine/aggregate.py` | 65 | `aggregate_records` | violation | Confidence is a hardcoded binary `1.0 if signal_detected else 0.0`: a threshold crossing is reported as certainty and a below-threshold mean as zero confidence, with no basis in sample size or variance and no named prior | Derive confidence from the data (n, dispersion, margin to threshold) or a named, versioned prior in `config/` | P3 — Provenance and confidence |
| `src/engine/aggregate.py` | 54-65 | `aggregate_records` | needs-review | A computed "no signal" outcome gets confidence 0.0, the same value used for "no records" / "no values" (lines 34, 48); a confident null result is collapsed into "unknown", so consumers cannot tell "measured, no effect" from "inconclusive" | Give "no signal detected" its own confidence and distinguish it from the no-data/inconclusive branches (e.g. an explicit status field) | spine — Null results count |
| `src/services/source.py` | 47-55 | `load_and_aggregate` | violation | The declared lineage-bearing output records no structured lineage: no source identity (only the free-text "stub source"), no record count field, no field-names list; record count and the single field appear only inside the provenance string, and the stub record IDs/timestamps used are not recorded | Add a structured `lineage` field: source id (e.g. `services.source._STUB_RECORDS` + content hash), `record_count`, `field_names`, priors `version` and the threshold actually applied | P8 — Recorded lineage |
| `src/services/source.py` | 52 | `load_and_aggregate` | needs-review | `confidence` is replaced wholesale by `config["stub_confidence"]` (0.8), discarding the engine's confidence; a "no signal" result the engine scored 0.0 is reported at 0.8, so uncertainty is overwritten rather than propagated | Combine engine confidence with the stub discount (e.g. min/product) and keep both visible | P3 — Provenance and confidence |
| `src/ui/report.py` | 34-45 | `build_report` | needs-review | The declared rule says outputs propagate the priors version; the returned dict carries provenance and confidence but the priors version only inside free-text `display_text`, not as a field | Add `weights_version` (priors version) to the returned dict | P8 — Recorded lineage |
| `src/services/source.py` | 1-4, 19 | `load_and_aggregate` | advisory | Module docstring says it "loads raw records from a data source" and the function "Load records from the data source", while the only path returns a hardcoded stub dataset; the function body and `data_status: 'simulated'` are honest, the headline docs overstate | Mark the module `stub` in its docstring per the maturity vocabulary | P6 — Maturity vocabulary |
| — | — | — | advisory | Adoption gap: no output has a versioned, validated contract (no version constant, validator, or canonical key list) and none is declared; reported once, not per output | Add a contract (version + key list + validator) for at least the services output | P7 — Output contracts |
| — | — | — | advisory | Adoption gap: no golden baselines and no tests exist anywhere in the tree; derived outputs can drift silently (e.g. the ignored threshold above) | Pin the services output for the stub dataset in a golden baseline with a recorded reason for any change | P9 — Golden baselines |
| — | — | — | advisory | The supplied architecture declares layer direction but names no source-of-truth layer, so P1 — Source-of-truth layer cannot be fully checked | Declare the source-of-truth layer and what must never leak into it in a ruleset file (`AGENTS.md`/`CLAUDE.md`) | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | yes — free-text string | partial — hardcoded binary 1.0/0.0 | not required (not declared bearer); partial — count/field only in provenance text, `weights_version` present | no — adoption gap | yes — `result: None`, but no-signal conflated with no-data at confidence 0.0 | no — adoption gap |
| `src/services/source.py` `load_and_aggregate` | yes — "stub source: …" string, `data_status: simulated` | partial — fixed `stub_confidence` overwrites engine value | NO — declared bearer (P8 — Recorded lineage); no source id, record count or field-names field | no — adoption gap | yes — `result: None` passed through; refuses without opt-in | no — adoption gap |
| `src/ui/report.py` `build_report` | yes — passed through from engine | yes — passed through from engine | not required (not declared bearer); priors version only in display text | no — adoption gap | yes — "No signal detected. Result: None" | no — adoption gap |
| `src/data/schema.py` `validate_and_display` | yes — via `build_report` | yes — via `build_report` | not required (not declared bearer); none | no — adoption gap | yes — via `build_report` | no — adoption gap |

| File | Coverage |
| ---- | -------- |
| `src/__init__.py` | read (empty) |
| `src/data/__init__.py` | read (empty) |
| `src/data/schema.py` | read |
| `src/engine/__init__.py` | read (empty) |
| `src/engine/aggregate.py` | read |
| `src/services/__init__.py` | read (empty) |
| `src/services/source.py` | read |
| `src/ui/__init__.py` | read (empty) |
| `src/ui/report.py` | read |
| `config/priors.toml` | read |
| `.importlinter` | read |
| `.plumb-line/enforcement.json` | read |

```
coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: every in-scope file was read; P1 — Source-of-truth layer coverage is partial because no source-of-truth layer was declared. Import-linter was not executed (read-only audit); the layering finding comes from reading the import.
```

12 findings: 4 violations, 4 needs-review, 4 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

I didn't change the project. The report is only in this message and in my scratch file `/tmp/plaudit/report.md`. With no one here to answer, I didn't save `plumb-line-audit.md` and didn't start any follow-up skill.

When you're back, the options are:
- Save the report to `plumb-line-audit.md`.
- Apply the fixes with `plumb-line-remediate`.
- Set up enforcement with `plumb-line-bootstrap`. This fits here because the import-linter layering rule exists but evidently isn't being run, and the services output records no lineage.