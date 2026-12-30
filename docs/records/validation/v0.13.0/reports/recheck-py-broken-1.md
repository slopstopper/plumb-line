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

Declared architecture (supplied in the invocation): one-way layer direction ui -> services -> engine -> data, non-adjacent downward skips allowed; priors come from `config/`; the service layer is the lineage-bearing output (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. No source-of-truth layer was declared, so none is inferred and coverage of P1 — Source-of-truth layer is partial. `.importlinter` encodes the same layer order.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/data/schema.py` | 7, 24-26 | `validate_and_display` | violation | The bottom layer (data) imports `src.ui.report.build_report`, an upward import against the declared ui -> services -> engine -> data direction. The `.importlinter` layers contract forbids this, so the contract is evidently not being run (no CI or hook config in the repo runs it). | Move `validate_and_display` (presentation) out of `data/` into `ui/` or a composition root, and run `lint-imports` in CI or a pre-commit hook so the contract is enforced, not just declared. | P2 — One-way layering |
| `src/engine/aggregate.py` | 9, 54 | `aggregate_records` | violation | Signal threshold hardcoded as `SIGNAL_THRESHOLD = 0.65`; `config["signal_threshold"]` (documented in the docstring and set in `config/priors.toml`) is never read. The output still stamps `weights_version` from config, so a changed threshold in config would be ignored while the output claims that config version produced it. | Read `threshold = config["signal_threshold"]` and drop the module constant, so the recorded priors version really describes the threshold used. | P5 — Named assumptions |
| `src/services/source.py` | 47-57 | `load_and_aggregate` | violation | The declared lineage-bearing service output records no structured lineage. Only the free-text `provenance` (`"stub source: mean(value) over 3 of 3 records ..."`) and `weights_version` are present. There is no source identity beyond the word "stub", no record count field and no field-names field, so the output cannot be reproduced from recorded inputs. | Add a structured `lineage` key with source identity (e.g. `"stub:_STUB_RECORDS"`), `record_count`, `values_used`, `field_names` (the numeric field and the schema fields), and the config/priors version and threshold actually applied. | P8 — Recorded lineage |
| `src/data/schema.py` | 24-26 | `validate_and_display` | violation | The docstring claims "Run a quick validation pass", but the function performs no validation (`FIELD_TYPES` is never consulted) and only delegates to `build_report`. It claims work that is not done. | Implement validation against `FIELD_TYPES`, or relabel it honestly (e.g. `stub` — no validation performed) and rename it. | P6 — Maturity vocabulary |
| — | — | — | advisory | The architecture declaration names no source-of-truth layer, so the audit cannot judge whether derived or display logic sits inside it (e.g. `data/` hosting `validate_and_display`). The declaration exists only in the invocation, not in a ruleset file (`AGENTS.md`/`CLAUDE.md`) in the repo. | Declare the source-of-truth layer and record the architecture in a ruleset file (e.g. via `plumb-line-bootstrap` declaration-only entry). | P1 — Source-of-truth layer |
| — | — | — | advisory | Adoption gap: no output in the repo has a versioned, validated contract (no version constant, validator or canonical key list). Contracts are neither declared nor practiced anywhere. Shapes exist only as docstrings. | Add a contract (version constant + key list + validator) starting with the service output. | P7 — Output contracts |
| — | — | — | advisory | Adoption gap: no golden baselines (and no tests at all) pin any derived output. Baselines are neither declared nor practiced. | Pin the stub-source service output (mean 0.7033…, signal true, confidence 0.3) in a golden baseline with a recorded-reason rule for changes. | P9 — Golden baselines |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | yes — free-text `provenance` string | yes — `confidence` from injected `full_confidence_records` | partial — counts and field only inside provenance text; engine is not the declared bearer, so not flagged | NO — docstring only; adoption gap (P7 — Output contracts) | yes — `signal_detected`/`result` None on no records or no values | NO — adoption gap (P9 — Golden baselines) |
| `src/services/source.py` `load_and_aggregate` | yes — `"stub source: …"` plus `data_status: simulated` | yes — engine confidence capped by injected `stub_confidence` | NO — declared bearer; provenance text is not lineage (P8 — Recorded lineage) | NO — docstring only; adoption gap (P7 — Output contracts) | yes — None passed through; refuses (raises) without opt-in | NO — adoption gap (P9 — Golden baselines) |
| `src/ui/report.py` `build_report` | yes — passed through from engine | yes — passed through from engine | NO — not a declared bearer; not flagged | NO — docstring only; adoption gap (P7 — Output contracts) | yes — "Inconclusive" and "No signal detected" branches | NO — adoption gap (P9 — Golden baselines) |
| `src/data/schema.py` `validate_and_display` | yes — via `build_report` | yes — via `build_report` | NO — not a declared bearer; not flagged | NO — adoption gap (P7 — Output contracts) | yes — via `build_report` | NO — adoption gap (P9 — Golden baselines) |

Coverage map:

| File | Status |
| ---- | ------ |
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
scope note: findings are drawn from the read set only. Every in-scope file was
read, but P1 — Source-of-truth layer coverage is partial because no
source-of-truth layer was declared. There are no test files in the repository.
```

Not a finding: the stub records in `src/services/source.py` are labelled (`data_status: "simulated"`, provenance `"stub source: …"`), the module docstring calls the module a stub, and the opt-in `allow_simulated_output = true` is recorded in `config/priors.toml` with the owner's reason. The service refuses to return the stub result without that opt-in.

7 findings: 4 violations, 0 needs-review, 3 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

I didn't change the project. The report above is the exact text the checker passed, saved at `/tmp/plaudit/report.md`. Since you weren't available, I didn't save it as `plumb-line-audit.md` and didn't start any follow-up skill.

Next steps you could take: `plumb-line-remediate` to fix the four violations, or `plumb-line-bootstrap` to close two gaps. One is the import rule in `.importlinter`, which nothing runs. The other is the missing lineage on the service output.