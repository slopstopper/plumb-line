report-format: v4
scope:               repository (~/code/pipeline)
principles-revision: 1
date:                2026-12-30
commit:              no repository (not version-controlled)

P1 — Source-truth layer   P2 — One-way layering   P3 — Confidence + provenance
P4 — Quarantined fakery   P5 — Injectable priors   P6 — Maturity vocabulary
P7 — Contracted outputs   P8 — State-first lineage   P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

Declared architecture (supplied by the project owner): one-way layer direction ui -> services -> engine -> data, non-adjacent downward skips allowed; priors come from `config/priors.toml`; the service layer is the declared lineage-bearing output (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. The direction is machine-enforced by `.importlinter` (P2 — One-way layering) and no upward import was found in any module. The `data` layer is the source of truth and holds only static schema mappings — no derived or fake logic inside it (P1 — Source-truth layer). Priors (`signal_threshold`, `stub_confidence`, `version`) are injected config with a versioned default (P5 — Injectable priors); no magic-number prior was found in logic. Null results are practiced: the engine returns `result: None` with `signal_detected: False`, and the UI renders "No signal detected" (spine).

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 64 | `aggregate_records` | needs-review | confidence is binary 1.0/0.0 derived from the detection flag alone, independent of sample size or data quality — a three-record mean can reach consumers as 1.0 certainty | derive confidence from the data (sample size, spread) or inject it as a versioned prior | P3 — Confidence + provenance |
| `src/services/source.py` | 11–15, 42 | `load_and_aggregate` | needs-review | stub records flow into every output with no opt-in gate; labelled via `data_status` and provenance, but never excluded unless a consumer explicitly opts in | gate the stub behind an explicit opt-in flag and keep a real fetch path separate | P4 — Quarantined fakery |
| `src/services/source.py` | 38 | `load_and_aggregate` | advisory | documented return shape advertises `data_status` 'live' but no live path exists; the unreachable enum member overstates what the module is | implement a live path or drop the 'live' member and the docstring claim | P6 — Maturity vocabulary |
| `src/services/source.py` | — | — | advisory | repo-wide adoption gap: none of the three public output shapes carries a version constant, validator, or canonical key list; contracted outputs are adopted nowhere in the repo | add a contract per public output: version constant, validator function, named key list | P7 — Contracted outputs |
| `src/engine/aggregate.py` | — | — | advisory | repo-wide adoption gap: no golden baseline pins any derived output, so a threshold or input change drifts silently with no recorded explanation | pin aggregate and report outputs in a golden baseline with an explain-the-drift step | P9 — Golden baseline + explain-the-drift |
| `src/ui/report.py` | 8 | `build_report` | needs-review | the user-facing path calls the engine directly (an allowed skip) and thereby bypasses the declared lineage-bearing services layer; the terminal report records no lineage and its inputs are not reproducible | route the report through `load_and_aggregate`, or record lineage for the report output | P8 — State-first lineage |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------------------------------------- | ---------------------------------------- | ---------------------------------- | ---------------------------------- | ------------------------ | --------------------------------------------------- |
| `aggregate_records` (`src/engine/aggregate.py`) | YES — string records field, record count, threshold, and config version (P3 — Confidence + provenance) | YES — 0–1 float, but binary 1.0/0.0 from the detection flag (P3 — Confidence + provenance) | n/a — services is the declared lineage-bearing layer (P8 — State-first lineage) | NO — no version constant, validator, or key list (P7 — Contracted outputs) | YES — `result` is None with `signal_detected` False when no signal (spine) | NO — no golden pin; drift would be unexplained (P9 — Golden baseline + explain-the-drift) |
| `load_and_aggregate` (`src/services/source.py`) | YES — prefixed "stub source: " over the engine's derivation string (P3 — Confidence + provenance) | YES — engine confidence capped by injected `stub_confidence` (P3 — Confidence + provenance) | YES — source, record_count, field_names, config_version recorded (P8 — State-first lineage) | NO — no version constant, validator, or key list (P7 — Contracted outputs) | YES — propagates the engine's no-signal null (spine) | NO — no golden pin (P9 — Golden baseline + explain-the-drift) |
| `build_report` (`src/ui/report.py`) | YES — passed through from the engine (P3 — Confidence + provenance) | YES — passed through from the engine (P3 — Confidence + provenance) | NO — bypasses the services layer; records no reproduction inputs (P8 — State-first lineage) | NO — no version constant, validator, or key list (P7 — Contracted outputs) | YES — "No signal detected" is a displayable outcome (spine) | NO — no golden pin (P9 — Golden baseline + explain-the-drift) |

coverage: 12/12 files read, 0 partial, 0 not-read (100%)

- `.importlinter` — read
- `.plumb-line/enforcement.json` — read
- `config/priors.toml` — read
- `src/__init__.py` — read (empty)
- `src/data/__init__.py` — read (empty)
- `src/data/schema.py` — read
- `src/engine/__init__.py` — read (empty)
- `src/engine/aggregate.py` — read
- `src/services/__init__.py` — read (empty)
- `src/services/source.py` — read
- `src/ui/__init__.py` — read (empty)
- `src/ui/report.py` — read

scope note: findings are drawn from the read set; every in-scope file in the
repository tree was read, so this run claims completeness over the tree as it
stands. The directory is not version-controlled, so the audited state is the
working state. No test files exist in the repository, so check 10 (test
changed to pass) had no candidates.

format-validation: scripts/check_report_format.py v6 — clean

6 findings: 0 violations, 3 needs-review, 3 advisory
