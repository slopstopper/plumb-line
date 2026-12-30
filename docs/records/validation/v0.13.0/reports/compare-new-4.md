report-format: v4
scope:               repository (/srv/aa93b884/pipeline)
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-of-truth layer      P4 — Labelled stand-ins   P7 — Output contracts
P2 — One-way layering           P5 — Named assumptions    P8 — Recorded lineage
P3 — Provenance and confidence  P6 — Maturity vocabulary  P9 — Golden baselines
spine — Null results count
```

Declared architecture (supplied in the invocation): layers ui -> services -> engine -> data, one-way, non-adjacent downward skips allowed; priors come from `config/`; the services layer is the lineage-bearing output (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. No source-of-truth layer was declared, and the project has no ruleset file (`AGENTS.md`, `CLAUDE.md`). `.importlinter` encodes the same layer order. The audit does not infer a source-of-truth layer, so coverage of P1 — Source-of-truth layer is `partial`.

Traversal plan: all 12 files in the tree (5 Python modules with content, 5 empty `__init__.py`, `config/priors.toml`, `.importlinter`, `.plumb-line/enforcement.json`) are small enough to read in full. All were read. There are no test files.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | needs-review | Confidence depends only on the decision (`1.0 if signal_detected else 0.0`), not on the evidence. Full certainty is claimed for a mean of 3 records that clears the threshold by any margin. The literals 1.0/0.0 are an unversioned judgment call. | Derive confidence from the evidence (n, margin to threshold, spread), or take the rule from versioned config and name it in provenance | P3 — Provenance and confidence |
| `src/engine/aggregate.py` | 40–48, 63 | `aggregate_records` | needs-review | A computed "no signal" result gets `confidence: 0.0`, the same value as the no-records and no-values inconclusive paths (lines 27–48). In the confidence field, "confidently no effect" looks the same as "no information". The ui shows it as `Confidence: 0.00` next to "No signal detected". | Report confidence in the null result separately from inconclusive, e.g. an explicit `outcome` of detected / not-detected / inconclusive, with confidence attached to the outcome | spine — Null results count |
| `src/services/source.py` | 1–4, 17–20 | `load_and_aggregate` | advisory | The module calls itself a "Fetch/persist boundary" that "loads raw records from a data source". It is a stub: it returns hardcoded `_STUB_RECORDS` and persists nothing. The data is labelled (`data_status: "simulated"`, opt-in in `config/priors.toml`), but the module's maturity is not stated in the shared vocabulary. | Mark the module `stub` (fetch `planned`, persist `not-implemented`) in its docstring | P6 — Maturity vocabulary |
| — | — | — | advisory | No source-of-truth layer is declared in the invocation or in a project ruleset. There is no `AGENTS.md`/`CLAUDE.md`. Only the layer order is enforced (`.importlinter`). The audit could not check what must never leak into the ground-truth layer. | Declare the source-of-truth layer (e.g. via `plumb-line-bootstrap`'s declaration-only entry) | P6 — Maturity vocabulary |
| — | — | — | advisory | Adoption gap: no public output has a versioned, validated contract (no version constant, validator or canonical key list). This is neither declared nor practiced anywhere, so it is reported once. Key lists exist only in docstrings. | Add a contract version, key list and validator, starting with the lineage-bearing `load_and_aggregate` output | P7 — Output contracts |
| — | — | — | advisory | Adoption gap: there are no golden baselines and no tests at all, so drift in `mean`, `signal_detected`, `confidence` or `lineage` would go unnoticed. This is adopted nowhere, so it is reported once. | Pin the stub-run output of `load_and_aggregate` (and `config/priors.toml` v1.1.0) in a golden baseline | P9 — Golden baselines |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | yes: derivation string with n, threshold and config version | partial: present, but decision-derived 1.0/0.0 (finding above) | n/a: not the declared bearer; provenance string names n and version only; `weights_version` propagated | NO: docstring key list only; adoption gap (P7 — Output contracts) | yes: `result: None`, `signal_detected: False`, inconclusive paths; null vs inconclusive confidence blurred (finding above) | NO: adoption gap (P9 — Golden baselines) |
| `src/services/source.py` `load_and_aggregate` | yes: `stub source: …` plus `data_status: "simulated"` | yes: engine confidence capped by injected `stub_confidence` (0.8) | yes: declared bearer; `lineage` records source, record_count, field_names, config_version | NO: docstring key list only; adoption gap (P7 — Output contracts) | yes: passes engine null through; refuses (raises) without the `allow_simulated_output` opt-in | NO: adoption gap (P9 — Golden baselines) |
| `src/ui/report.py` `build_report` | yes: engine provenance passed through | yes: engine confidence passed through | n/a: not the declared bearer; calls engine directly (allowed skip); `weights_version` propagated | NO: docstring key list only; adoption gap (P7 — Output contracts) | yes: "No signal detected. Result: None" | NO: adoption gap (P9 — Golden baselines) |

Notes on checks with no findings. Layering (P2 — One-way layering): every import goes downward (ui -> engine is an allowed skip, services -> engine, engine -> data), and `.importlinter` enforces it. Stand-ins (P4 — Labelled stand-ins): `_STUB_RECORDS` is labelled (`data_status`, provenance prefix, lineage source), and its output is gated by `allow_simulated_output = true`, which `config/priors.toml` records with the owner's comment. That is a recorded, labelled opt-in, so it is not a finding. Named assumptions (P5 — Named assumptions): `signal_threshold`, `stub_confidence` and the version are injected config, except the engine's confidence literals, which are covered by the first finding. One observation: no code in the tree loads `config/priors.toml`; callers pass `config` as a dict, so the declared "priors come from config/" is not checked by any code in scope.

```
coverage: 12/12 files read, 0 partial, 0 not-read (100%)
  read: src/__init__.py, src/data/__init__.py, src/data/schema.py,
        src/engine/__init__.py, src/engine/aggregate.py,
        src/services/__init__.py, src/services/source.py,
        src/ui/__init__.py, src/ui/report.py,
        config/priors.toml, .importlinter, .plumb-line/enforcement.json
  partial by design: P1 — Source-of-truth layer (no source-of-truth layer declared)
scope note: findings are drawn from the read set only; all in-scope files were
read, but P1 — Source-of-truth layer could not be fully assessed without a
declared source-of-truth layer. This audit does not claim completeness.
```

6 findings: 0 violations, 2 needs-review, 4 advisory
format-validation: scripts/check_report_format.py v6 — clean

---

I found no violations: two findings need review and four are advisories. The service output records all the lineage fields you declared, and the layer imports follow the declared direction. The two needs-review findings are both about how the engine sets confidence.

I read the project without changing it. The report's text is also in `/tmp/plumb-audit-report.md`. Nobody was here to answer, so I didn't save it as `plumb-line-audit.md` or start the next steps, which are `plumb-line-remediate` to apply the findings and `plumb-line-bootstrap` to declare a source-of-truth layer.