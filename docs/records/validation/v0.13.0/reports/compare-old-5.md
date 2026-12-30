report-format: v4
scope:               /srv/e19d773b/pipeline (repository)
principles-revision: 1
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-truth layer      P3 — Confidence + provenance  P6 — Maturity vocabulary
P2 — One-way layering        P4 — Quarantined fakery       P7 — Contracted outputs
P5 — Injectable priors       P8 — State-first lineage      P9 — Golden baseline + explain-the-drift
spine — null-result expressibility
```

Declared architecture (supplied in the invocation): layers ui -> services -> engine -> data, one-way, non-adjacent downward skips allowed; priors from `config/`; services are the lineage-bearing layer (source identity, record count, field names, config/version); outputs carry provenance and confidence and propagate the priors version. No source-truth layer was named, and none is inferred here, so P1 — Source-truth layer coverage is `partial`. The layer direction is enforced by `.importlinter` (a `layers` contract, which forbids upward imports and permits skips); every import read goes downward (`src/ui/report.py` -> engine is an allowed skip; services -> engine; engine -> data), so no P2 — One-way layering finding. The simulated stub in `src/services/source.py` is labelled (`data_status: "simulated"`, `stub source:` provenance), its confidence is capped by an injected prior, and it is gated behind an owner opt-in recorded in `config/priors.toml`, so no P4 — Quarantined fakery finding.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | violation | Confidence is set from the decision itself (`1.0 if signal_detected else 0.0`), not from the evidence: a mean over even one record reports full certainty, and `src/ui/report.py` displays it as `Confidence: 1.00` unchanged | Derive confidence from the evidence (record count, spread, distance from threshold), or inject the confidence model from versioned config; do not equate "signal detected" with certainty | P3 — Confidence + provenance |
| `src/engine/aggregate.py` | 27-65 | `aggregate_records` | needs-review | "No records", "no values for field" and "mean below threshold" all return the same structured state (`signal_detected: False`, `result: None`, `confidence: 0.0`); inconclusive and a confident "no effect" can be told apart only by parsing the free-text `provenance`, and a real no-effect result can never carry confidence above 0 | Add a structured outcome field (e.g. `detected` / `no_effect` / `inconclusive`) and let a no-effect result carry its own confidence | spine — null-result expressibility |
| `src/ui/report.py` | 11-49 | `build_report` | needs-review | The UI output calls the engine directly (an allowed layer skip), so it bypasses the lineage-bearing service layer: the displayed result records no source identity or field names and is not reproducible from its own fields, while its sibling service output does record lineage | Decide whether user-facing reports must be lineage-bearing; if so, build them from `load_and_aggregate` output or pass a lineage record through | P8 — State-first lineage |
| `src/services/source.py` | 1-4, 43 | `load_and_aggregate` | needs-review | The module calls itself a "Fetch/persist boundary" that "loads raw records from a data source", and the contract lists `data_status` as `'simulated' \| 'live'`, but there is no fetch, no persistence and no live path; only the stub exists, and no maturity term marks it | Label the module with the maturity vocabulary (`mock` for the source, `planned` for live fetch and persistence) and document `'live'` as not yet produced | P6 — Maturity vocabulary |
| `src/` (all output shapes) | — | — | advisory | No output has a versioned, validated contract (no version constant, no validator, no canonical key list; key lists live only in docstrings). Contracts are neither declared nor practiced anywhere, so this is one adoption gap, not one violation per output | Add a contract (version constant, key list, validator) at least for the service output | P7 — Contracted outputs |
| `src/` (all derived outputs) | — | — | advisory | No golden baseline and no tests exist; drift from a change to `signal_threshold`, `stub_confidence` or the stub records would go unnoticed. Baselines are neither declared nor practiced, so this is one adoption gap | Pin the service output for the current stub records and `config/priors.toml` v1.1.0, and require a recorded reason for any change | P9 — Golden baseline + explain-the-drift |
| repository root | — | — | advisory | The project has no ruleset file (`AGENTS.md`, `CLAUDE.md` or equivalent): the lineage, provenance and confidence rules exist only in this invocation, and no source-truth layer is declared, so P1 — Source-truth layer could not be checked | Record the declared architecture, including which layer holds source truth, in a ruleset file (`plumb-line-bootstrap` declaration-only entry) | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine — null-result expressibility) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `aggregate_records` (`src/engine/aggregate.py`) | YES — free-text derivation string with count, threshold, config version | YES but not evidence-based — `1.0`/`0.0` follows the decision (P3 — Confidence + provenance violation) | NO — not the declared bearer; its consumer in services records lineage | NO — docstring key list only (adoption gap) | PARTIAL — `result: None` possible, but no-effect and inconclusive collapse to one state | NO — none (adoption gap) |
| `load_and_aggregate` (`src/services/source.py`) | YES — `stub source:` prefix plus `data_status: "simulated"` | YES — engine confidence capped by injected `stub_confidence` | YES — `lineage` holds source, record_count, field_names, config_version (declared bearer satisfied) | NO — docstring key list only (adoption gap) | PARTIAL — inherits the engine's collapsed null; refuses unopted simulated output by raising | NO — none (adoption gap) |
| `build_report` (`src/ui/report.py`) | YES — engine provenance passed through | YES — engine confidence passed through (inherits the overstatement) | NO — bypasses the service layer; needs-review under P8 — State-first lineage | NO — docstring key list only (adoption gap) | PARTIAL — "No signal detected" text; inconclusive not distinguished | NO — none (adoption gap) |

| File | Status |
| ---- | ------ |
| `.importlinter` | read |
| `.plumb-line/enforcement.json` | read |
| `config/priors.toml` | read |
| `src/__init__.py` | read (empty) |
| `src/data/__init__.py` | read (empty) |
| `src/data/schema.py` | read |
| `src/engine/__init__.py` | read (empty) |
| `src/engine/aggregate.py` | read |
| `src/services/__init__.py` | read (empty) |
| `src/services/source.py` | read |
| `src/ui/__init__.py` | read (empty) |
| `src/ui/report.py` | read |

```
coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: every in-scope file was read. P1 — Source-truth layer coverage is partial
because the project declares no source-truth layer. Whether import-linter actually
runs (hook or CI) could not be checked: no hook or CI configuration is in the tree.
No tests exist, so check 10 had nothing to examine.
```

7 findings: 1 violation, 3 needs-review, 3 advisory

format-validation: scripts/check_report_format.py v6 — clean

---

I left the project unchanged. The report exists only at `/tmp/plaudit/report.md`, which is the file the checker passed. Normally I'd ask whether to save it as `plumb-line-audit.md` in the project. No one is here to answer and you told me not to change the project, so I didn't save it there.

The next steps also need your approval:
- **Fix the findings:** `plumb-line-remediate` can work from this report.
- **Plan the fixes first:** I can turn the findings into a fix plan.
- **Record the architecture:** `plumb-line-bootstrap` (declaration-only) can write the declared architecture into a ruleset file. That would include naming the source-truth layer, which this audit couldn't check because none is declared.