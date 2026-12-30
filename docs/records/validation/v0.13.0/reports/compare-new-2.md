report-format: v4
scope:               repository
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-of-truth layer      P3 — Provenance and confidence  P5 — Named assumptions
P6 — Maturity vocabulary        P7 — Output contracts           P8 — Recorded lineage
P9 — Golden baselines           P2 — One-way layering
spine — Null results count
```

Declared architecture (supplied in the invocation): one-way direction ui -> services -> engine -> data, non-adjacent downward skips allowed; priors from `config/`; services is the lineage-bearing layer (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. No source-of-truth layer was named, so none is inferred; coverage of P1 — Source-of-truth layer is partial. All imports checked against the declared direction: `src/services/source.py` imports engine, `src/engine/aggregate.py` imports data, and `src/ui/report.py` imports engine (an allowed downward skip). There are no upward imports. `.importlinter` encodes the same order as a `layers` contract, which allows downward skips.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | violation | Confidence is hardcoded to `1.0` when the mean crosses the threshold and `0.0` otherwise. This judgment call lives in logic, not in versioned config, while the sibling `stub_confidence` prior is injected from `config/priors.toml`. | Derive confidence from the data (sample size, distance from the threshold) or lift the rule's parameters into `config/priors.toml` under its version | P5 — Named assumptions |
| `src/engine/aggregate.py` | 52–63 | `aggregate_records` | needs-review | A threshold crossing on as few as one record is reported at full certainty (`1.0`). A measured "not detected" gets `0.0`, the same value as "no data", so confidence about the absence of a signal reads as having no confidence at all. Downstream consumers (`build_report` passes it through unchanged) inherit the overstated certainty. | Make confidence reflect the evidence for either outcome, and keep "no data" separate from a confident negative | P3 — Provenance and confidence |
| `src/ui/report.py` | 28–49 | `build_report` | needs-review | The ui calls the engine directly on caller-supplied records, which skips the lineage-bearing services layer (an allowed skip). Its output records no source identity, field names or `data_status`, so a stand-in record set passed in would display with no label. Lineage is declared only for services, so whether this display output must carry it is the owner's call. | Build the report from the `load_and_aggregate` output, or pass through `lineage` and `data_status` | P8 — Recorded lineage |
| `src/ui/report.py` | 30–33 | `build_report` | needs-review | An empty record list, or records with no `value` field, renders as "No signal detected. Result: None" and `signal_detected: False`. That merges "inconclusive / no data" into a measured "no effect". Only the free-text provenance line tells them apart. | Add a structured outcome (for example `detected` / `not-detected` / `inconclusive`) and render the inconclusive case distinctly | spine — Null results count |
| `src/services/source.py` | 1–4 | — | advisory | The module docstring describes a "Fetch/persist boundary" that "loads raw records from a data source". There is no fetch and no persistence: the function returns a hardcoded stub, and only the code comment and the output's `data_status` say so. No maturity term is used. | Label the module with a maturity term (`stub`) and drop the "persist" claim until it exists | P6 — Maturity vocabulary |
| — | — | — | advisory | The declared architecture names a layer direction but no source-of-truth layer. The audit does not infer one, so it cannot check whether derived logic is kept out of that layer. | Declare the source-of-truth layer (for example in an `AGENTS.md` / `CLAUDE.md` ruleset) | P1 — Source-of-truth layer |
| — | — | — | advisory | Adoption gap: no output has a versioned, validated contract (no version constant, validator or canonical key list). This is neither declared nor practiced anywhere, so it is reported once. The return-key lists in the docstrings are documentation, not contracts. | Add a version constant, key list and validator for the services output first | P7 — Output contracts |
| — | — | — | advisory | Adoption gap: there are no golden baselines and no tests at all, so drift in `mean`, `signal_detected` or `confidence` would go unnoticed. This is neither declared nor practiced anywhere, so it is reported once. | Pin the `load_and_aggregate` output on the stub records under priors v1.1.0 in a baseline test | P9 — Golden baselines |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ------------------------------------------- | ------------------------------------------- | ------------------------------- | -------------------------------- | --------------------------------------------- | -------------------------------- |
| `src/engine/aggregate.py` `aggregate_records` | YES — free-text `provenance` | YES, but hardcoded binary 1.0/0.0 (P5 — Named assumptions) | PARTIAL — count, field and config version appear only inside the provenance string; not a declared bearer | NO — adoption gap | YES — `result: None`, `signal_detected: False`; no-data is distinguished only in the provenance text | NO — adoption gap |
| `src/services/source.py` `load_and_aggregate` | YES — `stub source: …` plus `data_status: simulated` | YES — engine value capped by injected `stub_confidence` | YES — declared bearer: `source`, `record_count`, `field_names`, `config_version` (P8 — Recorded lineage) | NO — adoption gap | YES — `result: None` on no signal; raises when the simulated-output opt-in is absent | NO — adoption gap |
| `src/ui/report.py` `build_report` | YES — passed through from engine | YES — passed through from engine | NO — no source identity, field names or `data_status`; not a declared bearer | NO — adoption gap | PARTIAL — inconclusive renders as "No signal detected" | NO — adoption gap |

```
src/data/schema.py           read
src/data/__init__.py         read (empty)
src/engine/aggregate.py      read
src/engine/__init__.py       read (empty)
src/services/source.py       read
src/services/__init__.py     read (empty)
src/ui/report.py             read
src/ui/__init__.py           read (empty)
src/__init__.py              read (empty)
config/priors.toml           read
.importlinter                read
.plumb-line/enforcement.json read
coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: findings are drawn from the read set only. No test files or CI
configuration exist in the tree, so the audit could not confirm that the
.importlinter contract is executed anywhere. This audit does not claim
completeness beyond the files listed.
```

8 findings: 1 violation, 3 needs-review, 4 advisory
format-validation: scripts/check_report_format.py v6 — clean

---

I read all 12 files in the project and found 1 confirmed problem. The report passed the plugin's format checker. I didn't change the project; the only file I wrote is the report copy at `/tmp/plaudit/report.md`.

- **What passed:** all imports follow the declared direction. The services output records full lineage (source, record count, field names, config version). The simulated data is labelled `simulated` in that output, and `config/priors.toml` explicitly allows it.
- **The one violation:** the engine's confidence is hardcoded to 1.0 or 0.0 instead of coming from config.
- **No tests:** the project has no tests or CI files, so nothing shows the layering rule in `.importlinter` is actually run.

Since you weren't available, I didn't save `plumb-line-audit.md` to the project and didn't start any follow-up skill. When you're back, you can save the report and use `plumb-line-remediate` to work through the findings. `plumb-line-bootstrap` can declare the missing source-of-truth layer and set up enforcement.