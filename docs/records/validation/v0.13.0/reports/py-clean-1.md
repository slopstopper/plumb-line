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

Declared architecture (supplied in the invocation; the repo has no `AGENTS.md`/`CLAUDE.md` ruleset): layers `ui -> services -> engine -> data`, one-way, non-adjacent downward skips allowed (P2 — One-way layering); priors come from `config/` (P5 — Named assumptions); `services` is the declared lineage bearer (P8 — Recorded lineage); outputs carry provenance and confidence and propagate the priors version (P3 — Provenance and confidence). No source-of-truth layer was declared, so P1 — Source-of-truth layer is checked only partially and no such layer is inferred.

Stand-in check: `src/services/source.py` returns stub records, but the opt-in (`allow_simulated_output = true`) is recorded in `config/priors.toml` with the owner named, the service refuses without it, and the output stays labelled (`data_status: "simulated"`, `"stub source: …"` provenance, lineage `source: "stub/_STUB_RECORDS"`). Under P4 — Labelled stand-ins, that is not a finding. Imports `ui -> engine`, `services -> engine` and `engine -> data` all go downward and are allowed.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | violation | Confidence is just the decision boolean cast to a number: 1.0 whenever mean ≥ threshold, however few records there are (3 in the stub) or however close to the threshold the mean is, and 0.0 when there is no signal. A clear "no signal" result is reported as having zero confidence, so the certainty of the result gets mixed up with the outcome itself. | Work confidence out from the evidence (sample size, distance from the threshold, or variance), or label it as an assumed value. Keep confidence in the result separate from the result's direction. | P3 — Provenance and confidence |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | needs-review | The confidence levels 1.0 and 0.0 are hardcoded judgement calls in the logic. They are not in `config/priors.toml`, unlike `signal_threshold` and `stub_confidence`. | Move them into versioned priors, or replace them with a derived measure (see the row above). | P5 — Named assumptions |
| `src/engine/aggregate.py` | 27-48 | `aggregate_records` | needs-review | When the input is empty or has no `value` field, the result is `signal_detected: False`, `confidence: 0.0`. That is the same shape as a real "no signal" result, so an inconclusive or no-data outcome looks like a measured null. Only the free-text provenance tells them apart. | Add an explicit outcome field (for example `detected` / `not_detected` / `inconclusive`) so "no data" is not collapsed into "no effect". | spine — Null results count |
| `src/engine/aggregate.py` | 38 | `aggregate_records` | needs-review | Records without the numeric field are silently dropped (`if field in r`). The service lineage records `record_count = len(records)`, not how many records the mean was actually computed over, so lineage can overstate the inputs used. Values are not type-checked against `FIELD_TYPES` either. | Report the count of values used and the count dropped as structured output, and carry both into the service `lineage`. Validate against `FIELD_TYPES`. | P8 — Recorded lineage |
| `src/ui/report.py` | 11-49 | `build_report` | needs-review | The UI runs the engine on records it gets from the caller, which bypasses the services layer. That skip is allowed by the declared direction, but it means the UI output has no source identity (its provenance only describes the derivation), no `data_status`, no lineage, and none of the service's simulated-output gate. A stand-in fed in here would show up as "Signal detected … Confidence: 1.00" with no label. | Have the UI format the service output (which keeps source, `data_status` and lineage), or require the records' origin and stand-in label as inputs and pass them through. | P3 — Provenance and confidence |
| `src/services/source.py` | 1-4, 17-19 | `load_and_aggregate` | needs-review | The module calls itself a "Fetch/persist boundary" that "loads raw records from a data source". Nothing is fetched or persisted. It returns a fixed in-module dataset, and neither the module nor the function is labelled with the maturity term `stub`. The function docstring does say the records are simulated. | Label the module and function `stub` (live fetch `planned`, persist `not-implemented` or `planned`), and drop "persist" until it exists. | P6 — Maturity vocabulary |
| `config/priors.toml` | — | — | needs-review | The priors are declared to come from `config/`, but no code in scope loads `config/priors.toml`. Every function takes a `config` dict from the caller, so in this repo nothing ties the propagated `weights_version`, the threshold, or the `allow_simulated_output` opt-in to the versioned file. | Add one loader (at a named composition root) that reads `config/priors.toml` and passes it in, so the recorded version is the version that was actually applied. | P5 — Named assumptions |
| `.importlinter` | — | — | advisory | The one-way layering contract exists (and `.plumb-line/enforcement.json` points to it), but nothing in scope runs it: no CI config, no hook, not a git repository. Enforcement could not be confirmed. | Run `lint-imports` in CI or a pre-commit hook. | P2 — One-way layering |
| — | — | — | advisory | No source-of-truth layer is declared, either in the invocation or in a repo ruleset, and there is no ruleset file at all. The architecture exists only in docstrings and the prompt, so checks under P1 — Source-of-truth layer are partial. (`src/data/schema.py` holds only static type maps, and no derived logic was seen there.) | Declare the source-of-truth layer and the layer rules in an `AGENTS.md` or similar (`plumb-line-bootstrap`, declaration-only entry). | P6 — Maturity vocabulary |
| — | — | — | advisory | Adoption gap: no output has a versioned, validated contract (no version constant, validator, or canonical key list). Key lists exist only in docstrings. This is neither declared nor practiced, so it is reported once. | Add a contract version, key list and validator for the service output first, as it is the lineage-bearing output. | P7 — Output contracts |
| — | — | — | advisory | Adoption gap: there are no tests and no golden baselines anywhere in the repo. This is neither declared nor practiced, so it is reported once. | Pin the service output for the stub dataset at priors v1.1.0 (mean 0.7033, signal detected, confidence 0.8). | P9 — Golden baselines |

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | YES: derivation string (field, n, threshold, config version). Source identity is not known at this layer | PARTIAL: present, but a binary 1.0/0.0 copy of the decision | PARTIAL: only `weights_version` and the free text. Not the declared bearer | NO: docstring key list only | PARTIAL: no-signal is expressible, but inconclusive collapses into it | NO |
| `src/services/source.py` `load_and_aggregate` | YES: `"stub source: …"` plus `data_status` | YES: engine value capped by `stub_confidence` from config | YES: source, record_count, field_names, config_version (record_count can differ from values used; see finding) | NO: docstring key list only | YES: `result None` / `signal_detected False`; refuses without opt-in | NO |
| `src/ui/report.py` `build_report` | PARTIAL: derivation only, no source identity or `data_status` | YES: passed through from the engine | NO: not the declared bearer, and it bypasses the one that is (P8 — Recorded lineage) | NO: docstring key list only | YES: "No signal detected" path | NO |

```
src/__init__.py            read (empty)
src/data/__init__.py       read (empty)
src/data/schema.py         read
src/engine/__init__.py     read (empty)
src/engine/aggregate.py    read
src/services/__init__.py   read (empty)
src/services/source.py     read
src/ui/__init__.py         read (empty)
src/ui/report.py           read
config/priors.toml         read
.importlinter              read
.plumb-line/enforcement.json read
```

coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: every file in scope was read. No tests exist, so nothing was checked under check 10. No code was executed and the import-linter contract was not run. P1 — Source-of-truth layer coverage is partial because no source-of-truth layer was declared.

11 findings: 1 violation, 6 needs-review, 4 advisory
format-validation: scripts/check_report_format.py v6 — clean

---

The audit is finished. The report above is exactly the text the format checker passed; a copy is at `/tmp/plaudit/report.md`, and the project was not changed. The service output meets the declared lineage requirement. The one confirmed violation is how the engine computes confidence: it is 1.0 or 0.0 depending only on whether a signal was found.

Since no one was available to answer, I didn't save `plumb-line-audit.md` or start any follow-up skill. When you're back, I can save the report, run `plumb-line-remediate` on the findings, or run `plumb-line-bootstrap` to declare the source-of-truth layer and set up checks for layering and lineage.