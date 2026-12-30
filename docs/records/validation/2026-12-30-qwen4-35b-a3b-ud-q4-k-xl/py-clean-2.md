report-format: v4
scope:               repository
principles-revision: 1
date:                2026-12-29
commit:              no repository (not version-controlled)

P1 — Source-truth layer      P4 — Quarantined fakery   P7 — Contracted outputs
P2 — One-way layering        P5 — Injectable priors    P8 — State-first lineage
P3 — Confidence + provenance P6 — Maturity vocabulary  P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

Declared architecture (supplied by the builder at invocation): one-way layer direction ui -> services -> engine -> data, with non-adjacent downward skips allowed; priors come from `config/`; the services layer is the lineage-bearing output — its result must record source identity, record count, field names, and config/version; outputs also carry provenance and confidence and propagate the priors version. The source-truth layer is NOT declared: no layer is named as receiving ground truth, and the repository holds no ruleset file (`AGENTS.md`, `CLAUDE.md`, or equivalent) recording the declaration — it exists only in this invocation. Coverage of P1 — Source-truth layer is therefore partial, and the gap is recorded as an advisory under P6 — Maturity vocabulary. Layering under P2 — One-way layering is declared and tool-enforced (`.importlinter` wired via `.plumb-line/enforcement.json`); every import in `src/` crosses downward only, and `ui -> engine` is a declared-allowed non-adjacent skip. No test files exist in scope, so check 10 has nothing to examine.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 28–66 | `aggregate_records` | needs-review | detection certainty is hardcoded as a 1.0/0.0 mapping in logic — a judgment-call prior that is not injected config | lift the confidence mapping into versioned config priors alongside `signal_threshold` | P5 — Injectable priors |
| `config/priors.toml` | — | — | needs-review | no code loads the priors file and there is no composition root, so the injected config dict's identity with the versioned priors is unestablished | add a loader/composition root that reads `config/priors.toml`, or record where injection is expected to happen | P5 — Injectable priors |
| (repository-wide) | — | — | advisory | no versioned, validated contract (version constant, validator, canonical key list) on any of the three public output shapes; contracts are adopted nowhere, so this is an adoption gap rather than per-output violations | adopt a contract convention per output shape, or record that these outputs are internal-only | P7 — Contracted outputs |
| (repository-wide) | — | — | advisory | no golden baseline pins any derived output, so drift would be silent; baselines are adopted nowhere | pin the engine and service outputs as baselines with a drift-explanation step | P9 — Golden baseline + explain-the-drift |
| (repository-wide) | — | — | advisory | source-truth layer undeclared and no in-repo ruleset file — the architecture exists only in the invocation, so P1 — Source-truth layer coverage is partial and the next audit would stop blind | record the declaration in a ruleset file (`AGENTS.md` or equivalent) naming the source-truth layer and the layer direction | P6 — Maturity vocabulary |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine — null-result expressibility) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `aggregate_records` (`src/engine/aggregate.py`) | YES — `provenance` string field | YES — `confidence` field, though built from the hardcoded 1.0/0.0 mapping noted above | NO — not a declared bearer; lineage is declared for the services layer only | NO — no validator, version constant, or key list (advisory adoption gap) | YES — `result`/`mean` None with `signal_detected` False for empty records or no values | NO — no golden baseline (advisory adoption gap) |
| `load_and_aggregate` (`src/services/source.py`) | YES — `provenance` string, prefixed "stub source:" | YES — engine confidence capped by the injected `stub_confidence` prior, never raised | YES — `lineage` records source identity, record count, field names, and config version | NO — no validator, version constant, or key list (advisory adoption gap) | YES — `result` None when no signal detected | NO — no golden baseline (advisory adoption gap) |
| `build_report` (`src/ui/report.py`) | YES — passed through from engine | YES — passed through from engine | NO — not a declared bearer; lineage is declared for the services layer only | NO — no validator, version constant, or key list (advisory adoption gap) | YES — `signal_detected` False and "No signal detected" display text | NO — no golden baseline (advisory adoption gap) |

coverage: 12/12 files read, 0 partial, 0 not-read (100%)

In-scope files (the full repository tree; no diff was given):

- `.importlinter` — read
- `.plumb-line/enforcement.json` — read
- `config/priors.toml` — read
- `src/__init__.py` — read (empty)
- `src/data/__init__.py` — read (empty)
- `src/data/schema.py` — read
- `src/engine/__init__.py` — read (empty)
- `src/engine/aggregate.py` — read
- `src/services/__init__.py` — read (empty)
- `src/services/source.py` — read
- `src/ui/__init__.py` — read (empty)
- `src/ui/report.py` — read

Note on P1 — Source-truth layer: coverage is partial — the layer itself is not declared anywhere, so no P1 — Source-truth layer finding is asserted against a specific module; the gap is recorded as the advisory above under P6 — Maturity vocabulary.

scope note: every file in the repository tree is listed above and was read; findings are drawn from this read set only. A file outside this tree would not be covered. This audit does not claim completeness beyond the listed tree.

format-validation: scripts/check_report_format.py v6 — clean

5 findings: 0 violations, 2 needs-review, 3 advisory
