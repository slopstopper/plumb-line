report-format: v4
scope:               repository (/srv/1ca621c8/pipeline)
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-of-truth layer      P6 — Maturity vocabulary  P8 — Recorded lineage
P2 — One-way layering           P7 — Output contracts     P9 — Golden baselines
P3 — Provenance and confidence  P4 — Labelled stand-ins   P5 — Named assumptions
spine — Null results count
```

Declared architecture (as supplied in the invocation): one-way direction ui -> services -> engine -> data, non-adjacent downward skips allowed; priors come from `config/`; the service layer's output is lineage-bearing (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. No source-of-truth layer was named, and the project has no ruleset file (`AGENTS.md` / `CLAUDE.md`), so P1 — Source-of-truth layer is checked only partially (see first row). P2 — One-way layering is enforced by `.importlinter` (a `layers` contract, which permits downward skips); every import in the tree (`ui -> engine`, `services -> engine`, `engine -> data`) runs downward. Priors (`signal_threshold`, `full_confidence_records`, `stub_confidence`, `allow_simulated_output`) are all read from injected config with a `version`, so no P5 — Named assumptions finding. The stub dataset is labelled (`data_status: "simulated"`, `stub source:` provenance prefix, confidence capped by `stub_confidence`) and its egress is gated by a recorded opt-in in `config/priors.toml`, so no P4 — Labelled stand-ins finding. No tests exist, so check 10 has nothing to examine.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| — | — | — | advisory | No source-of-truth layer is declared, either in the supplied architecture or in a ruleset file, so P1 — Source-of-truth layer cannot be checked against a declaration and its coverage is partial. The audit did not guess a layer. | Record the source-of-truth layer (likely `data`, but the owner must decide) in a ruleset file such as `AGENTS.md` | P6 — Maturity vocabulary |
| `src/ui/report.py` | 11-52 | `build_report` | needs-review | Calls the engine directly on records supplied by the caller and returns provenance, confidence and `weights_version`, but no `lineage` and no source identity or `data_status`. The sibling service output records both. The declaration scopes lineage to the service layer, so whether this UI output must carry it is unsettled. Stub records passed in here would come out unlabelled. | Decide whether `build_report` should consume the `load_and_aggregate` result, passing `lineage`/`data_status` through, rather than raw records; or record that UI output is exempt | P8 — Recorded lineage |
| — | — | — | advisory | Adoption gap: no public output has a versioned, validated contract (no version constant, validator or canonical key list). This is neither declared nor practised anywhere, so it is reported once as a maturity note, not per output. | Add a contract (version + key list + validator) for the service output first, since it is the declared lineage-bearing output | P7 — Output contracts |
| — | — | — | advisory | Adoption gap: there is no golden baseline and no test suite at all. The fixed stub dataset (mean 0.7033 against threshold 0.65 under priors v1.2.0) is an easy first pin. The lack of tests also means no module can honestly be called `current`. | Add a baseline test pinning the `load_and_aggregate` output, including `lineage` | P9 — Golden baselines |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | yes — derivation string with N of M records, threshold, config version | yes — evidence-based, `full_confidence_records` from config | partial — `weights_version` only; engine is not the declared bearer, and the service adds full lineage | NO — adoption gap (P7 — Output contracts) | yes — `signal_detected: None` with confidence 0.0 for no records/values; False with `result: None` for no signal | NO — adoption gap (P9 — Golden baselines) |
| `src/services/source.py` `load_and_aggregate` | yes — `stub source:` prefix plus engine derivation; `data_status: "simulated"` | yes — engine confidence capped by `stub_confidence` | yes — `lineage` dict with source, record_count, field_names, config_version (declared bearer satisfied) | NO — adoption gap (P7 — Output contracts) | yes — passes through None/False; refuses with RuntimeError without opt-in | NO — adoption gap (P9 — Golden baselines) |
| `src/ui/report.py` `build_report` | partial — engine derivation passed through; no source identity or data_status | yes — passed through from engine | NO — no lineage field; needs-review, not the declared bearer (P8 — Recorded lineage) | NO — adoption gap (P7 — Output contracts) | yes — "Inconclusive" and "No signal detected" paths | NO — adoption gap (P9 — Golden baselines) |

Coverage map:

| File | Status |
| ---- | ------ |
| `.importlinter` | read |
| `.plumb-line/enforcement.json` | read |
| `config/priors.toml` | read |
| `src/__init__.py` (empty) | read |
| `src/data/__init__.py` (empty) | read |
| `src/data/schema.py` | read |
| `src/engine/__init__.py` (empty) | read |
| `src/engine/aggregate.py` | read |
| `src/services/__init__.py` (empty) | read |
| `src/services/source.py` | read |
| `src/ui/__init__.py` (empty) | read |
| `src/ui/report.py` | read |

```
coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: findings are drawn from the read set only. Every in-scope file was
read, but P1 — Source-of-truth layer coverage is partial because no
source-of-truth layer is declared. Nothing was executed: import-linter and the
code were not run, so the findings come from reading the code only.
```

4 findings: 0 violations, 1 needs-review, 3 advisory
format-validation: scripts/check_report_format.py v6 — clean

---

The audit found no violations. Only one finding needs a decision from the owner: whether the UI report should carry lineage. The other three are advisories about rules the project hasn't adopted yet. The project was not changed. The only file written is a copy of this report at `/tmp/plumb-audit-report.md`, which the format checker passed. Since no one is here to answer, I did not save `plumb-line-audit.md` or start any follow-up skill. When you're back, I can save the report or start `plumb-line-remediate` with these findings.