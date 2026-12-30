report-format: v4
scope:               repository (~/code/pipeline)
principles-revision: 1
date:                2026-12-29
commit:              no repository (not version-controlled)

Declared architecture (supplied by the builder in the invocation): one-way layer
direction ui -> services -> engine -> data, non-adjacent downward skips allowed;
priors come from config/; the service layer is the lineage-bearing output (its
result must record source identity, record count, field names, and
config/version); outputs carry provenance and confidence and propagate the
priors version. The declaration names the layer direction but never names a
source-truth layer; none was inferred (see findings).

```
P1 — Source-truth layer      P2 — One-way layering     P5 — Injectable priors
P7 — Contracted outputs      P8 — State-first lineage  P9 — Golden baseline + explain-the-drift
spine — null-result expressibility
```

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 34, 47, 64 | `aggregate_records` | violation | confidence is hardcoded to 1.0 when a signal is detected and 0.0 otherwise — a judgment prior buried in logic; 1.0 asserts certainty the engine cannot support (it does not know source quality), and 0.0 on the null paths conflates "no signal" with "no certainty"; `config/priors.toml` already versioned a confidence prior (`stub_confidence`), so the config practice exists | lift the confidence policy into `config/priors.toml` with a versioned default, or derive confidence from measurement quality rather than the detection outcome | P5 — Injectable priors |
| `src/services/source.py` | 48 | `load_and_aggregate` | needs-review | lineage `field_names` is sampled from `records[0]` only; with heterogeneous records the recorded lineage understates the input fields, so the reproduction claim is inaccurate beyond today's homogeneous stub | derive `field_names` as the union of keys across all records | P8 — State-first lineage |
| `config/priors.toml` | — | — | advisory | the declaration says priors come from `config/`, but no module loads this file and no composition root or entry point exists to inject it; the declared config path is unwired and nothing in the repo calls the pipeline | add a narrow config loader / composition root that reads `config/priors.toml` and injects it into the pipeline | P5 — Injectable priors |
| `.importlinter` | — | — | advisory | the layering contract is declared and `.plumb-line/enforcement.json` points at it, but no in-repo runner (CI, git hook, or test config) executes import-linter, so boundary enforcement is not verifiable from this repo | wire import-linter into CI or a pre-commit hook so a boundary violation fails the build | P2 — One-way layering |
| `src/` | — | — | advisory | all three output shapes honour the declared provenance/confidence/weights_version convention, but no output shape carries a validator, an output-shape version constant, or an enforced canonical key list | add a version constant, canonical key list, and validator per public output shape | P7 — Contracted outputs |
| `src/` | — | — | advisory | no golden baseline pins any derived output, so a threshold or config change would drift every result silently with nothing forcing an explanation | pin aggregate and report outputs as golden baselines with an explain-the-drift step | P9 — Golden baseline + explain-the-drift |
| `src/data/schema.py` | — | — | advisory | the declaration names layer direction but never names the source-truth layer; the bottom layer holds only schema constants, and the only records in the repo are stubs inside services, so nothing declares where ground truth lives | name the source-truth layer in the architecture declaration rather than leaving it implicit | P1 — Source-truth layer |

| Output | Provenance | Confidence | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ---------- | ---------- | ---------------------------------- | ---------------------------------- | ---------------- | --------------------------------------------------- |
| `aggregate_records` (`src/engine/aggregate.py`) | YES — provenance string on every path, including both null paths | YES — float travels downstream; the value itself is a hardcoded judgment (see findings) | NO — not declared for this layer; the declared lineage bearer is services | NO — declared key convention only; no validator or version constant | YES — `mean`/`result` are None and `signal_detected` is False on the null paths (spine) | NO — adopted nowhere; reported once as an advisory adoption gap |
| `load_and_aggregate` (`src/services/source.py`) | YES — engine provenance prefixed "stub source: …" | YES — engine confidence capped by injected `stub_confidence`; `data_status: simulated` labels the data | YES — source, record_count, field_names, config_version all recorded (field_names sampled from the first record only — see findings) | NO — same gap as siblings: no validator or version constant | YES — engine's null result passes through with `result` None (spine) | NO — adopted nowhere; reported once as an advisory adoption gap |
| `build_report` (`src/ui/report.py`) | YES — passed through from the engine | YES — passed through from the engine, though this layer shows the raw engine confidence with no data-status label | NO — not declared for this layer; the declared lineage bearer is services | NO — same gap as siblings: no validator or version constant | YES — renders "No signal detected. Result: None" (spine) | NO — adopted nowhere; reported once as an advisory adoption gap |

Coverage map — all 12 in-scope files, every one `read`:

- `read`: `.importlinter`
- `read`: `.plumb-line/enforcement.json`
- `read`: `config/priors.toml`
- `read`: `src/__init__.py`
- `read`: `src/data/__init__.py`
- `read`: `src/data/schema.py`
- `read`: `src/engine/__init__.py`
- `read`: `src/engine/aggregate.py`
- `read`: `src/services/__init__.py`
- `read`: `src/services/source.py`
- `read`: `src/ui/__init__.py`
- `read`: `src/ui/report.py`

coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: no diff was given, so the repo tree is the denominator; all in-scope
files were read, and the repo contains no test files, so check 10 (test changed
to pass) had no subject. Coverage of P1 — Source-truth layer is partial: the
declaration supplies layer direction but never names a source-truth layer, and
none was inferred. Coverage of P2 — One-way layering is complete as declaration
and import-direction reading, but enforcement by a runner is unverifiable from
the repo. Findings are drawn from the read set only; a file with no finding is
not thereby a clean file, and this audit does not claim completeness beyond the
files listed above.

format-validation: scripts/check_report_format.py v6 — clean

7 findings: 1 violation, 1 needs-review, 5 advisory.
