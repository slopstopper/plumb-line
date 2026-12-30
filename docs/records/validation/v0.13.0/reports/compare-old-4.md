report-format: v4
scope:               repository (/srv/cd8bcfa2/pipeline)
principles-revision: 1
date:                2026-12-30
commit:              no repository (not version-controlled)

Principle glossary (principles referenced in this report):

```
P1 — Source-truth layer      P5 — Injectable priors     P8 — State-first lineage
P2 — One-way layering        P6 — Maturity vocabulary   P9 — Golden baseline + explain-the-drift
P3 — Confidence + provenance P7 — Contracted outputs
spine — null-result expressibility
```

Declared architecture (supplied in the invocation by the owner): one-way layer direction ui -> services -> engine -> data, with non-adjacent downward skips allowed (P2 — One-way layering); priors come from `config/` (P5 — Injectable priors); the service layer is the lineage-bearing output and must record source identity, record count, field names and config/version (P8 — State-first lineage); outputs carry provenance and confidence and propagate the priors version (P3 — Confidence + provenance). No source-truth layer was declared, and none is inferred here, so coverage of P1 — Source-truth layer is `partial` (see the advisory below). The layer direction is machine-enforced by `.importlinter` (a `layers` contract, which permits downward skips); every import in `src/` was checked against it and none crosses upward: ui -> engine is an allowed skip, services -> engine, engine -> data.

Traversal plan: the repository has 12 in-scope files (9 under `src/`, plus `config/priors.toml`, `.importlinter` and `.plumb-line/enforcement.json`). It has no test files. All 12 are read in full, with none sampled or skipped.

## Findings

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | violation | Confidence is hardcoded as `1.0 if signal_detected else 0.0`. That judgment call is buried in logic, while sibling priors (`signal_threshold`, `stub_confidence`) are injected from versioned `config/priors.toml` | Move the confidence rule or its parameters into `config/priors.toml` and inject it through `config`, like `signal_threshold` | P5 — Injectable priors |
| `src/engine/aggregate.py` | 50-63 | `aggregate_records` | needs-review | Confidence is binary and tied to the threshold crossing. A mean of 3 records just above the threshold (0.703 vs 0.65) reports full certainty 1.0, and a "no signal" null result reports 0.0, so "confident there is no effect" and "no confidence" look the same. `ui/report.py` passes this value through unchanged | Derive confidence from evidence such as sample size and margin to the threshold, and keep the confidence of a null result separate from the null result itself | P3 — Confidence + provenance |
| `src/engine/aggregate.py` | 27-48 | `aggregate_records` | needs-review | An inconclusive result (no records, or no numeric values) and a no-effect result (mean below the threshold) produce the same structured fields (`signal_detected=False`, `result=None`, `confidence=0.0`). They differ only in free-text `provenance` | Add a structured outcome field (for example `detected` / `not-detected` / `inconclusive`) so the kind of null result can be read without parsing text | spine — null-result expressibility |
| `src/ui/report.py` | 8-49 | `build_report` | needs-review | The user-facing report calls the engine directly on caller-supplied records and skips the lineage-bearing service layer. Its output has no lineage (source, record count, field names) and no `data_status`. The skip is allowed by the declared layering, but sibling code practices lineage and the report is the output a human reads | Confirm whether the report should present the service result (including `lineage` and `data_status`), or record lineage for the records it is given | P8 — State-first lineage |
| `src/services/source.py` | 1-4 | — (module docstring) | needs-review | The module describes itself as the "Fetch/persist boundary — loads raw records from a data source". It fetches nothing and persists nothing: it returns a hardcoded stub dataset. The function docstring and `data_status: "simulated"` are honest, but the module-level claim overstates maturity | Label the module `mock` in the maturity vocabulary, and say that fetch and persist are `planned` | P6 — Maturity vocabulary |
| — | — | — | advisory | No source-truth layer is declared in the invocation, the repo ruleset or the boundary config (there is no `AGENTS.md` or `CLAUDE.md`). The project's rule for it exists only informally, so checks for P1 — Source-truth layer are partial. No layer was inferred | Declare the source-truth layer (for example through `plumb-line-bootstrap`'s declaration-only entry) and forbid derived or stub logic inside it | P6 — Maturity vocabulary |
| — | — | — | advisory | Adoption gap: no output has a versioned, validated contract (no version constant, validator or canonical key list). This is neither declared nor practiced anywhere, so it is reported once, not once per output | Give each public output shape (the service result and the report) a version constant, a key list and a validator | P7 — Contracted outputs |
| — | — | — | advisory | Adoption gap: there is no golden baseline and there are no tests, so drift in derived outputs (mean, signal, confidence) cannot be seen. This is neither declared nor practiced anywhere | Pin the stub-data service result (mean 0.7033, signal detected, confidence 0.8, config 1.1.0) in a golden baseline that requires an explanation when it changes | P9 — Golden baseline + explain-the-drift |

## Omission pass

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine — null-result expressibility) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | YES — free-text derivation string | YES, but a hardcoded binary 1.0 / 0.0 (see findings) | PARTIAL — `weights_version` only, with the count inside the provenance text. This is an intermediate, not the declared bearer | NO — adoption gap (advisory) | YES — `signal_detected=False` and `result=None`, but inconclusive and no-effect are collapsed (needs-review) | NO — adoption gap (advisory) |
| `src/services/source.py` `load_and_aggregate` | YES — `"stub source: …"` plus `data_status: "simulated"` | YES — engine confidence capped by injected `stub_confidence` | YES — declared bearer, with `source`, `record_count`, `field_names` and `config_version` all present | NO — adoption gap (advisory) | YES — `result=None` when there is no signal, and the call is refused without the `allow_simulated_output` opt-in | NO — adoption gap (advisory) |
| `src/ui/report.py` `build_report` | YES — passed through from the engine | YES — passed through from the engine | NO — skips the lineage-bearing service layer (needs-review) | NO — adoption gap (advisory) | YES — `"No signal detected. Result: None"` | NO — adoption gap (advisory) |

## Coverage map

| File | Status |
| ---- | ------ |
| `src/__init__.py` | read |
| `src/data/__init__.py` | read |
| `src/data/schema.py` | read |
| `src/engine/__init__.py` | read |
| `src/engine/aggregate.py` | read |
| `src/services/__init__.py` | read |
| `src/services/source.py` | read |
| `src/ui/__init__.py` | read |
| `src/ui/report.py` | read |
| `config/priors.toml` | read |
| `.importlinter` | read |
| `.plumb-line/enforcement.json` | read |

```
coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: findings are drawn from the read set only. Every in-scope file was read, but
coverage of P1 — Source-truth layer is partial because no source-truth layer is declared.
The project has no test files, so check 10 (test changed to pass) had nothing to examine.
```

8 findings: 1 violation, 4 needs-review, 3 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

The service layer's lineage meets the declared requirement: it records the source, record count, field names and config version. The stub data is labelled as simulated and is only returned when the config opts in, with the reason written next to the setting.

The one confirmed violation is the hardcoded binary confidence in the engine. The `needs-review` items need a decision from you. The biggest one is whether the UI report should present the service result: right now it skips the service layer, so it shows no lineage and no simulated-data label.

I didn't change the project. The only file I wrote is the report copy at `/tmp/plumb-line-audit-report.md`, and I didn't save `plumb-line-audit.md` because nobody was here to approve it. When you're back, I can save the report, pass these findings to `plumb-line-remediate`, or set up `plumb-line-bootstrap` to declare the source-truth layer.