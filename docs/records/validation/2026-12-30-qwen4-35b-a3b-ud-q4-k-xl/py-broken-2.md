report-format: v4
scope:               repository
principles-revision: 1
date:                2026-01-03
commit:              no repository (not version-controlled)

P1 — Source-truth layer
P2 — One-way layering
P3 — Confidence + provenance
P4 — Quarantined fakery
P5 — Injectable priors
P6 — Maturity vocabulary
P7 — Contracted outputs
P8 — State-first lineage
P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/data/schema.py` | 7 | `validate_and_display` | violation | bottom layer imports the top layer (`from src.ui.report import build_report`), an upward edge against the declared one-way direction ui -> services -> engine -> data; the declared `.importlinter` layers contract exists but is not run, so the boundary leak passes uncaught | drop the upward import; have the data layer return validated records and let ui compose the report, or move `validate_and_display` up to a layer allowed to import ui | P2 — One-way layering |
| `src/engine/aggregate.py` | 9 | `aggregate_records` | violation | judgment-call threshold hardcoded as `SIGNAL_THRESHOLD = 0.65` and used at line 52, while the injected prior `config["signal_threshold"]` (documented in the docstring and present in `config/priors.toml`) is never read — priors are declared to come from config/, and outputs still propagate `weights_version` as if config produced the threshold | read `config["signal_threshold"]`; keep the module constant only as a versioned default injected through config | P5 — Injectable priors |
| `src/services/source.py` | 37 | `load_and_aggregate` | violation | the declared lineage-bearing output records no reproduction inputs — no source identity, record count, or field names; only free-text `provenance` ("stub source: …") and `weights_version`, which answer where-from/which-config but not can-I-regenerate | add a structured `lineage` field recording source identity, record count, field names used, and config/version | P8 — State-first lineage |
| `src/services/source.py` | — | `load_and_aggregate` | advisory | adoption gap: no public output shape ships a version constant + validator + canonical key list (docstrings list keys but that is not a validated contract); P7 — Contracted outputs is declared nowhere and practiced nowhere | when contracted outputs are adopted, give each public shape a version constant, a validator, and a canonical key list | P6 — Maturity vocabulary |
| `src/engine/aggregate.py` | — | `aggregate_records` | advisory | adoption gap: no golden baseline pins any derived output and there is no test suite to compare against, so drift would go unexplained; P9 — Golden baseline + explain-the-drift is declared nowhere and practiced nowhere | pin derived outputs in a baseline and force an explanation when a value moves | P6 — Maturity vocabulary |
| `src/data/schema.py` | — | `validate_and_display` | advisory | the declaration names the layers and the one-way direction but does not name a source-truth layer, and none exists anywhere in the repo; P1 — Source-truth layer was therefore not audited against a declared layer and none was inferred | declare which layer holds measured/ground-truth data so source-truth coverage becomes auditable | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine — null-result expressibility) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------------------------------------- | ---------------------------------------- | ---------------------------------- | ---------------------------------- | ---------------------------------------------------- | --------------------------------------------------- |
| `src/engine/aggregate.py` — `aggregate_records` | YES — `provenance` string records field, record count, mean, threshold, signal | YES — `confidence` field (binary 1.0/0.0) | NO — not a declared lineage bearer; free-text provenance carries count/field/threshold/version but no structured reproduction-input field | NO — no version constant, validator, or canonical key list | YES — `result`/`mean` None with provenance "no records provided" / "no values found"; `result` None when below threshold | NO — nothing pins it |
| `src/services/source.py` — `load_and_aggregate` | YES — `provenance` ("stub source: …") | YES — `confidence` from `config["stub_confidence"]` | NO — declared lineage bearer (P8 — State-first lineage) but records no source identity, record count, or field names; free-text provenance + `weights_version` do not satisfy lineage | NO — no version constant, validator, or canonical key list | YES — passes through `result` (may be None) and `signal_detected` | NO — nothing pins it |
| `src/ui/report.py` — `build_report` | YES — `provenance` passed through from engine | YES — `confidence` passed through from engine | NO — passes through provenance/confidence only; no lineage (not a declared bearer) | NO — no version constant, validator, or canonical key list | YES — displays "No signal detected. Result: None" | NO — nothing pins it |
| `src/data/schema.py` — `validate_and_display` | YES — returns the report dict carrying `provenance` | YES — returns the report dict carrying `confidence` | NO — pass-through of `build_report`; no lineage | NO — no version constant, validator, or canonical key list | YES — pass-through of the null-expressible report | NO — nothing pins it |

coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: findings are drawn from the read set only; a not-read file with no finding is not a clean file. This audit does not claim completeness. P1 — Source-truth layer coverage is partial because the declaration names no source-truth layer, so that principle was not audited against a declared layer and none was inferred; P2 — One-way layering is fully auditable (direction declared in the invocation and in `.importlinter`).

6 findings: 3 violations, 0 needs-review, 3 advisory

format-validation: scripts/check_report_format.py v6 — clean
