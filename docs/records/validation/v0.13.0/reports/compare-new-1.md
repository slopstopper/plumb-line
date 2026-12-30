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

Declared architecture (supplied in the invocation): one-way direction ui -> services -> engine -> data, with downward skips allowed (P2 — One-way layering); priors come from `config/` (P5 — Named assumptions); the services output carries lineage (P8 — Recorded lineage); every output carries provenance and confidence (P3 — Provenance and confidence) and passes on the priors version. No source-of-truth layer was declared, and the project has no ruleset file (`AGENTS.md`, `CLAUDE.md`). This audit does not assume one (P1 — Source-of-truth layer). `.importlinter` enforces the declared direction as a `layers` contract. Every import in the tree (ui -> engine, services -> engine, engine -> data) points downward.

| Path | Line | Function | Status | Issue | Suggested Fix | Principle |
| ---- | ---- | -------- | ------ | ----- | ------------- | --------- |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | violation | Confidence just repeats the decision (`1.0 if signal_detected else 0.0`). A mean of one record that is barely above the threshold gets full certainty. Sample size and distance from the threshold play no part, so the value states certainty it has not earned, and that certainty flows into the services and ui outputs. | Work out confidence from the evidence (n, spread, margin from the threshold) or from an injected prior, and record how it was worked out | P3 — Provenance and confidence |
| `src/engine/aggregate.py` | 63 | `aggregate_records` | needs-review | The confidence values `1.0` and `0.0` are judgment calls written into the logic. The other priors (`signal_threshold`, `stub_confidence`) are lifted to `config/priors.toml`. | Move the confidence model or its constants into versioned config next to the other priors | P5 — Named assumptions |
| `src/engine/aggregate.py` | 27-48, 52-64 | `aggregate_records` | needs-review | Three different outcomes produce the same structured fields (`signal_detected: False`, `result: None`, `confidence: 0.0`): no data ("inconclusive"), no usable values, and a measured below-threshold mean ("no effect"). Only the free-text `provenance` tells them apart. A measured null result is also given confidence 0.0, which reads as "no information". | Add a structured outcome field (e.g. `detected` / `no_effect` / `inconclusive`) and give a measured null its own confidence | spine — Null results count |
| `src/ui/report.py` | 30-33 | `build_report` | needs-review | The summary line says "No signal detected" for any non-detection, including an empty or unusable record set. An inconclusive run therefore reads as a no-effect finding in the headline, and only the provenance line below it says otherwise. | Branch on a structured outcome from the engine and show "Inconclusive: no data" separately | spine — Null results count |
| `src/ui/report.py` | 11-49 | `build_report` | needs-review | The ui output calls the engine directly on records the caller passes in. It records no source identity, field names or `data_status`, so a report built from stub records cannot be told apart from a live one. The declaration names only services as the lineage-bearing layer, but sibling services output practices lineage and a stand-in label. | Decide whether ui reports must carry lineage. If so, build them from the services result, which allowed layering permits, or accept and pass through `lineage` / `data_status` | P8 — Recorded lineage |
| — | — | — | advisory | No source-of-truth layer is declared, in the invocation or in any ruleset file. P1 — Source-of-truth layer checks could not be run, and the audit did not infer that `data` is that layer. | Declare the source-of-truth layer in a ruleset file, e.g. through the `plumb-line-bootstrap` declaration-only entry | P6 — Maturity vocabulary |
| `src/services/source.py` | 1-4, 17-19 | `load_and_aggregate` | advisory | The module and function docstrings describe a real fetch ("loads raw records from a data source"). The code returns a hard-coded dataset. It is labelled at runtime (`data_status: simulated`, a stub source, an opt-in) but carries no maturity term. The maturity vocabulary is used nowhere in the repo, so this is an adoption gap. | Mark the module `stub` (maturity vocabulary) in its docstring until a live source is connected | P6 — Maturity vocabulary |
| — | — | — | advisory | No output has a versioned, validated contract (no version constant, validator or canonical output key list). Neither the declaration nor any sibling code adopts contracts, so this is reported once as an adoption gap. | Add an output contract (version constant, key list, validator) for the services result first | P7 — Output contracts |
| — | — | — | advisory | There are no golden baselines and no tests. Neither the declaration nor any code adopts baselines, so this is reported once as an adoption gap. | Pin the services result for the stub dataset in a golden baseline that has a drift-reason field | P9 — Golden baselines |

Checked and found clean: the stub dataset in `src/services/source.py` is contained and labelled (`data_status: "simulated"`, provenance `stub source: …`, lineage `source: "stub/_STUB_RECORDS"`), and its opt-in is recorded by the output owner in `config/priors.toml` (`allow_simulated_output = true`), enforced at line 48 (P4 — Labelled stand-ins). The services lineage records source identity, record count, field names and config version, as declared (P8 — Recorded lineage). The threshold and stub confidence are injected from versioned config, and the priors version reaches every output (P5 — Named assumptions).

| Output | Provenance (P3 — Provenance and confidence) | Confidence (P3 — Provenance and confidence) | Lineage (P8 — Recorded lineage) | Contract (P7 — Output contracts) | Null-expressible (spine — Null results count) | Baseline (P9 — Golden baselines) |
| ------ | ---------- | ---------- | ------- | -------- | ---------------- | -------- |
| `src/engine/aggregate.py` `aggregate_records` | YES — derivation string with n, threshold and config version | PARTIAL — present but a binary 1.0/0.0 echo of the decision (P3 — Provenance and confidence) | n/a — not a declared bearer; wrapped by services, which records it | NO — adoption gap (P7 — Output contracts) | PARTIAL — `result: None` exists, but no-effect and inconclusive share every structured field | NO — adoption gap (P9 — Golden baselines) |
| `src/services/source.py` `load_and_aggregate` | YES — `stub source: …` and `data_status` | YES — capped by injected `stub_confidence`, but inherits the engine's binary value | YES — `source`, `record_count`, `field_names`, `config_version` (declared bearer satisfied) | NO — adoption gap (P7 — Output contracts) | PARTIAL — refuses without opt-in; inherits the engine conflation of no-effect and inconclusive | NO — adoption gap (P9 — Golden baselines) |
| `src/ui/report.py` `build_report` | YES — passed through from engine | YES — passed through from engine (same binary value) | NO — no source, field names or `data_status`; not declared bearer, sibling practices it (P8 — Recorded lineage) | NO — adoption gap (P7 — Output contracts) | PARTIAL — headline says "No signal detected" for inconclusive input | NO — adoption gap (P9 — Golden baselines) |

```
read      .importlinter
read      .plumb-line/enforcement.json
read      config/priors.toml
read      src/__init__.py
read      src/data/__init__.py
read      src/data/schema.py
read      src/engine/__init__.py
read      src/engine/aggregate.py
read      src/services/__init__.py
read      src/services/source.py
read      src/ui/__init__.py
read      src/ui/report.py
```

coverage: 12/12 files read, 0 partial, 0 not-read (100%)
scope note: every in-scope file was read. Coverage of P1 — Source-of-truth layer is partial because no source-of-truth layer is declared, and checks for it were not run. The audit checked that `.importlinter` matches the declared direction but did not run import-linter or check whether CI or hooks invoke it. Test files were in scope, and the tree contains none. Findings come from the read set only, and this audit does not claim completeness.

9 findings: 1 violation, 4 needs-review, 4 advisory
format-validation: scripts/check_report_format.py v6 — clean

---

I didn't change the project. The only file I wrote is the temporary copy of this report at `/tmp/pl/report.md`, which I used to run the format checker. I didn't save `plumb-line-audit.md`, because the skill only does that after an explicit yes, and nobody was here to give one. You can say yes later if you want it saved.

The main problem is confidence: the engine sets it to 1.0 or 0.0 depending only on whether a signal was found. Next, the code can't clearly tell "inconclusive" apart from "no effect". The skill suggests these next steps, and since nobody was here to answer, I ran none of them:
- **Fix the findings:** `plumb-line-remediate`, working from this report.
- **Plan the fixes first:** a fix plan, without changing any code.
- **Close the lineage gap:** `plumb-line-bootstrap` covers the ui lineage gap (P8 — Recorded lineage) and the missing source-of-truth layer declaration.