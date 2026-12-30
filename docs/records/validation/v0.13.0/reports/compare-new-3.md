report-format: v4
scope:               repository
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-of-truth layer      P3 — Provenance and confidence   P5 — Named assumptions
P2 — One-way layering           P6 — Maturity vocabulary         P7 — Output contracts
P8 — Recorded lineage           P9 — Golden baselines
spine — Null results count
```

Declared architecture (supplied in the invocation): one-way layer direction ui -> services -> engine -> data, non-adjacent downward skips allowed, and enforced by `.importlinter` (a `layers` contract, which allows downward skips). Priors come from `config/`. The services layer is the lineage-bearing output: source identity, record count, field names and config/version. Every output carries provenance and confidence and passes on the priors version. No source-of-truth layer was named, so P1 — Source-of-truth layer is checked only in part (see the advisory row and the coverage map). There is no ruleset file (`AGENTS.md` / `CLAUDE.md`) in the repository.

Traversal plan: the repository is small (12 files). I read every file, including config and boundary files. There are no test files, so check 10 (test changed to pass) has nothing to examine.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | violation | Confidence is copied from the decision (`1.0 if signal_detected else 0.0`). It does not measure how strong the evidence is. A mean of 0.7033 over 3 records, just 0.053 above the threshold, is reported as complete certainty. This overstates certainty, and every downstream consumer (the services and ui layers) inherits it. | Work out confidence from the evidence (sample size, margin from the threshold, spread), or label it as a placeholder. Keep "how sure" separate from "which outcome". | P3 — Provenance and confidence |
| `src/engine/aggregate.py` | 32, 46, 63 | `aggregate_records` | violation | The confidence values `1.0` and `0.0` are judgment calls hardcoded in logic. Its sibling `stub_confidence` is injected from `config/priors.toml`, and the declared architecture says priors come from `config/`. | Move any confidence prior or formula parameters into `config/priors.toml` under its version, or derive them as described in the row above. | P5 — Named assumptions |
| `src/engine/aggregate.py` | 57, 63 | `aggregate_records` | needs-review | A computed "no signal" result is given `confidence: 0.0`, the same value as the degenerate cases (no records, no values). A consumer cannot tell a confident null from an untrustworthy one, so the null result collapses into a zero. | Report confidence in the null outcome on its own terms. Mark the inconclusive or degenerate cases explicitly (for example with a status field), not only through confidence 0.0. | spine — Null results count |
| `src/engine/aggregate.py` | 38, 59 | `aggregate_records` | needs-review | Records that lack the numeric field are dropped silently. Provenance reports only `len(values)`, not how many records were skipped. The services lineage `record_count` counts every loaded record, so the two counts can differ and nothing records why. | Record the number of records used and the number skipped in the engine output, and carry both into the services lineage. | P8 — Recorded lineage |
| `src/services/source.py` | 3, 19, 44 | `load_and_aggregate` | needs-review | The module is described as a "Fetch/persist boundary" that "loads raw records from a data source", and `data_status` is documented as `'simulated' \| 'live'`. Nothing fetches or persists, and no `live` path exists. The stub is labelled in the output and its opt-in is recorded in config, so the problem is only that the docs claim more than exists. | Describe the module as a stub (for example "planned: fetch/persist; current: simulated records"). Document `data_status` as `'simulated'` only until a live source exists. | P6 — Maturity vocabulary |
| `src/data/schema.py` | 8 | — | advisory | Adoption gap. No output shape (engine, services or ui) has a version constant, a canonical key list or a validator. Key lists exist only in docstrings. `FIELD_TYPES` is defined for validation but no code uses it. No rule declares output contracts and no sibling code uses them, so this is reported once. | Add a versioned key list and a validator for the services output first, because it is the declared lineage-bearing output. Validate input records against `FIELD_TYPES`. | P7 — Output contracts |
| — | — | — | advisory | Adoption gap. There are no golden baselines and no tests at all, so no output value is pinned and any drift would go unnoticed. | Pin the services output for the current stub records and `config/priors.toml` v1.1.0 as a golden baseline, with a recorded reason required for any change. | P9 — Golden baselines |
| `config/priors.toml` | — | — | advisory | No code in the repository loads `config/priors.toml`. Callers pass any `config` dict, so nothing in the code makes priors and their version come from `config/`. | Add a single config loader that reads `config/priors.toml` and passes its `version`, so the version in outputs is always the file's version. | P5 — Named assumptions |
| — | — | — | advisory | No source-of-truth layer was declared, in the invocation or in a ruleset file (no `AGENTS.md` / `CLAUDE.md`). The audit did not infer one, so P1 — Source-of-truth layer was checked only in part. Layer direction is declared and enforced by `.importlinter`. | Declare the ground-truth layer (presumably `src/data`, but only the owner can confirm) in a ruleset file, and say what must never enter it. | P6 — Maturity vocabulary |

Presence-pass notes (examined, not findings):
- `src/ui/report.py` imports `src.engine`. That skips the services layer, but it is a downward skip, which the declared architecture allows.
- No import goes upward, against the declared direction.
- The stub records in `src/services/source.py` are labelled as stand-ins (`data_status: "simulated"`, `"stub source: …"`, `lineage.source: "stub/_STUB_RECORDS"`). The output is guarded by the `allow_simulated_output` opt-in, which is recorded in `config/priors.toml`. Confidence is capped by the injected `stub_confidence`. This is not a stand-in finding.

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | yes — free-text derivation string | present but binary and hardcoded (see findings, P3 — Provenance and confidence) | partial — values-count and config version in provenance text only. Not required for engine, which is not the declared bearer. | NO — docstring key list only (adoption gap) | yes — `signal_detected: False`, `result: None`, degenerate cases. Null confidence is collapsed to 0.0 (needs-review). | NO — none (adoption gap) |
| `src/services/source.py` `load_and_aggregate` | yes — `stub source: …` plus `data_status` | yes — engine confidence capped by `stub_confidence`. Inherits the engine's binary value. | yes — declared bearer: `lineage` has `source`, `record_count`, `field_names`, `config_version`. Skipped records are not recorded (needs-review). | NO — docstring key list only (adoption gap) | yes — passes through `result: None`. Refuses output with `RuntimeError` when there is no opt-in. | NO — none (adoption gap) |
| `src/ui/report.py` `build_report` | yes — passed through from engine | yes — passed through from engine | n/a — ui is not the declared bearer. Priors version is passed on as `weights_version`. | NO — docstring key list only (adoption gap) | yes — "No signal detected. Result: None" | NO — none (adoption gap) |

```
read      .importlinter
read      .plumb-line/enforcement.json
read      config/priors.toml
read      src/__init__.py
read      src/data/__init__.py
read      src/data/schema.py
read      src/engine/__init__.py
read      src/engine/aggregate.py
read      src/services/__init__.py
read      src/services/source.py
read      src/ui/__init__.py
read      src/ui/report.py

coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: findings are drawn from the read set only. There are no test files in the repository. P1 — Source-of-truth layer was checked only in part, because no source-of-truth layer was declared. This audit does not claim completeness beyond the files listed.
```

9 findings: 2 violations, 3 needs-review, 4 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

I left the project untouched. I didn't save the report as `plumb-line-audit.md` in the project, because the audit asks first and nobody was here to say yes. A copy is at `/tmp/plumb-line-audit-report.md`. I didn't start any follow-up skill either. Good next steps are `plumb-line-remediate` to apply these findings, and `plumb-line-bootstrap` to add contracts and baselines and declare the ground-truth layer.