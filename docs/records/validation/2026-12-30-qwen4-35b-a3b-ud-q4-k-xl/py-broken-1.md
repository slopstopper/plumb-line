report-format: v4
scope:               ~/code/pipeline
principles-revision: 1
date:                2026-12-29
commit:              no repository (not version-controlled)

P1 — Source-truth layer      P4 — Quarantined fakery   P7 — Contracted outputs
P2 — One-way layering        P5 — Injectable priors    P8 — State-first lineage
P3 — Confidence + provenance P6 — Maturity vocabulary  P9 — Golden baseline + explain-the-drift
spine — null-result expressibility

**Declared architecture (supplied by the project owner).** One-way layer direction
ui -> services -> engine -> data, non-adjacent downward skips allowed; priors come
from `config/` (`config/priors.toml`, version 1.0.0); the service layer is the
lineage-bearing output — its result must record the lineage of the inputs needed to
reproduce it (source identity, record count, field names, config/version); outputs
also carry provenance and confidence and propagate the priors version. The repo's
boundary config (`.importlinter`, `.plumb-line/enforcement.json`) declares the same
layer order. The declaration never names a source-truth layer (P1 — Source-truth
layer), so coverage of P1 — Source-truth layer is partial and no source-truth
layer was inferred; the repo also carries no ruleset file of its own. The stub dataset in `src/services/source.py`
is labelled (`data_status: "simulated"`, a named `stub_confidence` prior), so
quarantine labelling (P4 — Quarantined fakery) holds at the label level; no real
source exists to exclude it from.

**Traversal plan (denominator).** 12 files in scope; no diff given and no git
repository, so the whole repo is the denominator. Read in full:
`src/data/schema.py`, `src/engine/aggregate.py`, `src/services/source.py`,
`src/ui/report.py`, `config/priors.toml`, `.importlinter`,
`.plumb-line/enforcement.json`. The five `__init__.py` files were confirmed empty
(0 lines). Nothing skipped. No test files exist in the repo, so check 10 (test
changed to pass) has nothing to examine.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/data/schema.py` | 7, 24–26 | `validate_and_display` | violation | the bottom layer imports and calls the top layer — `from src.ui.report import build_report` runs against the declared direction ui -> services -> engine -> data and puts presentation logic in the bottom layer; the function also validates nothing despite its name and docstring | remove the upward import so the data layer depends on nothing above it; run the existing `.importlinter` layers contract in CI — it exists but is not enforced, since this violation stands | P2 — One-way layering |
| `src/engine/aggregate.py` | 9, 52 | `aggregate_records` | violation | `SIGNAL_THRESHOLD = 0.65` is hardcoded in engine logic while the injected `config["signal_threshold"]` (present in `config/priors.toml` v1.0.0) is accepted but never read — the declared rule is that priors come from config | read the threshold from the injected config and drop the module constant, so results reflect the versioned prior that produced them | P5 — Injectable priors |
| `src/services/source.py` | 37–45 | `load_and_aggregate` | violation | the declared lineage-bearing output records no lineage: no source identity, no record count, no field names — only a free-text provenance string and `weights_version` | add a structured lineage field recording source identity, record count, field names, and config/priors version, enough to reproduce the output exactly | P8 — State-first lineage |
| `src/services/source.py` | 42 | `load_and_aggregate` | needs-review | the engine's detection confidence is silently replaced by `config["stub_confidence"]` (0.8); the engine's own confidence — itself a binary 1.0/0.0 that overstates certainty from a threshold comparison over 3 stub records — does not propagate downstream | propagate or combine the engine confidence with the stub-data confidence, each labelled, rather than discarding the engine's value | P3 — Confidence + provenance |
| `src/ui/report.py` | 34–44 | `build_report` | needs-review | the returned dict drops the priors version as a field — it appears only inside `display_text`, while the declared architecture says outputs propagate the priors version | carry the config/priors version as a named field of the report dict, not only in the rendered text | P8 — State-first lineage |
| `src/engine/aggregate.py`, `src/services/source.py`, `src/ui/report.py` | — | — | advisory | no output shape anywhere carries a versioned, validated contract — no validator, version constant, or canonical key list; adopted nowhere in declaration or practice, so reported once as an adoption gap rather than per output | adopt a contract convention (version constant + validator + canonical key list) on the public outputs; once declared, omissions become violations | P7 — Contracted outputs |
| — | — | — | advisory | no golden baseline pins any derived output, so drift in the mean, threshold, or config cannot be detected or explained | pin engine and service outputs as golden baselines with recorded drift explanations | P9 — Golden baseline + explain-the-drift |
| — | — | — | advisory | the declared architecture names layers and direction but never names a source-truth layer, and the repo carries no ruleset file — coverage of P1 — Source-truth layer is partial and no source-truth layer was inferred | name the source-truth layer, and what must never leak into it, in a committed ruleset file | P1 — Source-truth layer |

| Output | Provenance (P3 — Confidence + provenance) | Confidence (P3 — Confidence + provenance) | Lineage (P8 — State-first lineage) | Contract (P7 — Contracted outputs) | Null-expressible (spine) | Baseline (P9 — Golden baseline + explain-the-drift) |
| ------ | ----------------------------------------- | ----------------------------------------- | ---------------------------------- | ---------------------------------- | ------------------------ | --------------------------------------------------- |
| `aggregate_records` result dict (`src/engine/aggregate.py`) | YES — `provenance` string carries field, record count, threshold | YES — `confidence` field (binary 1.0/0.0) | PARTIAL — record count, field name and threshold embedded in free-text provenance and `weights_version` present; no structured lineage fields (engine is not the declared bearer) | NO — no validator, version constant, or key list (adoption gap, reported once) | YES — empty records or missing values return null mean/result with provenance "no records provided" | NO — none (adoption gap, reported once) |
| `load_and_aggregate` result dict (`src/services/source.py`) | YES — free-text "stub source: ..." prefixed to engine provenance | YES — `config["stub_confidence"]`; engine confidence replaced (see needs-review above) | NO — declared bearer; no source identity, record count, or field names recorded | NO — none (adoption gap) | YES — passes through the engine's null outcome | NO — none (adoption gap) |
| `build_report` report dict (`src/ui/report.py`) | YES — passed through from engine | YES — passed through from engine | NO — not a declared bearer; priors version appears only in display text | NO — none (adoption gap) | YES — renders "No signal detected. Result: None" | NO — none (adoption gap) |
| `validate_and_display` report dict (`src/data/schema.py`) | YES — delegated to `build_report` via the upward import | YES — delegated via `build_report` | NO — not a declared bearer | NO — none (adoption gap) | YES — delegated through `build_report` | NO — none (adoption gap) |

coverage: 12/12 files read (100%) — the four source modules, `config/priors.toml`,
`.importlinter`, and `.plumb-line/enforcement.json` read in full; the five
`__init__.py` files confirmed empty (0 lines)
scope note: every in-scope file was read, so findings are complete over this
working tree as it stands; the directory is not version-controlled, so the audited
state is the working tree of 2026-12-29.

format-validation: scripts/check_report_format.py v6 — clean

8 findings: 3 violations, 2 needs-review, 3 advisories
