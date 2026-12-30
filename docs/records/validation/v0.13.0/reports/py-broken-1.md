report-format: v4
scope:               repository (/srv/5ab11a6a/pipeline)
principles-revision: 2
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-of-truth layer      P3 — Provenance and confidence  P5 — Named assumptions    P7 — Output contracts   P9 — Golden baselines
P2 — One-way layering           P4 — Labelled stand-ins         P6 — Maturity vocabulary  P8 — Recorded lineage
spine — Null results count
```

Declared architecture (supplied in the invocation; the project has no `AGENTS.md`/`CLAUDE.md`): layers `ui -> services -> engine -> data`, one-way, with non-adjacent downward skips allowed; priors come from `config/`; the services layer is the lineage-bearing output (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. Boundary config: `.importlinter` has a `layers` contract in the same order. No source-of-truth layer was declared, so none is inferred. P1 — Source-of-truth layer coverage is `partial`. P4 — Labelled stand-ins was checked and gave no finding: `_STUB_RECORDS` is labelled (`data_status: "simulated"`, provenance `stub source: …`), and the opt-in `allow_simulated_output = true` is recorded in `config/priors.toml` with the owner's reason, and enforced in `load_and_aggregate`. No test files exist, so check 10 (test changed to pass) has nothing to examine.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/data/schema.py` | 7, 24-26 | `validate_and_display` | violation | The bottom layer (data) imports `src.ui.report.build_report`, the top layer. This is an upward import against the declared `ui -> services -> engine -> data` direction, and it makes an import cycle `ui -> engine -> data -> ui`. The `.importlinter` layers contract forbids it, but nothing shows the linter runs as a gate (no CI or hook config in the tree). | Move `validate_and_display` into `ui` (or a named composition root), keep `data` free of upward imports, and run `lint-imports` in CI or a pre-commit hook. | P2 — One-way layering |
| `src/engine/aggregate.py` | 9, 52 | `aggregate_records` | violation | The signal threshold is hardcoded as `SIGNAL_THRESHOLD = 0.65`, and the injected `config["signal_threshold"]` (in `config/priors.toml` and documented in the docstring) is never read. Changing the prior in config has no effect. The output still stamps `weights_version` from config, so it claims a config version whose threshold it did not use. | Read `threshold = config["signal_threshold"]` and delete the module constant, so the recorded version is the one that governed the result. | P5 — Named assumptions |
| `src/engine/aggregate.py` | 65 | `aggregate_records` | needs-review | Confidence is a hardcoded `1.0 if signal_detected else 0.0`. It copies the decision rather than measuring certainty. A mean just over the threshold from 3 records is reported as fully certain, and the values 1.0/0.0 are unnamed priors. | Derive confidence from the data (n, variance, margin over threshold) or inject it from versioned config, and state what it measures. | P3 — Provenance and confidence |
| `src/engine/aggregate.py` | 29-37, 42-50, 59-65 | `aggregate_records` | needs-review | "Inconclusive" (no records or no values) and "no effect" (mean below threshold) both come out as `signal_detected: False, result: None, confidence: 0.0`. A measured null result is folded into zero confidence, so consumers cannot tell it apart from no data. Only the free-text provenance tells them apart. | Add an explicit outcome field (e.g. `detected` / `not-detected` / `inconclusive`) and keep confidence for how sure the outcome is. | spine — Null results count |
| `src/services/source.py` | 47-55 | `load_and_aggregate` | violation | The declared lineage-bearing service output records no lineage. It has no source identity (only the free-text `"stub source: …"`), no structured record count, no field names, and only `weights_version` for config. The count and field name exist only inside the provenance string, and a provenance string does not satisfy lineage. | Add a structured `lineage` field: source id (e.g. `stub:_STUB_RECORDS`), `record_count`, the field names read/aggregated, the config version and the effective threshold. Add a test that asserts it is present. | P8 — Recorded lineage |
| `src/services/source.py` | 52 | `load_and_aggregate` | needs-review | The engine's confidence is discarded and replaced with the flat prior `config["stub_confidence"]` (0.8). A no-signal or inconclusive engine result (confidence 0.0) is reported with confidence 0.8, so the uncertainty from downstream is not passed on. | Combine the source confidence with the engine's (e.g. product or min), or carry both under named keys. | P3 — Provenance and confidence |
| `src/ui/report.py` | 34-45 | `build_report` | violation | The structured output drops `weights_version`. The declared rule says outputs propagate the priors version, and both sibling outputs (engine, services) carry it. Here it survives only inside the human-readable `display_text`. | Return `weights_version` (and ideally `data_status`) as structured keys next to provenance and confidence. | P5 — Named assumptions |
| `src/services/source.py` | 1-4, 38 | `load_and_aggregate` | advisory | The module calls itself the "Fetch/persist boundary — loads raw records from a data source", and `data_status` documents `'live'`. It fetches nothing, persists nothing, and has no live path. The function docstring says the data is simulated, but the module does not label its maturity as `stub`. | Mark the module `stub` in the maturity vocabulary and describe `'live'` as `planned`. | P6 — Maturity vocabulary |
| `—` | — | — | advisory | No source-of-truth layer is declared, either in the invocation or in a ruleset file (no `AGENTS.md`/`CLAUDE.md`). The project's rule about which layer holds ground truth lives only as vibes. P1 — Source-of-truth layer checks are therefore partial: the audit did not infer one. | Declare the source-of-truth layer (e.g. via `plumb-line-bootstrap`'s declaration-only entry) in a ruleset file. | P6 — Maturity vocabulary |
| `—` | — | — | advisory | Adoption gap: no output has a versioned, validated contract (no version constant, validator, or canonical key list), and none is declared. Reported once, not per output. | Add a contract (version + key list + validator) for the service output first, since it is the public lineage-bearing shape. | P7 — Output contracts |
| `—` | — | — | advisory | Adoption gap: no golden baseline pins any derived output, and none is declared or practiced. Reported once. | Pin the service output for the stub dataset (mean 0.7033, signal detected, priors 1.1.0) and require a reason on drift. | P9 — Golden baselines |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | yes — free-text `provenance` | yes — but hardcoded 1.0/0.0 (needs-review, P3 — Provenance and confidence) | partial — `weights_version` only; count and field only in text; not a declared bearer | NO — adoption gap (P7 — Output contracts) | partial — `result: None`, but no effect and inconclusive are merged (spine — Null results count) | NO — adoption gap (P9 — Golden baselines) |
| `src/services/source.py` `load_and_aggregate` | yes — `"stub source: …"` plus `data_status` | yes — but overrides engine confidence with flat prior (needs-review, P3 — Provenance and confidence) | NO — declared bearer (P8 — Recorded lineage) | NO — adoption gap (P7 — Output contracts) | yes — `result: None` / `signal_detected: False`; refuses without opt-in | NO — adoption gap (P9 — Golden baselines) |
| `src/ui/report.py` `build_report` | yes — passed through from engine | yes — passed through from engine | NO — `weights_version` dropped from structured output (P5 — Named assumptions); not a declared bearer | NO — adoption gap (P7 — Output contracts) | yes — "No signal detected" path | NO — adoption gap (P9 — Golden baselines) |
| `src/data/schema.py` `validate_and_display` | inherits `build_report` | inherits `build_report` | NO — inherits `build_report` | NO — adoption gap (P7 — Output contracts) | inherits `build_report` | NO — adoption gap (P9 — Golden baselines) |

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

```
coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: every in-scope file was read; P1 — Source-of-truth layer coverage is partial because no source-of-truth layer is declared. No test files exist in the tree.
```

11 findings: 4 violations, 3 needs-review, 4 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

I didn't change anything in the project. The only file I wrote is the report itself, at `/tmp/pl/report.md`. Since you're not here to answer, I haven't saved `plumb-line-audit.md` into the project and haven't started any follow-up skill.

The main issues:
- **Upward import:** the data layer imports from the ui layer, which goes against the declared direction.
- **Threshold ignored:** the engine uses a hardcoded threshold of 0.65 and never reads the one in `config/priors.toml`.
- **No lineage:** the service result records none of the inputs needed to reproduce it.
- **Version dropped:** the ui output leaves out the priors version.

Possible next steps, if you want them:
- **Fix the findings:** run `plumb-line-remediate` with this report.
- **Set up enforcement:** run `plumb-line-bootstrap` to declare the source-of-truth layer and add checks that run automatically. Today `.importlinter` would block the upward import, but nothing in the project shows it ever runs.