report-format: v4
scope:               repository
principles-revision: 1
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-truth layer      P3 — Confidence + provenance  P6 — Maturity vocabulary
P2 — One-way layering        P5 — Injectable priors        P7 — Contracted outputs
P8 — State-first lineage     P9 — Golden baseline + explain-the-drift
spine — null-result expressibility
```

Declared architecture (supplied in the invocation): layers ui -> services -> engine -> data, one-way, non-adjacent downward skips allowed (P2 — One-way layering); priors come from `config/` (P5 — Injectable priors); the service layer is the lineage-bearing output (P8 — State-first lineage); outputs carry provenance and confidence and propagate the priors version (P3 — Confidence + provenance). No source-truth layer was declared, so none is inferred and P1 — Source-truth layer coverage is partial. The import direction is checked by `.importlinter` (layers contract src.ui > src.services > src.engine > src.data). Every import in the tree goes downward (ui→engine, services→engine, engine→data), so no P2 — One-way layering leak was found.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | violation | Confidence mapping is a hardcoded judgment call (`1.0 if signal_detected else 0.0`). It is not injected from `config/` and not covered by the priors version, while sibling judgment values (`signal_threshold`, `stub_confidence`) are injected | Lift the confidence model (or its parameters) into `config/priors.toml` under the versioned priors and read it from `config` | P5 — Injectable priors |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | needs-review | Any mean ≥ threshold gets confidence 1.0 regardless of record count or margin (3 records, mean 0.7033 vs 0.65 → 1.0). `src/ui/report.py:45` passes this through uncapped, so the UI shows full certainty for a marginal result | Derive confidence from evidence (n, margin, variance) or label it as a placeholder confidence; keep the services cap | P3 — Confidence + provenance |
| `src/engine/aggregate.py` | 27–48, 63 | `aggregate_records` | needs-review | A determinate "no signal" (mean below threshold) returns `signal_detected=False, result=None, confidence=0.0`, which is identical to "no records" and "no values" (inconclusive). The no-effect and inconclusive outcomes are collapsed into one zero and can only be told apart by parsing free-text `provenance` | Add an explicit outcome field (e.g. `detected` / `not-detected` / `inconclusive`) and give a determinate null its own confidence | spine — null-result expressibility |
| `src/services/source.py` | 54–59 | `load_and_aggregate` | needs-review | Lineage records `config_version` but not the prior values used (`signal_threshold`, `stub_confidence`). No code loads `config/priors.toml`, and `config` is a caller-built dict, so nothing ties the recorded version to the values that produced the result | Load priors from `config/` in one place and record the version (or the prior values or a hash) from that loader in lineage | P8 — State-first lineage |
| `src/ui/report.py` | 8, 28–49 | `build_report` | advisory | UI goes straight to the engine and never through the lineage-bearing service, so displayed results carry no lineage and no `data_status`. This is allowed by the declared skip rule, and lineage is declared only for services | Consider routing displayed results through the service output, or passing lineage and `data_status` through to the UI | P8 — State-first lineage |
| `src/services/source.py` | 1–4, 19 | `load_and_aggregate` | advisory | The docstrings call this the "Fetch/persist boundary" and say it "Load[s] records from the data source", but it is a stub that persists nothing. It is honestly labelled at runtime (`data_status: simulated`, opt-in gate, confidence cap). The maturity vocabulary is not used anywhere in the repo | Label the module `mock` in maturity vocabulary and describe it as such in its docstring | P6 — Maturity vocabulary |
| — | — | — | advisory | Architecture gap: no source-truth layer is declared in the invocation or in a ruleset file (no `AGENTS.md` / `CLAUDE.md`). P1 — Source-truth layer is therefore unchecked | Declare the source-truth layer in a project ruleset file (e.g. via the `plumb-line-bootstrap` declaration-only entry) | P6 — Maturity vocabulary |
| — | — | — | advisory | Adoption gap: no output has a versioned, validated contract (no version constant, validator, or key list). This is neither declared nor practiced, so it is reported once | Add a contract (version + validator + key list) for the service output first | P7 — Contracted outputs |
| — | — | — | advisory | Adoption gap: no tests and no golden baseline exist anywhere, so derived outputs can drift silently. This is neither declared nor practiced, so it is reported once | Pin the service and engine outputs for the stub dataset in a golden baseline test | P9 — Golden baseline + explain-the-drift |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine — null-result expressibility) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | YES — free-text string with field, n, threshold, version | PARTIAL — binary 1.0/0.0, hardcoded (P5 — Injectable priors) | NO — not a declared bearer; reproduction details only inside the provenance string | NO — adoption gap | PARTIAL — null expressible, but no-effect and inconclusive are collapsed | NO — adoption gap |
| `src/services/source.py` `load_and_aggregate` | YES — "stub source: …" plus `data_status` | YES — engine value capped by injected `stub_confidence` | YES — source, record_count, field_names, config_version; prior values not tied to the version (needs-review) | NO — adoption gap | YES — passes through engine null; refuses without opt-in | NO — adoption gap |
| `src/ui/report.py` `build_report` | YES — passed through from engine | YES — passed through uncapped from engine | NO — not a declared bearer; bypasses service lineage (advisory) | NO — adoption gap | YES — "No signal detected" path | NO — adoption gap |

```
src/data/schema.py          read
src/engine/aggregate.py     read
src/services/source.py      read
src/ui/report.py            read
src/__init__.py             read (empty)
src/data/__init__.py        read (empty)
src/engine/__init__.py      read (empty)
src/services/__init__.py    read (empty)
src/ui/__init__.py          read (empty)
config/priors.toml          read
.importlinter               read
.plumb-line/enforcement.json read
coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: every in-scope file was read; no test files exist. P1 — Source-truth layer coverage is partial because no source-truth layer was declared. This audit does not claim completeness beyond the read set and the checks catalogued.
```

9 findings: 1 violation, 3 needs-review, 5 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

**Summary:** There is one confirmed violation: the engine hard-codes its confidence as 1.0 or 0.0 in `src/engine/aggregate.py:63` instead of reading it from `config/`. The service layer's output meets the declared rule: its lineage records the source, record count, field names and config version. The simulated stub data is labelled, needs an opt-in and has its confidence capped. Three findings need review: confidence 1.0 for a marginal result, "no effect" and "inconclusive" both coming out as 0.0, and a recorded config version that nothing ties to the prior values actually used.

I didn't save the report to `plumb-line-audit.md`, because the skill only writes that file when you say yes. The project is unchanged; the only file I wrote was a temporary copy in `/tmp/audit/report.md`.

**Next steps:** I can save the report, or hand it to `plumb-line-remediate` to propose fixes (it shows a diff for each finding). I can also run `plumb-line-bootstrap` to declare the source-truth layer and set up provenance and lineage enforcement.