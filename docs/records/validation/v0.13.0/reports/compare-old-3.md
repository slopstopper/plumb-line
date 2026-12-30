report-format: v4
scope:               /srv/ae5e1a71/pipeline (repository)
principles-revision: 1
date:                2026-12-30
commit:              no repository (not version-controlled)

```
P1 — Source-truth layer      P3 — Confidence + provenance  P6 — Maturity vocabulary
P2 — One-way layering        P4 — Quarantined fakery       P7 — Contracted outputs
P5 — Injectable priors       P8 — State-first lineage      P9 — Golden baseline + explain-the-drift
spine — null-result expressibility
```

Declared architecture (supplied in the invocation): layers ui -> services -> engine -> data, one-way, with non-adjacent downward skips allowed; priors come from `config/`; the services layer bears lineage (source identity, record count, field names, config/version); outputs carry provenance and confidence and pass on the priors version. No source-truth layer was named, and the project has no ruleset file (`AGENTS.md` / `CLAUDE.md`). P1 — Source-truth layer is therefore checked only in part (see the first finding). P2 — One-way layering is enforced by `.importlinter` (a layers contract, which permits downward skips) and matches the declaration. Every import observed points downward: ui -> engine is an allowed skip, services -> engine and engine -> data are adjacent.

Traversal plan: the whole source tree is small (12 files), so every file was read in full: `src/**/*.py`, `config/priors.toml`, `.importlinter` and `.plumb-line/enforcement.json`. The project has no test files.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| — | — | — | advisory | No source-truth layer is declared in the invocation or in a project ruleset, so checks under P1 — Source-truth layer are partial. The audit did not infer one. `src/data/` holds only static schema constants, and the stub lives in services. | Declare the source-truth layer and what must never enter it in a ruleset file (e.g. `AGENTS.md`) | P6 — Maturity vocabulary |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | needs-review | Confidence is a copy of the decision (1.0 when the mean is at or above the threshold, else 0.0). It ignores record count and the margin from the threshold. A mean of 0.651 over 1 record reports full certainty, and via `ui/report.py`, which has no stub cap, that 1.0 reaches the display unqualified. | Derive confidence from the evidence (n, spread, margin from the threshold), or label it as a decision flag rather than a confidence | P3 — Confidence + provenance |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | needs-review | The 1.0 / 0.0 confidence mapping is a judgment call written into the logic. It is not injected from `config/priors.toml`, unlike `signal_threshold` and `stub_confidence`. | Lift the confidence model or its parameters into versioned config | P5 — Injectable priors |
| `src/engine/aggregate.py` | 27-48, 63 | `aggregate_records` | needs-review | "Inconclusive" (no records, or no numeric values) and "tested, no effect" (mean below the threshold) return the same structure: `signal_detected=False`, `result=None`, `confidence=0.0`. Only the free-text provenance tells them apart, so a caller cannot tell "no data" from a measured null without parsing the string. | Add a structured outcome field (e.g. `detected` / `no_effect` / `inconclusive`) and pass it through services and ui | spine — null-result expressibility |
| — | — | — | advisory | Adoption gap: no public output (`aggregate_records`, `load_and_aggregate`, `build_report`) has a versioned, validated contract (no validator, version constant or canonical key list). Contracts are neither declared nor practiced anywhere, so this is reported once. | Give each public output shape a version constant, a key list and a validator | P7 — Contracted outputs |
| — | — | — | advisory | Adoption gap: no golden baseline or tests pin any derived output (e.g. the stub mean 0.7033 at threshold 0.65). Baselines are neither declared nor practiced, so this is reported once. | Add a pinned baseline for the service output with a drift-explanation step | P9 — Golden baseline + explain-the-drift |

Presence-pass notes, where nothing was flagged. The stub records in `src/services/source.py` are labelled (`data_status: "simulated"`, provenance prefixed `stub source:`), their confidence is capped by the injected `stub_confidence`, and they are released only through the config opt-in `allow_simulated_output = true`, which carries a recorded reason. That satisfies P4 — Quarantined fakery. `signal_threshold` and `stub_confidence` are injected and versioned (`version = "1.1.0"`). The service output records lineage (source, record_count, field_names, config_version), as declared under P8 — State-first lineage. No code or docs overstate maturity. The project has no tests, so check 10 has nothing to judge.

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine — null-result expressibility) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | yes — free-text derivation string with count, threshold and config version | partial — present, but a binary copy of the decision (needs-review) | n/a — engine is not the declared bearer; provenance string names the count and config version, and `weights_version` is passed on | NO — adoption gap (P7 — Contracted outputs) | partial — no-effect is expressible, but inconclusive collapses into it (needs-review) | NO — adoption gap |
| `src/services/source.py` `load_and_aggregate` | yes — `stub source:` prefix plus engine derivation | yes — engine value capped by injected `stub_confidence` | yes — declared bearer: source, record_count, field_names, config_version | NO — adoption gap (P7 — Contracted outputs) | yes — refuses without opt-in, and passes through `result=None` for no signal (inherits the inconclusive collapse) | NO — adoption gap |
| `src/ui/report.py` `build_report` | yes — passed through from engine | yes — passed through, uncapped (see the P3 — Confidence + provenance finding) | n/a — not the declared bearer; `weights_version` is passed on as a structured key | NO — adoption gap (P7 — Contracted outputs) | partial — "No signal detected" is shown, but inconclusive is not distinguished | NO — adoption gap |

```
src/__init__.py                read
src/data/__init__.py           read
src/data/schema.py             read
src/engine/__init__.py         read
src/engine/aggregate.py        read
src/services/__init__.py       read
src/services/source.py         read
src/ui/__init__.py             read
src/ui/report.py               read
config/priors.toml             read
.importlinter                  read
.plumb-line/enforcement.json   read
```

coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: every in-scope file was read. Coverage of P1 — Source-truth layer is partial because no source-truth layer was declared. The import-linter contract was read but not executed.

6 findings: 0 violations, 3 needs-review, 3 advisory
format-validation: scripts/check_report_format.py v6 — clean

---

The audit found no confirmed violations: 3 findings need review and 3 are advisory. I read all 12 files but changed nothing in the project. The report was saved only to `/tmp/plumb-audit.md`. Since you couldn't be asked, I didn't save `plumb-line-audit.md` or start a follow-up skill. If you want to act on the findings, the next step is `plumb-line-remediate` on this report.