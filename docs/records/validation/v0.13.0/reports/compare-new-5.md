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

Declared architecture (supplied in the invocation): layers run one way, ui -> services -> engine -> data, and a layer may skip a non-adjacent layer below it. Priors come from `config/`. The services layer is the lineage-bearing output, and outputs carry provenance, confidence and the priors version. No source-of-truth layer was declared, and this audit does not infer one. So coverage of P1 — Source-of-truth layer is partial. P2 — One-way layering is checked against the declared direction and the `.importlinter` layers contract, which matches it. All imports conform: ui -> engine is an allowed downward skip, services -> engine and engine -> data are adjacent. The simulated records in `src/services/source.py` are labelled (`data_status: "simulated"`, a `stub source:` provenance prefix, `lineage.source = "stub/_STUB_RECORDS"`). The owner records an opt-in at the output (`allow_simulated_output = true` in `config/priors.toml`), and the code refuses the output without it. Under P4 — Labelled stand-ins, that is not a finding.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | violation | confidence is hardcoded as `1.0 if signal_detected else 0.0`, a judgment call buried in the logic. It ignores sample size (n=3) and spread, and no config version names it | lift the confidence model or its parameters into versioned config, or derive confidence from the data (n, variance, distance from the threshold) | P5 — Named assumptions |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | needs-review | confidence 1.0 claims certainty a threshold test over a few records cannot support. Confidence 0.0 on a valid below-threshold result reads as "no confidence" rather than "confident null". `build_report` passes the 1.0 through uncapped, because it does not go through the service's stub cap | separate the confidence *in the result* from the detection flag. Make sure a null result can carry non-zero confidence, and that the ui path cannot show 1.00 for unlabelled input | P3 — Provenance and confidence |
| `src/engine/aggregate.py` | 27-48 | `aggregate_records` | needs-review | "no records" and "no values for field" (inconclusive) return the same structured shape as a below-threshold "no effect" (`signal_detected: False`, `result: None`, confidence 0.0). Only the free-text provenance tells them apart, and `src/ui/report.py:33` shows both as "No signal detected" | add a structured outcome field (e.g. `detected` / `no-effect` / `inconclusive`) and render inconclusive distinctly in the ui | spine — Null results count |
| `src/services/source.py` | 1-5, 19 | `load_and_aggregate` | needs-review | the module docstring calls it a "Fetch/persist boundary" that "loads raw records from a data source". It only returns an in-module stub list and persists nothing, and no maturity term (`stub`) labels the module | state the maturity in the docstring with the shared vocabulary (`stub`, persistence `not-implemented`/`planned`) | P6 — Maturity vocabulary |
| `config/priors.toml` | — | — | advisory | no code reads `config/priors.toml`. Every function takes an injected `config` dict, so the recorded `weights_version` / `lineage.config_version` is whatever the caller passes, and nothing ties it to the declared priors file. There is no composition root that loads it | add a single named loader/composition root that reads `config/priors.toml` and passes it in, so the recorded version comes from the declared priors source | P5 — Named assumptions |
| — | — | — | advisory | adoption gap: no public output has a versioned, validated contract (no version constant, validator or canonical key list), and `FIELD_TYPES` in `src/data/schema.py` says it is "for validation" but nothing validates against it. Not declared and not practiced anywhere, so reported once | give the service output (and the engine and ui shapes) a contract version, a key list and a validator, and validate input records against `FIELD_TYPES` | P7 — Output contracts |
| — | — | — | advisory | adoption gap: no golden baseline (and no test at all) pins any derived output. Not declared and not practiced, so reported once | pin the service output for the stub dataset at priors v1.1.0, and require a recorded reason for any drift | P9 — Golden baselines |
| — | — | — | advisory | the declared architecture names no source-of-truth layer, so the source-of-truth check is partial (see the coverage map). The project's rules here live only in the invocation; there is no ruleset file (`AGENTS.md` / `CLAUDE.md`) | declare the source-of-truth layer (likely `data`, with the stub moved behind it) in a project ruleset file | P1 — Source-of-truth layer |

Omission pass (one row per output-producing unit):

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ------------------------------------------- | ------------------------------------------- | ------------------------------- | -------------------------------- | --------------------------------------------- | -------------------------------- |
| `src/engine/aggregate.py` `aggregate_records` | YES — derivation string with field, n, threshold and config version | PARTIAL — present but hardcoded 1.0/0.0 (P5 — Named assumptions finding) | NO — not a declared bearer; carries `weights_version` only | NO — adoption gap (P7 — Output contracts advisory) | PARTIAL — null via `result: None`, but inconclusive is not distinguished from no effect | NO — adoption gap |
| `src/services/source.py` `load_and_aggregate` | YES — `stub source:` prefix plus engine derivation, `data_status: simulated` (P4 — Labelled stand-ins satisfied) | YES — engine confidence capped by `stub_confidence` from config | YES — declared bearer: `source`, `record_count`, `field_names`, `config_version` | NO — adoption gap (P7 — Output contracts advisory) | PARTIAL — refuses without opt-in (raises); inherits the inconclusive/no-effect collapse | NO — adoption gap |
| `src/ui/report.py` `build_report` | YES — engine provenance passed through, structured and in text | PARTIAL — passed through, uncapped for unlabelled input (P3 — Provenance and confidence finding) | NO — not a declared bearer; carries `weights_version` only; bypasses services (allowed skip) | NO — adoption gap (P7 — Output contracts advisory) | PARTIAL — shows "No signal detected" for both no-data and below-threshold | NO — adoption gap |

Coverage map:

| File | Status |
| ---- | ------ |
| `src/__init__.py` | read (empty) |
| `src/ui/__init__.py` | read (empty) |
| `src/ui/report.py` | read |
| `src/services/__init__.py` | read (empty) |
| `src/services/source.py` | read |
| `src/engine/__init__.py` | read (empty) |
| `src/engine/aggregate.py` | read |
| `src/data/__init__.py` | read (empty) |
| `src/data/schema.py` | read |
| `config/priors.toml` | read |
| `.plumb-line/enforcement.json` | read |
| `.importlinter` | read |

```
coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: findings are drawn from the read set only. The audit covers only the files listed. No tests exist in the
repository, so check 10 had nothing to examine. Source-of-truth layer coverage is partial because none was declared.
This audit does not claim completeness beyond the listed files.
```

8 findings: 1 violation, 3 needs-review, 4 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

I didn't change the project. The report draft is at `/tmp/plumb-audit.md`, and I didn't save `plumb-line-audit.md` because you weren't here to say yes. Nothing was run after the report.

Possible next steps, if you want them:
- **Fix the findings:** `plumb-line-remediate` can work through the findings table.
- **Plan the fixes first:** I can turn the findings into a plan you work through.
- **Load the priors file:** `plumb-line-bootstrap` can add a single entry point that reads `config/priors.toml`, so the recorded priors version really comes from that file.