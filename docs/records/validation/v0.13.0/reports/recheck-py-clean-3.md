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

Declared architecture (supplied in the invocation; the project has no AGENTS.md / CLAUDE.md ruleset): layers ui -> services -> engine -> data, one-way, non-adjacent downward skips allowed; priors from `config/`; the services output is the lineage bearer (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. No source-of-truth layer was declared, and the audit does not infer one, so coverage of P1 — Source-of-truth layer is partial. Boundary config `.importlinter` matches the declared direction.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/ui/report.py` | 11-52 | `build_report` | needs-review | The ui output reports a signal decision (`signal_detected`, mean) straight from the engine over caller-supplied records, and records no lineage: no source identity, record count field or field names, only `weights_version`. Lineage is declared only for services, but the sibling services output practises it and this output bypasses that layer | Decide whether ui outputs must bear lineage; if so, build the report from the services result (or take a lineage argument) and pass the `lineage` dict through | P8 — Recorded lineage |
| `src/ui/report.py` | 29-48 | `build_report` | needs-review | The provenance passed through is the engine's derivation string, which has no source identity, and there is no `data_status`. If a caller passes stand-in records, the report shows them as unlabelled results with engine confidence that the stub cap does not limit | Accept a source/provenance argument from the caller (or use the services result) so origin and the simulated label reach the display text and the structured keys | P3 — Provenance and confidence |
| `.importlinter` | 1-12 | — | needs-review | The layers contract is present and matches the declared direction. No CI config, hook or test in scope runs `lint-imports`, so the audit cannot tell whether enforcement uses tooling or relies on etiquette | Confirm that `lint-imports` runs in CI or in a pre-commit hook, or wire it in | P2 — One-way layering |
| — | — | — | advisory | No source-of-truth layer is declared (not in the invocation, and the project has no ruleset file), so P1 — Source-of-truth layer was checked only partially and the declared architecture exists only outside the repo | Record the layers, the source-of-truth layer and the lineage-bearer rule in a project ruleset file (for example AGENTS.md) | P6 — Maturity vocabulary |
| — | — | — | advisory | Adoption gap: no output has a versioned, validated contract (no version constant, validator or canonical key list). The shapes are described only in docstrings. `src/data/schema.py` `FIELD_TYPES` says it is "for validation", but no code uses it | Add a contract version, key list and validator for the services output first (the lineage bearer), and validate input records against `FIELD_TYPES` | P7 — Output contracts |
| — | — | — | advisory | Adoption gap: there are no golden baselines and no tests at all, so a change to the priors (for example `signal_threshold`, `full_confidence_records` or `stub_confidence`) would shift outputs with no visible drift | Pin the services output over the stub records at priors 1.2.0 in a baseline test, and require a reason when it changes | P9 — Golden baselines |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | YES — derivation string (field, n of m records, threshold, config version); no source identity, which the engine cannot know | YES — evidence-based, scaled by `full_confidence_records` from config | PARTIAL — `weights_version` and counts are in the provenance text only; not a declared bearer | NO — docstring only; adopted nowhere | YES — `signal_detected`/`result` None for no records or no values; "not detected" gives `result` None | NO — adopted nowhere |
| `src/services/source.py` `load_and_aggregate` | YES — "stub source:" prefix plus engine derivation; `data_status: simulated` | YES — engine confidence capped by `stub_confidence` from config | YES — `lineage` holds source, record_count, field_names and config_version (declared bearer, satisfied) | NO — docstring only; adopted nowhere | YES — passes the engine's None outcomes through, and refuses with RuntimeError when there is no opt-in | NO — adopted nowhere |
| `src/ui/report.py` `build_report` | PARTIAL — engine derivation string only; no source identity or stand-in label (see finding, P3 — Provenance and confidence) | YES — passed through from the engine | NO — no lineage; sibling services output practises it (see finding, P8 — Recorded lineage) | NO — docstring only; adopted nowhere | YES — "Inconclusive" and "No signal detected" branches | NO — adopted nowhere |

```
src/__init__.py                 read (empty)
src/data/__init__.py            read (empty)
src/data/schema.py              read
src/engine/__init__.py          read (empty)
src/engine/aggregate.py         read
src/services/__init__.py        read (empty)
src/services/source.py          read
src/ui/__init__.py              read (empty)
src/ui/report.py                read
config/priors.toml              read
.importlinter                   read
.plumb-line/enforcement.json    read
```

coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: every in-scope file was read. There are no test files in the project, so check 10 (test changed to pass) had nothing to examine. Coverage of P1 — Source-of-truth layer is partial because no source-of-truth layer was declared. Findings cover only the files listed above.

Checked and not flagged: every import goes downward (ui to engine is an allowed skip; services to engine; engine to data). Each prior (`signal_threshold`, `full_confidence_records`, `stub_confidence`, `version`) is injected from `config/priors.toml`, and no magic numbers were found in the logic. The stub records in `src/services/source.py` are labelled (`data_status: simulated`, "stub source:" provenance, a `stub/_STUB_RECORDS` lineage source), and they are gated by the owner opt-in `allow_simulated_output = true` recorded in config, so they are not an escaped stand-in. The services module calls itself "a stub for now", which is honest about its maturity.

6 findings: 0 violations, 3 needs-review, 3 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

I didn't change the project. The only file I wrote is the report draft at `/tmp/pl-audit/report.md`, which I used to run the plugin's format checker. Since you aren't here to answer, I haven't saved the report as `plumb-line-audit.md` in the project and haven't started any follow-up skill.

If you want to act on it later, you can save the report, pass the findings to `plumb-line-remediate`, or use `plumb-line-bootstrap` to record the architecture in the project and enforce the layer rule. That last one fits the advisory about the missing source-of-truth layer and the open question about `.importlinter`.