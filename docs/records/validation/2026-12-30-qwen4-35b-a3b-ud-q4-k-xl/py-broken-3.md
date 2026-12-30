report-format: v4
scope:               repository (/home/sam/code/pipeline)
principles-revision: 1
date:                2026-12-30
commit:              no repository (not version-controlled)

P1 — Source-truth layer      P4 — Quarantined fakery   P7 — Contracted outputs
P2 — One-way layering        P5 — Injectable priors    P8 — State-first lineage
P3 — Confidence + provenance P6 — Maturity vocabulary  P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

Declared architecture (as supplied by the project owner): one-way layer direction ui → services → engine → data, non-adjacent downward skips allowed; priors come from `config/`; the service layer is the lineage-bearing output, its result recording the inputs needed to reproduce it (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. The declaration names no source-truth layer, so no P1 — Source-truth layer finding is made and that principle's coverage is partial (advisory below) — an invented layer would be an artifact of the audit. Presence-pass notes: the stub dataset in `src/services/source.py` is contained and labelled (`data_status: "simulated"`, "stub source:" provenance, `stub_confidence` from config) — P4 — Quarantined fakery is satisfied, with no escaped-fakery finding; null results are expressible (empty-records and no-signal paths return `signal_detected: False`, `result: None`) — the spine is satisfied; the repo contains no test files, so check 10 has no surface.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/data/schema.py` | 7, 24–26 | `validate_and_display` | violation | the bottom layer imports the top: `src.data.schema` imports `src.ui.report` (line 7) and delegates display to it (lines 24–26) — an upward import against the declared ui → services → engine → data direction; downward skips are allowed, upward are not, and no composition root is declared that would excuse it | move `validate_and_display` into the ui layer (or declare and use a narrow composition root for wiring); keep the data layer to static mappings | P2 — One-way layering |
| `src/data/schema.py` | 9–15, 21, 24–25 | `validate_and_display` | violation | the docstring claims "Run a quick validation pass", but the function only delegates to `build_report`; `FIELD_TYPES` (lines 9–15, "for validation") and `IDENTIFIER_FIELDS` (line 21) are referenced nowhere in the repo — a claimed capability that does not exist reads as done | implement the validation pass against `FIELD_TYPES`, or rename and describe the function honestly and mark validation as not-implemented | P6 — Maturity vocabulary |
| `src/engine/aggregate.py` | 9, 52 | `aggregate_records` | violation | `SIGNAL_THRESHOLD = 0.65` is hardcoded (line 9) and used (line 52) while `config["signal_threshold"]` — documented at line 18 and present in `config/priors.toml` — is never read; editing the config changes nothing, yet results still record `weights_version` from config, so the claimed prior version did not drive the computation | read `threshold = config["signal_threshold"]` with a versioned default and delete the module constant; add a loader for `config/priors.toml` so the declared config path is actually wired | P5 — Injectable priors |
| `src/services/source.py` | 37–45 | `load_and_aggregate` | violation | the declared lineage-bearing output records no lineage: `weights_version` is the only structured reproduction field; source identity, record count, and field names exist solely inside the free-text `provenance` string ("stub source: …"), which is a provenance string, not recorded reproduction inputs | add a structured `lineage` field to the service result recording source identity, record count, field names, and config/version | P8 — State-first lineage |
| `src/ui/report.py` | 34–45 | `build_report` | violation | the ui output dict drops `weights_version`: the declaration says outputs propagate the priors version, and both sibling outputs carry it as a field (engine line 66, service line 44), but here the version survives only interpolated into `display_text` (line 40) — the dropped-field pattern the omission pass exists to catch | carry `weights_version` as a field on the returned dict, not only inside `display_text` | P5 — Injectable priors |
| `src/engine/aggregate.py` | 65 | `aggregate_records` | needs-review | `confidence` is a binary `1.0 if signal_detected else 0.0` — a detection flag standing in for certainty, with no quantification — and the service discards it for `config["stub_confidence"]` (`src/services/source.py` line 42), so the aggregation's certainty never propagates and the final confidence describes only data stubness | quantify confidence from the data (e.g. record count, spread) or document the binary convention, and propagate the engine's confidence into the service result rather than replacing it | P3 — Confidence + provenance |
| — | — | — | advisory | the supplied architecture declares layer direction but no source-truth layer, so coverage of P1 — Source-truth layer is partial and no P1 — Source-truth layer finding is made — an undeclared layer cannot be audited without inventing one; the data layer is the natural candidate but was not declared as such | declare the source-truth layer and what must never enter it in the project ruleset, then re-audit P1 — Source-truth layer | P6 — Maturity vocabulary |
| — | — | — | advisory | no output shape carries a version constant, canonical key list, or validator — key lists exist only in docstrings; P7 — Contracted outputs is declared and practiced nowhere, so this is reported once as an adoption gap, not once per output | give each public output a version constant, a canonical key list, and a validator | P6 — Maturity vocabulary |
| — | — | — | advisory | no golden baseline pins any derived output — P9 — Golden baseline + explain-the-drift is declared and practiced nowhere, so drift in the aggregation result would go unexplained; reported once as an adoption gap | pin the engine's aggregation output in a golden baseline so any change forces an explanation of which input moved | P6 — Maturity vocabulary |
| — | — | — | advisory | lineage is declared only for the service layer; the engine and ui outputs record no lineage (P8 — State-first lineage) and no sibling output practices it — reported once as an adoption gap, in case reproducibility beyond the declared bearer is intended | decide whether engine and ui outputs should carry lineage; if so, add lineage fields and a test asserting their presence | P6 — Maturity vocabulary |

Omission-pass enumeration (one row per output-producing unit):

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ----------------------------------------- | ----------------------------------------- | ---------------------------------- | ---------------------------------- | ------------------------ | --------------------------------------------------- |
| `aggregate_records` (`src/engine/aggregate.py`) | YES — `provenance` string: field, record count, mean, threshold, signal state | YES — `confidence` field (binary 1.0/0.0; see the needs-review finding) | NO — not a declared bearer; adopted only for services — adoption gap (P8 — State-first lineage) | NO — no version constant, validator, or canonical keys; adopted nowhere — adoption gap (P7 — Contracted outputs) | YES — empty records / no values return `mean: None`, `signal_detected: False`, `result: None` | NO — no golden baseline; adopted nowhere — adoption gap (P9 — Golden baseline + explain-the-drift) |
| `load_and_aggregate` (`src/services/source.py`) | YES — free-text `provenance`: "stub source: …" plus the engine derivation text | YES — `confidence` = config `stub_confidence` (0.8); engine confidence discarded (see the needs-review finding) | NO — declared bearer (P8 — State-first lineage) but no lineage field; source identity, record count, field names live only in free-text provenance — violation | NO — adoption gap (P7 — Contracted outputs) | YES — passes through `signal_detected` / `result: None` | NO — adoption gap (P9 — Golden baseline + explain-the-drift) |
| `build_report` (`src/ui/report.py`) | YES — passed through from engine | YES — passed through from engine (binary 1.0/0.0 shown as e.g. 1.00) | NO — not a declared bearer; adoption gap (P8 — State-first lineage) | NO — adoption gap (P7 — Contracted outputs) | YES — formats "No signal detected. Result: None" | NO — adoption gap (P9 — Golden baseline + explain-the-drift) |
| `validate_and_display` (`src/data/schema.py`) | YES — passed through via `build_report` (engine provenance) | YES — passed through via `build_report` | NO — not a declared bearer; adoption gap (P8 — State-first lineage) | NO — adoption gap (P7 — Contracted outputs) | YES — passes through `signal_detected` | NO — adoption gap (P9 — Golden baseline + explain-the-drift) |

In-scope files (whole-repo sweep, no diff given; small tree, so read in full rather than sampled):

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

coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: findings are drawn from the read set only; every in-scope file was read, so this is full coverage of the enumerated tree — the audit still does not claim completeness beyond it. The repo contains no test files, so check 10 (tests changed to pass) had no surface; the declared architecture was supplied in the invocation, and the source-truth layer it omits is recorded as an advisory under P6 — Maturity vocabulary.

format-validation: scripts/check_report_format.py v6 — clean

10 findings: 5 violations, 1 needs-review, 4 advisories
