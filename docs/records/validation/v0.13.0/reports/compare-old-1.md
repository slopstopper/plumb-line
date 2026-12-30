report-format: v4
scope:               repository
principles-revision: 1
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-truth layer      P3 — Confidence + provenance  P7 — Contracted outputs
P2 — One-way layering        P4 — Quarantined fakery       P8 — State-first lineage
P6 — Maturity vocabulary     P9 — Golden baseline + explain-the-drift
spine — null-result expressibility
```

Declared architecture (supplied in the invocation): layers ui -> services -> engine -> data, one-way, non-adjacent downward skips allowed; priors from `config/`; services is the lineage-bearing layer (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. No source-truth layer was declared, so P1 — Source-truth layer was not applied (see the advisory row). The P2 — One-way layering presence pass found no violations: `src/ui/report.py` imports engine (a permitted skip), `src/services/source.py` imports engine, `src/engine/aggregate.py` imports data, and `.importlinter` encodes the same order. The P4 — Quarantined fakery gate in services (`allow_simulated_output`, `data_status: simulated`, `stub source:` provenance, confidence capped by `stub_confidence`) is labelled, and a recorded owner decision in `config/priors.toml` opts it in. It is not a finding.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | violation | Confidence is a hardcoded restatement of the decision (`1.0 if signal_detected else 0.0`): a mean over 3 records barely above threshold is reported with full certainty, and a well-supported "no signal" result gets confidence 0.0, the same as no data at all | Derive confidence from evidence (sample size, margin to threshold) using injected, versioned priors from `config/`; keep confidence in the determination separate from the signal flag | P3 — Confidence + provenance |
| `src/engine/aggregate.py` | 27-48 | `aggregate_records` | needs-review | "Inconclusive" (no records / no values) is collapsed into `signal_detected: False`, and only the free-text provenance string and `mean: None` tell it apart from a real "no effect". `src/ui/report.py:30-33` then renders both as "No signal detected" | Add an explicit tri-state outcome (detected / not-detected / inconclusive) to the engine output and render it in the ui | spine — null-result expressibility |
| `src/services/source.py` | 1-4 | — | violation | The module docstring claims a "Fetch/persist boundary — loads raw records from a data source", but the module only returns an in-code stub and persists nothing | Label the module's maturity with the shared vocabulary (fetch = mock, persist = planned/not-implemented) | P6 — Maturity vocabulary |
| `src/services/source.py` | 54-59 | `load_and_aggregate` | needs-review | Lineage `field_names` comes from `records[0]` only, so the fields of mixed-shape records would go unrecorded. The source identity `stub/_STUB_RECORDS` has no content version or hash, so an edit to the stub can't be told apart from an earlier run | Record the union of field names across records, plus a content hash or version for the source | P8 — State-first lineage |
| `src/ui/report.py` | 11-49 | `build_report` | needs-review | The ui output skips services, so it carries no lineage and no `data_status`. If a caller passes simulated records, the report shows them unlabelled. The declaration names only services as lineage-bearing, so whether ui outputs must also carry lineage is not established | Owner to decide: route ui through `load_and_aggregate`, or pass lineage and `data_status` through to the ui output | P8 — State-first lineage |
| — | — | — | advisory | No source-truth layer is declared in the invocation or the project (there is no `AGENTS.md`/`CLAUDE.md`). Coverage of P1 — Source-truth layer is therefore `partial`: not applied rather than passed | Declare the source-truth layer (likely `src/data`, the owner should confirm) in a project ruleset file | P6 — Maturity vocabulary |
| — | — | — | advisory | Adoption gap: no output has a versioned contract (no version constant, validator, or canonical key list), and this is neither declared nor practiced. `src/data/schema.py` `FIELD_TYPES` says it is "for validation", but nothing validates against it | Give the service and ui outputs a version constant, a validator, and a key list | P7 — Contracted outputs |
| — | — | — | advisory | Adoption gap: there is no golden baseline and no test suite, so drift in derived outputs (mean, signal, confidence) would go unseen | Pin the stub-run service output in a golden baseline, and require a reason for any change to it | P9 — Golden baseline + explain-the-drift |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine — null-result expressibility) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` return dict | YES — free-text derivation string | PARTIAL — present, but a hardcoded binary 1.0/0.0 (P3 — Confidence + provenance finding) | PARTIAL — `weights_version` only; not a declared bearer | NO — adoption gap (P7 — Contracted outputs advisory) | PARTIAL — no-signal expressible; inconclusive conflated with it | NO — adoption gap |
| `src/services/source.py` `load_and_aggregate` return dict | YES — `stub source:` prefix and `data_status: simulated` | YES — engine value capped by injected `stub_confidence` | YES — source, record_count, field_names, config_version (gaps noted under P8 — State-first lineage needs-review) | NO — adoption gap (P7 — Contracted outputs advisory) | YES — `result: None` on no signal; RuntimeError refusal without opt-in | NO — adoption gap |
| `src/ui/report.py` `build_report` return dict | YES — engine provenance passed through | YES — engine confidence passed through | NO — only `weights_version`; whether ui must carry lineage is undeclared (P8 — State-first lineage needs-review) | NO — adoption gap (P7 — Contracted outputs advisory) | PARTIAL — "No signal detected" also shown for inconclusive input | NO — adoption gap |

```
src/ui/report.py              read
src/ui/__init__.py            read (empty)
src/services/source.py        read
src/services/__init__.py      read (empty)
src/engine/aggregate.py       read
src/engine/__init__.py        read (empty)
src/data/schema.py            read
src/data/__init__.py          read (empty)
src/__init__.py               read (empty)
config/priors.toml            read
.plumb-line/enforcement.json  read
.importlinter                 read
coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: the project has no test files. Every in-scope file was read, but
coverage of P1 — Source-truth layer is partial because no source-truth layer
was declared. Findings are drawn from the read set only, and this audit does
not claim completeness beyond it.
```

8 findings: 2 violations, 3 needs-review, 3 advisory
format-validation: scripts/check_report_format.py v6 — clean

---

I read every file in the project, and the plugin's format checker (v6) passed this exact text. Nothing in the project was changed. The only file I wrote is the temporary copy at `/tmp/pl/report.md`; I didn't save `plumb-line-audit.md` because you weren't here to approve it.

The two violations are the engine's hardcoded 1.0/0.0 confidence and the services docstring that describes fetch/persist behaviour the code doesn't have. The service output does record its lineage as declared.

If you want, the next step could be `plumb-line-remediate` to work through these findings. `plumb-line-bootstrap` could also help, because there are lineage gaps and no source-truth layer is declared. I haven't started either.