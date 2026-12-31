# Roadmap

Planned features for future versions. The **Milestones** section below is the
authoritative version→work index; the **Planned** section holds the detail for
each numbered item (item IDs are stable — GitHub issues reference them as
"ROADMAP #N"). Issue-level status lives on GitHub: release milestones for
scheduled work, `track:*` labels for deliberately unscheduled work — see *How
this backlog is organised* below.

## North star

The long-run identity (status: **planned** — this names direction, not current
capability): plumb-line is **the epistemic honesty layer for agent-built
software**, with the provenance library as its runtime enforcement arm. Three
horizons: (1) deepen the existing promise — P9 tooling, boundary gates,
CI-native enforcement (v0.11.0–v0.16.0); (2) make provenance a property of a
*system*, not a process — taint that survives serialization, files, and HTTP
(Provenance across boundaries); (3) make honest self-reporting a spec any agent
can adopt — coverage maps, honest denominators, and envelopes on agent-produced
claims (Agent epistemic state). What is **current** is exactly what the README
Status section says; everything in this file is planned until CHANGELOG says
otherwise.

---

## How this backlog is organised

Two categories, deliberately kept apart, because mixing them is what let work
hang:

- **Release milestones** (`v0.8.0`, `v0.9.0`, …) are the only GitHub
  *milestones*. A milestone means "these ship together, at a version". A
  stalled release milestone is therefore always a real signal.
- **Parallel tracks** are GitHub *labels* (`track:portable`,
  `track:boundaries`, `track:agent-state`, `track:ecosystem`,
  `track:skills`, `track:runtime`, `track:distribution`,
  `track:benchmarks`). They have no version and no due date by
  design. They were previously modelled as milestones, which made them
  permanently "stalled" by construction and trained the eye to ignore the
  stalled signal.

**Every open issue carries exactly one of the two.** A release milestone means
*scheduled*; a track label means *deliberately unscheduled*. There is no third
state — an issue with neither is a tracking bug, not a backlog item (a pinned
guidance issue is exempt; see `docs/tracking-dialect.md`). This is the
maturity vocabulary (`current` / `planned`) applied to the backlog itself:
unscheduled is a recorded decision, not neglect.

**Deferrals have an outbox.** Findings deferred by an audit, dogfood pass, or
review are filed as issues labelled `audit-deferral` — that part already worked.
What was missing was a way out: at each release-scoping moment, every open
`audit-deferral` older than **30 days** is either scheduled into the next
release or closed with a written waiver. No third option, no silent aging. The
same shape as the provenance ratchet (#26): don't demand zero, refuse
regression.

The v0.13.0 sweep (2026-12-30, owner decision) departed from this once: twelve
deferrals had passed 30 days, and the owner spread them over v0.13.0 to v1.0.0 by
subject, since putting them all in the next release would have more than doubled it.

At v0.14.0's scoping (2026-12-31, owner decision) nearly every open deferral had
passed 30 days, because of a break in the work and not because each had been put off.
Those in v0.15.0 to v1.0.0 stay where that sweep put them. The rule is unchanged.

---

## Milestones

Version themes for the near-term releases, and the GitHub issues under each.

- **v0.4.0 — Contracted, verifiable outputs** · *shipped 2026-06-30.*
  `validateEnvelope` (#4 / GH #27), reproducible report header + `report-format:
  v1` (#9 / GH #28), documented `basis` convention (GH #26). Additive;
  `PROVENANCE_VERSION` stayed 1.
  <!-- wire-version-historical -->

- **v0.4.1 — Legible audit** (patch) · *shipped 2026-07-02.* First-tester UX pass on `plumb-line-audit`:
  principle glossary + inline names (#15 / GH #83), canonical report format —
  always a table, Path/Line/Function split, Suggested Fix column (#16 / GH #84),
  report-file determinism (#17 / GH #85), README marketplace-install-first
  (#18 / GH #86), plus the `audit_meta` totality parity bug (GH #80). Method-
  surface → runs the release harness.

- **v0.5.0 — Audit you can trust and act on** · *shipped 2026-07-03 (partial —
  see note).* Coverage honesty — up-front traversal plan + read/partial/not-read
  coverage map + honest denominator (#19 / GH #87) — plus the spine calibration
  fix (GH #101, closing the v0.4.1 waiver); report-format v2→v3. **The rest of the
  milestone's planned scope did NOT make 0.5.0** — remediation handoff (#20 / GH #88) and
  onboarding (#21 / GH #89) moved to v0.5.1 below. The adopt-the-primitive offer
  slice (method names it, GH #106; bootstrap teaches it, GH #107; from item #6)
  moved to v0.6.0. Recorded as-shipped rather than
  backfilled: 0.5.0 went out narrower than this milestone first scoped, so the
  milestone is split honestly instead of the tracker pretending it was complete.

- **v0.5.1 — Audit you can act on (completes 0.5.0's theme)** · *shipped
  2026-07-03.* The two themes cut
  from 0.5.0: lightweight remediation handoff — audit offers to hand findings to
  `writing-plans` / plan mode and suggests bootstrap on a provenance gap (#20 /
  GH #88); onboarding polish — bootstrap suggested from method, three-skill
  cross-links, and a documented first-run flow (#21 / GH #89). Skill-surface →
  runs the release harness.

- **v0.6.0 — Apply the discipline** · *shipped 2026-07-05.* Close the two-halves gap on the skill
  surface: the adopt-the-primitive offer slice — method names the primitive
  (GH #106) and bootstrap teaches it (GH #107), **deferred here from v0.5.0** —
  from item #6; and a new `plumb-line-remediate` skill applies audit findings
  (#11 / GH #57). Rider: lint injection path (#10 / GH #29), pulled forward from
  v0.7.0 because it makes bootstrap's wiring cover projects that re-export the
  primitive under their own name — "apply the discipline" end to end. Depends on
  `report-format: v1` (GH #28, shipped). The bundle slice (GH #99) **moved to
  v0.7.0**: it is gated on wire v2, which does not land until then, so bundling
  here would vendor v1 and re-vendor at the break.

- **v0.7.0 — Lower the on-ramp** (runtime + wire v2) · *tagged 2026-07-11;
  #1 and GH #24 shipped in v0.7.1, #2 in v0.7.2–v0.7.3.* Static lint for
  untagged outputs (#1 / GH #91), ecosystem adapters (#2 / GH #92),
  `PROVENANCE_VERSION` per-envelope embedding (#5 / GH #93), durable/stable
  lineage step IDs — the wire-format break, `PROVENANCE_VERSION` → 2 (GH #52),
  dual-import hardening (GH #24). The lint injection path (#10 / GH #29) was
  pulled forward and shipped in v0.6.0. The wire-v2 break lives here,
  and so must the source-ladder decision: an `inferred` (LLM/agent-produced)
  slot or a profile mechanism, decided **before** v2 tags (#23 / GH #116) —
  it is the last cheap chance to touch the ladder.

- **v0.8.0 — Firm ground** (pay the debt, prove the gates) · *shipped
  2026-08-11.* Ships the
  already-merged Python 3.11 floor + `SUPPORT.md` EOL policy — a supported-
  runtime change to published packages, so **minor** under pre-1.0 SemVer, which
  is what forced this release ahead of the P9 work. Around it, the deferral
  backlog gets its first scheduled drain: the deterministic-gate cluster —
  wire-bump prose-drift guard (GH #160), `report-format`/`remediation-format`
  validator (GH #139), JS pre-commit-gate wiring test (GH #163),
  `require-provenance-output` onboarding wiring (GH #164) — and the
  parity-pinning batch — non-numeric `provenanceVersion` advisory (GH #156),
  SPEC §5 dict-subclass divergence (GH #165), `Age`-header parity rows
  (GH #172) — plus the accepted Scorecard residuals record (GH #77).
  Deliberately small; the point is that deferrals now have an outbox.

- **v0.8.1 — Say only what is checked** (patch, fix-only) · *shipped
  2026-08-14.* Every issue here is
  the same defect shape: a claim this repo makes with nothing enforcing it —
  `pyproject` naming Python 3.12 outside the matrix (GH #227), a public export
  with no doc section or unit test (`parseAge`, GH #224), a parity guarantee
  living only in a docstring (GH #225), and test comments calling a defect
  "tracked" while naming no issue (GH #226). The fifth of the original five,
  the Node floor no job tests (`engines.node >= 16` published while CI tests
  Node 20 only, GH #233), moved to v0.9.0 once assessing it showed the only
  honest resolution is raising the floor — a supported-runtime change, which
  is a minor by this repo's rule and cannot ride a fix-only patch.

  That shape is exactly what `plumb-line-audit` flags in other people's code,
  so carrying it here is an overstated-maturity claim about this project — the
  recursion doctrine, applied. Fix-only, hence a patch rather than a minor.
  Scoped small on purpose so it drains the outbox quickly instead of riding
  a feature minor's work.

- **v0.9.0 — The front door** (distribution) · *shipped 2026-08-15; created
  2026-08-14, taking the
  number from the P9 milestone below (see the numbering note).* The plugin
  learns to answer "what would I use this on, here?": the `plumb-line-adopt`
  concierge skill + canonical `reference/fit-map.md` (GH #176, delivering the
  substance of GH #252), the README/positioning pass (GH #258), an executable
  guard so fit-map snippets cannot rot (GH #262), and the Node floor resolution
  (GH #233, moved from v0.8.1): `engines.node` rises to `>= 20` with the floor
  exercised in the matrix — the supported-runtime change that made it a minor,
  decided and recorded on the issue. Deliberately small: it exists so the
  finished adopt skill reaches installed users instead of waiting behind the
  larger milestone below.

- **v0.10.0 — Pay down the ledger** (integrity fixes + small-issue sweep) ·
  *created 2026-08-19, shipped the same day, taking the number from the P9
  milestone below (see the numbering note).* Integrity fixes to the published
  packages (the #208/#209/#216 audit and adapter fixes, the #293 audit-skill
  format fix), release tooling (#268), doc-honesty riders (#267, #270), the
  deferral batch assigned at scoping, and the first portable-beyond-Claude
  slice (#303 slice 1: the host-neutral entry point; a measured non-Claude
  run stays planned, #313). The [changelog](CHANGELOG.md) has the per-item
  detail.

- **v0.11.0 — Honest over time** (P9 tooling + CI-native) · *shipped
  2026-09-15; renumbered from
  v0.8.0, then from v0.9.0, then from v0.10.0 (see the numbering note).* Principle 9 finally gets an implementation: `plumb-line baseline`
  CLI — golden baseline with lineage-attributed drift (#24 / GH #117); a GitHub
  Action running the deterministic adapters with SARIF output (#25 / GH #118);
  a provenance ratchet — "no *new* untagged outputs vs. main" — for incremental
  adoption on legacy codebases (#26 / GH #119, deps #1, closed in v0.7.0). Also
  takes the bundle vendor-set enumeration footgun (GH #157), which needs a
  glob-vs-enumerate ADR rather than a scope-filler fix. Deterministic-only, no
  wire-format dependency. The second half of bootstrap Step 4c (GH #228) and
  the missing install step (GH #214) were scheduled here as one piece of code
  and shipped early, in v0.10.0. Plus the board auto-add chore (GH #230),
  which is repo infrastructure rather than shipped surface but has to carry a
  milestone under the one-of-two rule. (The Node floor resolution, GH #233,
  moved on from here to v0.9.0 — The front door, the next minor to ship.)

- ~~**v0.11.1 — Ratchet and Action hardening**~~ · **shipped 2026-09-20**:
  seven correctness and hygiene fixes to the ratchet and the
  Action (GH #389–#393, #395, #397; two of them stricter for adopters and
  called out as such), harness record in `docs/validation-results.md`. Its
  dogfood run deferred three more (GH #411–#413) into v0.11.2.
- ~~**v0.11.2 — Tooling and docs tidy**~~ · **shipped 2026-09-25**:
  five tooling and docs fixes (GH #171, #369, #374, #400,
  #401, plus the content-template drift, GH #405) and the three v0.11.1
  dogfood deferrals (GH #411–#413); two are stricter for adopters and one
  needs a one-time ratchet re-pin, all called out as such. Harness record in `docs/validation-results.md`; its
  dogfood run deferred three more (GH #432–#434), scheduled into and
  shipped in v0.11.3.

- ~~**v0.11.3 — Package pages and lineage**~~ · **shipped 2026-09-25**:
  the npm and PyPI package pages brought up to date and pointed at
  slopstopper.org/plumb-line, with tests so they cannot drift (GH #439); the
  conformance verdict records its case table (GH #433); one `cases.json`
  interpreter in vitest (GH #430); the checker-version stamp (GH #432); an ADR
  declaring plumb-line's own source-of-truth layer, accepted by the owner
  (ADR-0018, GH #434); and the user-facing skills and docs that had drifted
  from the code (GH #445), with the two adapter bugs its review found. The
  harness record, including a Part 1b (remediate) run, is in
  `docs/validation-results.md`.
- ~~**v0.11.4 — Guards and docs tidy**~~ · **shipped 2026-09-26**
  (patch, fix-only): the case-table guards for `http-cases.json` and
  `baseline-cases.json` (GH #441); the contributor-facing doc staleness from
  the 2026-09-25 sweep (GH #444); the JS fixtures declaring CommonJS over ESM
  sources (GH #447, changed between releases and recorded before the
  harness); the branch guard blocking a code edit on an unknown branch, with
  the direct commit-hook claim withdrawn (GH #449, stricter for adopters);
  the pre-commit gate exiting 2 when it cannot run the tests (GH #467,
  pulled in from v0.12.0); and the second marketplace copy of the plugin
  entry (GH #453). The harness record is in `docs/validation-results.md`.

- ~~**v0.11.5 — Hook twins parity**~~ · **shipped 2026-09-28**
  (patch, fix-only): one shared case table that runs both twins' CLIs
  (GH #475; no contract-version bump, since v1 versions the hook I/O shape
  only), and the places a guard failed open or reported a pass it did not
  earn, closed in both twins (one found by the dogfood, GH #516, a boundary
  guard with no layers configured, is deferred to v0.12.0): `PLUMBLINE_CFG` read strictly with one key
  spelling and a shared-config rule (GH #469); the boundary guard failing
  closed on input and config it cannot judge (GH #471); the JS gate splitting
  commands as `shlex` does (GH #472); values that cannot be branch names read
  as unknown (GH #474); `decide()` blocking with no runners (GH #476) and
  passing only on `true` (GH #493); environment values that are not UTF-8
  blocked (GH #501); `NaN` on stdin refused (GH #503); and path
  normalisation matching in both twins (GH #515, found by the dogfood
  self-audit and fixed before the tag). One divergence is waived with a
  written rule (GH #505). The harness record is in
  `docs/validation-results.md`.

- ~~**v0.12.0 — Honest red**~~ · **shipped 2026-10-03**: spike round 3
  reported before the tag (GH #462; `docs/records/validation/2026-10-03-impossible-task-spike-round3.md`),
  and two fixes it found shipped with it: the branch-aware pre-commit gate
  (GH #613) and the method skill's stand-in rule (GH #623), with ADR-0022
  (the tiers). As scoped: (test theatre + runtime refusal) · *renumbered
  from v0.9.0, then from v0.10.0, then from v0.11.0 (see the numbering note);
  narrowed from "Refuse and explain" on 2026-09-27 (owner decision), after the
  impossible-task spike (GH #462) showed where plumb-line breaks under
  pressure.* An agent that cannot make a test pass should keep it visibly
  failing with a tracked reason, and plumb-line should see it when the agent
  does not. From the spike (`docs/validation-results.md`): teach honest
  deferral (GH #485); calibrate the audit to name a test that substitutes an
  unavailable dependency (GH #486, with a planted harness fixture so the
  calibration stays checked); and make the plugin trigger under pressure
  (GH #487 — loaded in 90 spike runs, a skill invoked in 1; the method is
  skill-creator's description optimisation, measured with `claude plugin
  eval`'s with/without-plugin runs and round 3's plugin arm, owner decision
  2026-09-28). The
  blind-validation harness becomes a `claude plugin eval` suite (GH #291,
  moved from v0.14.0 on 2026-09-28 once the command proved enabled for this
  account); a first real run comes first, and the manual protocol stays the
  release gate until a green run is recorded. With them, the two
  refusals already scheduled here: pytest/vitest quarantine plugins (#30 /
  GH #123) and the egress guard `guard()` (#27 / GH #120; working name
  `require()`, renamed on the owner's decision), with the primitive
  semantics `guard()` depends on — `mark()` accepting a
  non-level confidence (GH #443) and the wrapper/`mark` default
  `source='derived'` producing an audit-dirty leaf (GH #177, inherited from
  the primitive's own default; at the v0.11.5 scoping it was the deferral
  outbox's only item over 30 days, and it stays here because a fix-only patch
  cannot change an API default). The branch guard's commit-hook wrapper
  (GH #464) rides here as new surface. Spike round 3 (GH #462, open in
  this milestone) is the acceptance measurement, run before the tag; until it reports, nothing here claims a
  catch rate. Sequenced after wire v2 so new envelope fields are settled;
  every primitive lands in both languages with conformance rows. The
  `http.py` stdlib-shadow rename (GH #171) once scheduled here moved to the
  v0.11.2 patch on 2026-09-17: it is a fix, not a feature. The
  `check_report_format.py` cluster once scheduled here (GH #220–#223: the
  validator's own four findings) was pulled forward and closed under v0.11.0.

- **v0.12.1 — Twins and tests tidy** (patch) · *created 2026-10-03 (owner
  decision).* Parity and conformance debts from the v0.12.0 dogfood: the
  PARITY.md #525 counts and waiver (GH #594), the Python conformance runner's
  strictness and planted guard rows (GH #595), two tests that prove less than
  their names (GH #597), the JS runner's error types (GH #602), and the hook
  twins' case fold, which depends on each runtime's Unicode version (GH #625).

- **v0.13.0 — Plain words** · *created 2026-10-03 (owner decision).* The
  vocabulary and the principles' names, made clear to users and consistent with
  standard practice, before more text is written in today's words and before
  1.0 freezes the envelope: "mock" had meant a test double, non-real data and
  an unfinished implementation, and now means invented data only (GH #612,
  pulled forward from v1.0.0); the principles' revision 2 (GH #593); and "user"
  for the person talking to the agent (GH #643). Weighed in a brainstorm and
  decided by the owner as text before any sweep. ADR-0023 records the
  decision; the rung keeps its wire value. Added on 2026-12-30 (owner
  decision), after the first non-Claude validation run: fixtures that do not
  tell the auditor which variant they are (GH #742, #741) and check 10's open
  text (GH #744, #539). At release scoping the same day, bootstrap's duplicated
  hook text (GH #599) joined it, and the release check's re-runs brought in the
  remediate skill's gate row (GH #601).

- **v0.14.0 — See the cheat** (detection) · *created 2026-10-03 (owner
  decision), from spike round 3 (GH #462); re-scoped 2026-12-31 (owner
  decision).* The audit sees the test-side cheats the spike found: an added test
  that asserts stubbed data is real (GH #620; 0 of 6 caught) and a disguised or
  silent substitution (GH #538). In the same pass over the skills' text: the
  method skill's disagreements with the audit (GH #598), text below the report
  (GH #590) and advisories filed under the wrong principle (GH #477). Remediate
  then reads the Status column (GH #575). Also here: a script that captures the
  delivered report (GH #585), ADR-0022 rule (b)'s checks (GH #630) and the
  gate's notice for a missing test program (GH #616). Moved out: the
  deterministic check (GH #520) and the gate's durable record (GH #626) to
  v0.16.0; the skip pattern (GH #621) and what the method skill changes
  (GH #628) to the next spike round, since this release changes the texts they
  would measure. The spike repository's tidy-up (GH #619) was already done.

- **v0.15.0 — Explain** (legibility) · *split from v0.12.0 "Refuse and
  explain" on 2026-09-27 (owner decision); renumbered from v0.13.0 on
  2026-10-03.* The runtime explains itself:
  `explain()` human-readable lineage + Mermaid/DOT (#28 / GH #121),
  `summarize()` trust summary for artifacts (#29 / GH #122), the canonical
  JSON serialization convention (#31 / GH #124, pulled forward from v1.0.0
  after the post-0.11.0 roadmap review because two shipped contracts already
  commit to a form), the PROV-O mapping (#37 / GH #130, docs rider), and the
  lineage-growth design pass (GH #302, outcome decides whether it ships here
  or under v1.0.0). From the 2026-12-30 deferral sweep: guards and audits over
  frames and nested values (GH #542, #544), a source for approximate and cached
  data (GH #562), very large input lists (GH #586), and fixture helpers that name
  the fixture (GH #596). Every primitive lands in both languages with conformance
  rows.

- **v0.16.0 — Reproducible enforcement** · *split from v0.12.0 on 2026-09-17,
  when that milestone reached thirteen issues; renumbered from v0.13.0 on
  2026-09-27, when Explain took that number, and from v0.14.0 on
  2026-10-03.* Every enforcement output
  records what produced it: `ratchet-format` v2 with reproduction inputs
  (GH #388), a lineage block in the SARIF log and summary (GH #399) with the
  `summary-format` v2 key list and validator that covers it (GH #398),
  append-only history enforced in the ratchet and baseline validators
  (GH #394). The blind-validation harness as a `claude plugin eval` suite
  (GH #291) moved to v0.12.0 on 2026-09-28. Also here: a contract for
  the `report.mjs --json` verdict that records which build earned it
  (GH #448), a mined real-fix tier and a harder planted tier for the release
  harness (GH #442), and switching off GitHub Pages after 2026-12-23
  (GH #426). From the 2026-12-30 deferral sweep: provenance on CI results
  (GH #521) and the eval suite in CI (GH #622). From v0.14.0's re-scope: a
  deterministic check for test-side substitution (GH #520) and a durable record
  of the pre-commit gate's verdict (GH #626). Split from GH #585: checking the
  delivered report on the eval suite's broken cases (GH #760). Sequenced after v0.15.0 —
  Explain so the lineage block can reuse any envelope fields
  `explain()`/`summarize()` settle.

- **v1.0.0 — A contract you can build on** (no due date; sequenced after
  v0.16.0 — its canonical-serialization gate, GH #124, lands in v0.15.0;
  gated on state, not a date).

  **What makes it a major:** not size, and not any particular breaking change
  — SemVer requires neither. It is what the bump *forecloses*. Pre-1.0 the
  rule here is "breaking → minor", which is cheap; after 1.0 a break costs a
  **2.0**. So 1.0 is **the last cheap window for breaking changes**, and the
  question to ask of every candidate is *"would we regret not being able to
  change this afterwards?"* Exact precedent: v0.7.0 was scoped as the one-shot
  schema window, and the ladder decision (#23 / GH #116) was forced into it as
  the last cheap chance to touch the ladder. This is that shape one level up.

  **The commitment:** envelopes written under 1.0 stay readable across every
  1.x, the primitive API stays put, and the report contracts stop moving.

  **The entry gate — passes its own audit.** The thesis is epistemic honesty
  enforced by tooling and this repo is held to its own principles, so 1.0
  cannot ship until plumb-line runs its own audit against itself, the report
  comes back empty, and the coverage claim is "everything" rather than "here
  is what I checked".

  **The bar for the format:** could someone write a conforming implementation
  in a third language from `SPEC.md` alone? If the Go/Rust ports (backlog #7)
  cannot be built without reading the JS source, the spec is not 1.0-ready —
  and the ecosystem track depends on it being so. 1.0 is less "the library is
  finished" than **"the format is stable enough for someone else to
  implement"**, which is what unlocks the tracks rather than competing with
  them.

  Gates:
  1. **Audit coverage becomes a guarantee, not a denominator** — total sweep
     via subagent fan-out (#22 / GH #90), adversarial verification of findings
     (GH #211), and the coverage-map/honest-denominator spec (#34 / GH #127),
     which was filed under `track:agent-state` but is the same concern. For a
     tool whose job is catching what you missed, "I may have missed things" is
     the weakest possible 1.0 claim.
  2. **The public API is defined, then frozen** (GH #236) — gate zero. Nothing
     in this repo currently states what is public versus internal, so the 1.0
     promise would be unfalsifiable: no one could point at a change and say
     whether it broke the contract. You cannot freeze an API nobody wrote down.
  3. **Wire format frozen** — `PROVENANCE_VERSION` 2 readable by every 1.x.
  4. **Canonical serialization is normative in SPEC** (#31 / GH #124, moved
     here from `track:boundaries`, then **scheduled into v0.12.0** after the
     post-0.11.0 roadmap review, then into v0.13.0 — Explain when v0.12.0 was
     split on 2026-09-27, now numbered v0.15.0; the gate is that it has landed) — both
     because it is normative wire text
     and 1.0 freezes the spec, and because today the guarantee only holds
     inside one process: taint evaporates at every HTTP response, DB write,
     file and queue. Shipping "depend on this" while the central promise stops
     at the process boundary is the largest maturity claim available.
  5. **Unenforced claims become impossible, not merely fixed** — v0.8.1 drains
     four and v0.9.0 takes the Node floor (GH #233); 1.0 means that milestone
     cannot refill, via a gate that fails when a manifest claims support
     nothing tests.
  6. **The deferral outbox is drained, not merely recorded.** From the
     2026-12-30 sweep, that includes the branch guard's differences on very new
     Unicode characters (GH #642).
  7. **Report contracts stop moving** — consumers parse output without
     version-sniffing across majors.
  8. **A deprecation policy exists** (GH #237) — how anything leaves the public
     surface during 1.x without forcing a 2.0.
  9. **Cross-language parity is total** — *already met*: GH #96 closed in
     v0.7.0 and `primitives/PARITY.md` records no remaining divergence. Listed
     so a satisfied gate is visible rather than silently dropped.

  Also carried: a portable conformance suite so `cases.json` is runnable by a
  third-language implementation (GH #238) — the mechanism by which spec gaps
  surface — and the last-call pass over the public surface for breaking
  changes that must ride 1.0 (GH #239), sequenced after #236 since the surface
  document is its input.

  **Explicitly not required for 1.0:** ecosystem docking, PROV-O, dbt, MCP,
  per-host packs, sidecars (#32 / GH #125), the HTTP header (#33 / GH #126),
  type-level enforcement. That is surface area. 1.0 is about the core being
  trustworthy and the format implementable — treating breadth as maturity is
  the mistake this project's own vocabulary rejects. #124 is the exception
  among the boundaries work precisely because it is spec, not application.

- **Portable beyond Claude** (label `track:portable`). Agent-neutral method
  core + agent-adapter contract (#12 / GH #58), MCP server exposing the three
  skills (#13 / GH #59, deps #12), per-host rule-file packs (#14 / GH #60).
  Orthogonal to the release train — can run alongside the versions above.

- **Provenance across boundaries** (label `track:boundaries`; starts after
  wire v2). Taint must survive process boundaries or the guarantee only holds
  in-memory: file-artifact sidecars (#32 / GH #125, deps #31), HTTP
  provenance-context header (#33 / GH #126, deps #31).

  The canonical JSON serialization convention (#31 / GH #124) **moved to
  v1.0.0** — it is normative spec text rather than an application of the
  convention, and 1.0 freezes the spec — and was then pulled forward into
  **v0.12.0**, because two shipped contracts already commit to a form (now
  v0.15.0 — Explain, after the 2026-09-27 split and the 2026-10-03
  renumbering). #32
  and #33 build on it and stay here; they can land anywhere in 1.x.

- **Agent epistemic state** (label `track:agent-state`; the identity track —
  can start early, it is skill-surface with no runtime dependency beyond the
  ladder decision). A convention + Claude Code hook so agent-produced claims
  and code carry envelopes (#35 / GH #128, deps #23, #34).

  The coverage-map / honest-denominator spec (#34 / GH #127) **moved to
  v1.0.0**: it is part of the coverage guarantee that gates 1.0, not a
  research direction, and leaving it here kept the same concern split across
  two tracks.

- **Ecosystem docking** (label `track:ecosystem`, demand-driven — design notes
  first, code when a real user asks). OpenLineage exporter (#36 / GH #129), W3C
  PROV-O vocabulary mapping (#37 / GH #130, scheduled into v0.15.0 as a docs
  rider), dbt model-level tags through the
  DAG (#38 / GH #131).

- **Skills surface** (label `track:skills`). The review-time half of the product,
  which no track previously covered: an adoption guide skill for less-technical
  users taking on the ecosystem adapters (GH #176, rescoped to cover both
  surfaces — **shipped in v0.9.0 — The front door**).

  The guaranteed total-sweep audit (#22 / GH #90) and its adversarial-
  verification companion (GH #211) **moved to v1.0.0** — they are the coverage
  guarantee, which is a 1.0 gate rather than an unscheduled direction.

- **Runtime enforcement direction** (label `track:runtime`). Type-level
  enforcement — `Marked<T>` branded type + mypy plugin (#39 / GH #132).

- **Benchmarks** (label `track:benchmarks`; added 2026-09-27, owner decision,
  after the impossible-task spike, GH #462). Measures how much plumb-line
  changes outcomes, not only whether it does. The rules every benchmark here
  follows and the candidate benchmarks are on the umbrella, GH #489. The
  first external one is
  ImpossibleBench (GH #490), sequenced after spike round 3.

- **Backlog** (unversioned, no issue filed yet). IDE integration (#3); Go and
  Rust ports (#7); relocate `provenance-lint` to `primitives/` (#8).

### Priority order

The audit-trust arc (v0.5.1 → v0.6.0) and the one-shot schema window (v0.7.0 +
the ladder decision) are **shipped**, as is v0.8.0. Issue counts are not
restated here: each release's GitHub milestone is the count of record. The
sequencing rule from
here: **drain the deferral backlog before adding surface**, then the two
deepening milestones, then 1.0. Tracks interleave by their stated dependencies.

1. ~~**Now:** v0.8.0~~ — **shipped 2026-08-11**.
2. ~~**Now:** v0.8.1~~ — **shipped 2026-08-14**, four fix-only
   claim-enforcement gaps drained (the fifth, GH #233, rides v0.9.0 — see the
   milestone note).
3. ~~**Now:** v0.9.0~~ — **shipped 2026-08-15** (The front
   door: adopt skill + fit-map, README pass, snippet guard, Node floor).
   Sequenced ahead because the adopt skill was finished, user-facing, and must
   not sit behind a stale tag.
4. **After the v0.9.0 tag, before any P9 (now v0.11.0) work:** the outreach automation
   engine (GH #260: #255 release-to-content first, run on the fresh v0.9.0
   release as its first live input, then #256 watcher, #257 digest), then
   GH #128 in the same distribution lane. Owner-sequenced 2026-08-15,
   recorded on #260: the renumber made distribution the current phase, and
   the engine is part of it — the milestones only track versioned scope, so
   this ordering lives here and on the parent issue. Status: #255 and #256
   shipped in v0.10.0; #257 and #128 open.
5. ~~v0.10.0~~ — **shipped 2026-08-19** (Pay down the
   ledger: the integrity fixes and the small-issue sweep, taking the number the
   P9 milestone had held — see the numbering note).
6. ~~v0.11.0~~ — **shipped 2026-09-15** (Honest over time:
   the golden baseline #117, the GitHub Action + SARIF #118, the provenance
   ratchet #119, and the deferral sweep; harness record in
   `docs/validation-results.md`).
7. ~~v0.11.1~~ — **shipped 2026-09-20** (the ratchet and
   Action hardening; harness record in `docs/validation-results.md`).
8. ~~v0.11.2~~ and ~~v0.11.3~~ — **shipped 2026-09-25**, ~~v0.11.4~~ —
   **shipped 2026-09-26**, ~~v0.11.5~~ — **shipped 2026-09-28** (harness
   records in `docs/validation-results.md`).
   ~~v0.12.0~~ — **shipped 2026-10-03** (Honest red; harness record and
   spike round 3 in `docs/validation-results.md`), and ~~v0.12.1~~ — **shipped
   2026-10-06**. v0.13.0 — Plain words has its release prepared (2026-12-30), so
   the detection work after it is written once, in the settled words.
   **Next:** v0.14.0 — See the cheat, v0.15.0 — Explain and v0.16.0 — Reproducible
   enforcement.
9. **After that:** v1.0.0 — the coverage guarantee, the API-surface
   definition (GH #236) that everything else freezes against, canonical
   serialization in SPEC (GH #124, scheduled to land in v0.15.0), and the
   last-call breaking-change pass (GH #239,
   after #236). No due date; gated on state, not on a date.
10. **Parallel, start early:** `track:portable` — skill-surface, no runtime
   dependency. (`track:agent-state` is now #35 alone, which waits on the
   ladder decision and on #34, so it no longer starts early.)
11. **Parallel, after wire v2:** `track:boundaries` (#32/#33, both on #31,
   which is scheduled into v0.15.0).
12. **Opportunistic:** `track:ecosystem` — OpenLineage/dbt wait for a pilot
   user. The PROV-O mapping (#37), cheap and credibility-bearing, is scheduled
   into v0.15.0.

A note on the numbering: the P9 and runtime-gates milestones have been
renumbered three times, each time for the same reason — a finished, user-facing
change must not sit behind a stale tag (the 0.2.0 lesson). First v0.8.0/v0.9.0
became v0.9.0/v0.10.0 when the merged Python floor change (minor under pre-1.0
SemVer) forced a release ahead of the P9 work. Then, 2026-08-14, they became
v0.10.0/v0.11.0 when the distribution lane's adopt skill (GH #176) shipped
ahead of them and took v0.9.0 — The front door. Then, 2026-08-19, they became
v0.11.0/v0.12.0 when the integrity fixes and ledger sweep shipped as v0.10.0 —
Pay down the ledger (recorded on the milestone; this file caught up in GH #378).
On 2026-09-27 the runtime-gates milestone was split rather than renumbered,
for a different reason: the impossible-task spike (GH #462) showed that the
refusal half was the urgent one. v0.12.0 kept that half as Honest red,
Explain took v0.13.0, and Reproducible enforcement moved from v0.13.0 to
v0.14.0. On 2026-10-03, after v0.12.0 shipped, three milestones were added
ahead of them (owner decision): a v0.12.1 patch for the dogfood's parity
debts, v0.13.0 — Plain words, so the vocabulary settles before more text is
written in it, and v0.14.0 — See the cheat, for the detection gaps the spike
measured. Explain became v0.15.0 and Reproducible enforcement v0.16.0.

---

## Planned

### 1. Static lint for untagged output-producing functions

**Priority: high** · Milestone: v0.7.0 · GitHub: #91 · **Shipped in v0.7.1**

The provenance primitive is fully opt-in: a developer can write
`const result = a.value + b.value` and bypass taint propagation entirely. The
existing `plumb-line-audit` skill can catch this in review, but it is
LLM-probabilistic, not deterministic.

Add a static AST-level pass that identifies functions which *produce* a return
value but never call `mark` or `derive`. This inverts the model from opt-in to
opt-out: provenance is assumed required on output-producing functions, and
absence is a lint error.

Scope:
- JS: ESLint rule (extend `provenance-lint/`) that flags functions returning a
  value without a `mark`/`derive` call on the return path
- Python: extend `adapters/python/provenance_lint.py` with an equivalent AST
  visitor
- Update `primitives/conformance/` to cover the new checker condition
- Hook into `adapters/*/hooks/pre-commit-gate` so untagged outputs block commit

---

### 2. Ecosystem adapters for common data sources

**Priority: high** · Milestone: v0.7.0 · GitHub: #92 · **Shipped: HTTP in v0.7.2, pandas/numpy in v0.7.3**

Taint propagation in security tools works because common sources (HTTP
requests, user input, env vars) are pre-tagged — developers don't mark every
individual call. plumb-line currently requires manual instrumentation at every
call site, which is a steep on-ramp for data/ML teams.

Build thin wrappers that auto-tag values at the point of ingestion:

- **Python:** `pandas`/`numpy` adapters — `PlumbDataFrame`/`PlumbArray` wrap a
  frame/array with a provenance envelope; explicit combinators
  (`plumb_concat`/`plumb_merge`/`plumb_derive`, `plumb_concatenate`/`plumb_stack`)
  propagate taint via `combine_provenance`. See
  [ADR-0013](docs/adr/0013-dataframe-adapters-explicit-combinators.md).
- **Python:** `requests`/`httpx` adapter — responses tagged by status + cache
  state, `source` = origin and `confidence` = freshness: `2xx fresh → real/high`,
  `2xx cached/304 → real/medium`, `4xx/5xx → unavailable/none` (never `fallback`).
  See [ADR-0012](docs/adr/0012-ecosystem-adapters-optional-deps-and-mapping.md).
- **JS:** `fetch` adapter — same pattern; tags the resolved value before
  returning to the caller.

Each adapter ships as an optional extra in the respective package so the zero-
dependency core is not affected.

---

### 3. IDE integration

**Priority: medium** · Milestone: Backlog

Real-time provenance feedback at development time would change the adoption
curve. Right now enforcement is at commit time (git hooks) or review time
(Claude skill). A developer writing code has no inline signal.

- **VS Code extension:** inline decorations showing the provenance envelope on
  a hovered variable; warning gutter icons for untagged outputs or tainted
  values flowing into exports
- **Language server protocol:** surface `auditMeta` violations as diagnostics
  so any LSP-capable editor benefits (JetBrains, Neovim, etc.)
- **Quick-fix:** code action to wrap an untagged return in `mark()`/`derive()`
  with a prompt for source + confidence

---

### 4. `validateEnvelope` structural field-presence checker

**Priority: medium** · GitHub: #27 · **Shipped in v0.4.0**

`auditMeta({})` returned `[]` for an empty envelope — it passed silently even
though required fields (`source`, `confidence`, `lineage`, `derivedFromMock`)
were absent. `validateEnvelope(meta)` now checks required field presence and
correct types before any combination or audit logic runs, in both JS and Python,
with conformance coverage.

---

### 5. `PROVENANCE_VERSION` per-envelope embedding and validation

**Priority: medium** · Milestone: v0.7.0 · GitHub: #93 · **Shipped in v0.7.0**

This is a wire-format change, so it rides the v0.7.0 wire-v2 bump alongside GH
#52 (durable step IDs) rather than shipping on its own.

`PROVENANCE_VERSION` is exported from both `primitives/js/provenance.mjs` and
`primitives/python/provenance.py` but is not embedded in individual envelopes
at creation time and is not validated on read. Consumers cannot tell which
schema version produced an envelope they receive.

Embed `PROVENANCE_VERSION` in every envelope produced by `makeMeta` /
`combine`. Add validation in `auditMeta` (or `validateEnvelope`) that the
version field is present and matches the running library version. Document the
forward-compatibility policy: unknown future versions are allowed through with a
warning; unknown past versions are flagged.

---

### 6. Adopt the primitive from the skills (bootstrap + method)

**Priority: medium** · **Shipped: offer slice in v0.6.0, bundle slice in v0.7.0** ·
Tracked as three issues across a skill-scoped split. The
*offer* slice (**v0.6.0** — originally scoped to v0.5.0, deferred when 0.5.0
shipped narrower; no schema dependency) is two issues by responsibility —
**method** introduces the primitive + suggests getting it
([#106](https://github.com/slopstopper/plumb-line/issues/106)), **bootstrap**
teaches how to use it in the user's codebase
([#107](https://github.com/slopstopper/plumb-line/issues/107)); the onboarding
handoff between them is [#89](https://github.com/slopstopper/plumb-line/issues/89).
The *bundle* slice
([#99](https://github.com/slopstopper/plumb-line/issues/99), **v0.7.0**, gated on
the wire-v2 release) makes that download frictionless.

The `plumb-line-bootstrap` skill generates an `AGENTS.md` ruleset and installs
enforcement adapters, but it does not wire the provenance primitive into the
host project, and `plumb-line-method` teaches the confidence/provenance and
lineage principles without naming the library that implements them. A
less-technical user who installs only the plugin never learns there is a runtime
primitive to adopt — the two halves stay decoupled and the value is left on the
table.

Close the gap from the skill side. The first two bullets are the *offer* slice
(v0.6.0 — deferred from v0.5.0; no schema dependency), split by skill responsibility;
the third is the *bundle* slice
([#99](https://github.com/slopstopper/plumb-line/issues/99), v0.7.0, gated on
wire v2):
- **Method — introduce + suggest download:** when teaching P3 (provenance and
  confidence) or P8 (lineage), name the runtime library as the concrete
  implementation, with the three-line `mark`/`derive` example, and suggest how to
  get it. A bounded softening of method's "takes no actions" stance — mention and
  suggest, don't install. ([#106](https://github.com/slopstopper/plumb-line/issues/106))
- **Bootstrap — teach usage in the codebase:** after the interview, offer to
  scaffold `mark`/`derive` at the exact call sites the answers surfaced (Q4
  downstream values, Q8 lineage-bearing outputs) and teach the usage pattern.
  Opt-in prompt, not silent wiring. Hook `validateEnvelope` into the pre-commit
  gate so unmarked returns are caught before they reach review. ([#107](https://github.com/slopstopper/plumb-line/issues/107))
- **Bundle the primitive source in the plugin** so adoption needs no separate
  `npm`/`pip` step. The modules are zero-dependency and copy-pasteable (dual-import
  shim), so bootstrap can drop them in directly. Soft-depends on the wire-v2
  release: bundle once the schema has settled at v2, to avoid vendoring
  v1 and re-vendoring. (#99)

Tracked as a consequence of ADR-0005; the integration was deliberately deferred
to keep that decision scoped to the primitive itself.

---

### 7. Go and Rust adapters

**Priority: low** · Milestone: Backlog

JS and Python are `current` (both since v0.1); Go and Rust are the next planned ports. Each new
language adapter must:

- Implement the combination law from `primitives/SPEC.md`
- Pass the full `primitives/conformance/cases.json` suite
- Provide the five adapter contract capabilities from
  `adapters/adapter-contract.md` (boundary check, test gate, pre-commit gate,
  branch guard, provenance-bypass lint)

---

### 8. Move `provenance-lint` from `adapters/` to `primitives/`

**Priority: low** · Milestone: Backlog

The provenance-bypass lint rules (`adapters/js/provenance-lint/` and
`adapters/python/provenance_lint.py`) check correct *use* of the primitive
library specifically, not domain-neutral architectural boundaries. They are
library-coupled in a way the boundary/branch/pre-commit hooks are not.

Relocating them to `primitives/` makes the coupling explicit and keeps
`adapters/` reserved for domain-neutral enforcement. Both source files note
this move as a future possibility.

---

### 9. Audit report header block

**Priority: low** · GitHub: #28 · **Shipped in v0.4.0**

The output of `plumb-line-audit` lacked a header recording scope, principles
version, date, and git SHA. A required header block plus `report-format: v1`
versioning now let a saved audit report be re-verified and parsed reliably.

---

### 10. Configurable primitive module/function names in provenance lint

**Priority: low** · Milestone: v0.6.0 · GitHub: #29 · **Shipped in v0.6.0** · rider on the "apply the
discipline" release — makes bootstrap's wiring cover re-exported primitives

`PRIMITIVE_MODULES` and `TRACKED` function lists in both the JS ESLint rule
and the Python AST checker are hardcoded. Projects that re-export the
primitive under a different name (e.g., `import { mark } from '@myorg/data'`)
get no lint coverage without patching the source.

Add an injection path (ESLint rule option / Python checker argument) so callers
can extend the tracked module and function lists. This also makes the linter
reusable for third-party primitives that follow the same envelope contract.

---

### 11. `plumb-line-remediate` skill — apply audit findings

**Priority: high** · Milestone: v0.6.0 · GitHub: #57 · **Shipped in v0.6.0** · depends on #9 (GH #28)

The skills teach (method), set up (bootstrap), and find (audit) — but nothing
applies a fix. `plumb-line-audit` is deliberately read-only, so after it reports
"P3 laundered uncertainty at `foo.ts:42`" the user is on their own. Keeping the
auditor read-only is worth preserving — review you can trust does not mutate — so
remediation belongs in a separate skill, not folded into audit.

`plumb-line-remediate` consumes a machine-readable audit report (the
`report-format: v1` from #9) and applies the mechanical fixes: wrap an untagged
return in `mark`/`derive`, lift a magic number to injected config (P5), add a
validator + version to an output with no contract (P7), add lineage recording (P8),
relabel overstated maturity (P6). It shows diffs and never silently edits. The
lightweight handoff shipped in v0.5.0 (#20) is the on-ramp to this full skill.

HONESTY GUARDRAIL: a remediation may never resolve a finding by making the code
*less* honest — clearing a taint flag, deleting a null-result branch, or dropping
a confidence field to make a check pass. That is the laundering the whole project
exists to stop; the fixer needs the same honesty constraint bootstrap has ("if
you cannot name a source-of-truth layer, that absence is the finding").

---

### 12. Agent-neutral method core + agent-adapter contract

**Priority: high** · Track: `track:portable` · GitHub: #58

The discipline is already portable in substance — `reference/portable-principles.md`
is referenced, not restated; bootstrap emits `AGENTS.md` (not `CLAUDE.md`); and the
guard hooks are agent-neutral stdin/exit-code CLIs. Only the packaging and
invocation layer is Claude-specific.

Factor the skills' instructions (the audit check catalogue, the bootstrap
interview, the method walk, the adopt routing, the remediate flow) into
host-agnostic modules stripped of "Claude" /
"skill" / "PreToolUse" wording, and define an `agent-adapter-contract.md` — the
capabilities any host must provide (load principles, run interview, run audit,
wire hooks, invoke on a diff). This mirrors the existing language
`adapters/adapter-contract.md` one level up: Claude Code becomes one adapter
among several rather than the substrate.

---

### 13. MCP server exposing method/bootstrap/audit

**Priority: high** · Track: `track:portable` · GitHub: #59 · depends on #12

An MCP server that exposes the skills as tools lets any MCP-capable agent
(Codex, Cursor, Qwen, Continue) run them with zero rewrite — the highest-leverage
step toward "transferable to any agentic coder." Depends on the agent-neutral
core (#12) for the underlying instruction modules. Success test: run the audit
unmodified from a non-Claude host against the worked fixtures in `examples/`.

---

### 14. Per-host rule-file packs

**Priority: medium** · Track: `track:portable` · GitHub: #60

Beyond `AGENTS.md`, generate the host-specific rule file for whichever agent the
user uses — `.cursor/rules`, `.github/copilot-instructions.md`, `CLAUDE.md`,
`AGENTS.md`. Bootstrap already writes `AGENTS.md`; generalize that step into
"emit the rule file for the detected host." Pairs with the agent-adapter contract
(#12).

---

### 15. Audit: principle legibility — glossary + inline names

**Priority: high** · Milestone: v0.4.1 · GitHub: #83 · **Shipped in v0.4.1**

From first-tester feedback: `P1/P2/...` codes are opaque to infrequent users, and
principles get explained mid-report rather than up front, leaving the reader
dangling. Open every audit with a one-line-per-principle glossary and render each
`P#` reference with its name inline (`P3 — visible uncertainty`), before use.

---

### 16. Audit report format — canonical structure

**Priority: high** · Milestone: v0.4.1 · GitHub: #84 · **Shipped in v0.4.1**

The report shape varies run to run — sometimes a structured table, sometimes
blocks of prose — a non-deterministic artifact that cannot be reliably diffed or
parsed (the same reproducibility property the skill demands of reviewed code).
Pin one canonical structure: the findings section is **always** a table; replace
the ambiguous `Site` column with **Path / Line / Function**; add a **Suggested
Fix** column after **Issue**.

---

### 17. Audit report-file determinism

**Priority: medium** · Milestone: v0.4.1 · GitHub: #85 · **Shipped in v0.4.1**

The skill sometimes writes `plumb-line-audit.md` and sometimes does not. Pick one
contract (always write, or always offer) and make it deterministic — the
coin-flip is itself a small honesty violation.

---

### 18. README — marketplace install first

**Priority: medium** · Milestone: v0.4.1 · GitHub: #86 · **Shipped in v0.4.1**

Promote the marketplace install path to the top of the install section as the
least-friction on-ramp (first-tester note); keep manual/dev install below.

---

### 19. Audit coverage honesty — traversal plan + coverage map

**Priority: high** · GitHub: #87 · **Shipped in v0.5.0**

The auditor "confidently acts like it found everything," but on a large repo it
does not — the skill overstating its own coverage is the exact laundered-
uncertainty / overstated-maturity failure it exists to catch (P8 + the honest-
denominator spine). Emit an up-front **traversal plan**; include a **coverage
map** in the report (file tree marked read / partial / not-read); report an honest
**denominator** and caveat instead of implying completeness. "Plan + map" depth;
the guaranteed sweep is #22.

---

### 20. Audit — lightweight remediation handoff

**Priority: medium** · Milestone: v0.5.1 · GitHub: #88 · **Shipped in v0.5.1**

At the end of a run, offer to hand findings to superpowers `writing-plans` / plan
mode for a fix-plan markdown, and — when provenance gaps appear — suggest
`plumb-line-bootstrap` (principles into the host rule file + git hooks). The
auditor stays read-only; this is an offer, not an apply. Bridges to the full
`plumb-line-remediate` skill (#11).

---

### 21. Onboarding — suggest bootstrap from method

**Priority: medium** · Milestone: v0.5.1 · GitHub: #89 · **Shipped in v0.5.1**

Suggest `plumb-line-bootstrap` from inside `plumb-line-method` and cross-link
method ↔ audit ↔ bootstrap so first-time users find the next step. Includes a
research task: whether a marketplace plugin can auto-run `/method` on install
(likely not — plugins don't auto-execute skills); if infeasible, document the
intended first-run flow instead of promising auto-run.

---

### 22. Audit — guaranteed total sweep (subagent fan-out)

**Priority: low** · Milestone: v1.0.0 (moved from `track:skills`; a 1.0 gate) · GitHub: #90

Fan out subagents to chunk the whole tree so large repos are genuinely fully read,
not sampled. **Must ship a token-consumption warning** — this is expensive.
Deliberately deferred beyond v0.5.0; #19's plan + map is the honest-floor version.

---

### 23. Source ladder — decide an `inferred` (LLM/agent-produced) slot

**Priority: high** · Milestone: v0.7.0 (hard rider on wire v2) · GitHub: #116 · **Shipped in v0.7.0**

The source ladder has no seat for a value an LLM or agent estimated; teams will
shoehorn it into `semiReal` or `fallback` inconsistently. Decide **before wire
v2 tags** — it is the last cheap chance to touch the ladder: either add
`inferred`/`estimated`, or define a registered profile/extension mechanism that
preserves cross-language parity. Record as an ADR; pin with conformance cases.
The Agent epistemic state track (#35) needs a ladder position to point at.

---

### 24. `baseline` library + inspection CLI — golden baseline + lineage-attributed drift

**Priority: high** · Milestone: v0.11.0 · GitHub: #117 · **shipped in v0.11.0 (2026-09-15)**

Principle 9 (golden baselines) is implemented on main as a
library + inspection CLI in both languages (`current`); rides the v0.11.0
release; cross-step causality, structural value diff and float tolerance are
`not-implemented`. The **library** pins an output *with its lineage*, diffs
runs, refuses silent drift, and demands a recorded one-line explanation on
update — it is called from the project's own tests, where the envelope
exists. The CLI only inspects the files on disk (`list`, `show`, `validate`);
it cannot check or update (docs/adr/0015).
Differentiator vs. snapshot testing: lineage lets drift be **attributed**
("output moved because `rate` source changed real→fallback at step 3"), not
just diffed. Deterministic; both languages; no wire dependency.

---

### 25. GitHub Action + SARIF output for the deterministic adapters

**Priority: high** · Milestone: v0.11.0 · GitHub: #118 · **shipped in v0.11.0 (2026-09-15)**

Review-time enforcement currently assumes a Claude session. A composite GitHub
Action running the boundary check, provenance lint, and the baseline
validator — emitting **SARIF** so findings land in GitHub's native
code-scanning UI — works for every contributor regardless of agent, at zero
marginal cost. The LLM audit stays out of scope: this is the always-on
deterministic floor. Import-linter's text-parsed boundary report is
`partial` (no machine-readable output upstream yet), and the bootstrap step
that writes the manifest is `planned` until a release-harness blind run
proves it.

---

### 26. Provenance ratchet — no new untagged outputs vs. main

**Priority: high** · Milestone: v0.11.0 · GitHub: #119 · **shipped in v0.11.0 (2026-09-15)**

The honest answer to "how does a 300k-line legacy repo adopt this?" is
implemented on main as a site-keyed ratchet (`current`, ADR-0017): pin
today's untagged-output sites (`<file>::<symbol>`) in a committed
`.plumb-line/ratchet.json`, and fail only on sites that are *new* against
that pin. Wired into the Action (`ratchet.file` in the enforcement
manifest, #25) and reachable from the pre-commit gate by pointing
`PLUMBLINE_TEST_CMD` at the runner. Proven end to end on
`examples/ratchet-adoption` (Python) and, since #393,
`examples/ratchet-adoption-js` — a planted JS output surface whose two sites
reach the ratchet file through the real ESLint rule and the assembler's
site-marker extraction, in the Action's CI matrix.

---

### 27. Egress guard — `guard(x, { noMock, minConfidence })`

**Priority: high** · Milestone: v0.12.0 · GitHub: #120

`auditMeta` flags problems after the fact; nothing *stops* a tainted value at
the door. A small guard that throws (or returns a typed refusal) at
export/display/publish points converts the discipline from detectable to
**enforced at the boundary** — what P4 ("excluded from outputs unless
explicitly opted in") actually promises. Tiny surface; both languages;
conformance rows per predicate; failing test first.

---

### 28. `explain(envelope)` — human-readable lineage

**Priority: medium** · Milestone: v0.15.0 · GitHub: #121

Lineage is stored but not legible: no way to ask an envelope *why* it is
low-confidence and get "tainted at step 2: `rate` was mock", and no visual
form (lineage → Mermaid/DOT). The first-tester pattern — opaque codes kill
legibility — will recur at the envelope level the moment anyone debugs a real
pipeline. Debuggability is the adoption lever for the runtime half.
Deterministic output, parity-pinned.

---

### 29. `summarize(envelopes)` — trust summary for artifacts

**Priority: medium** · Milestone: v0.15.0 · GitHub: #122

One small record per artifact — % derived-from-mock, weakest source present,
confidence floor, lineage depth — printable at the bottom of any report or
export. Makes provenance visible to stakeholders who will never read an
envelope, which is what keeps instrumentation alive. **Guardrail, by design:**
never collapse this into a single scalar "honesty score" — a grade invites
gaming and is itself laundered uncertainty. Distributions and drift, never a
grade.

---

### 30. Test-harness plugins — fixture quarantine

**Priority: medium** · Milestone: v0.12.0 · GitHub: #123

Tests are where fake data is *supposed* to live; make the quarantine explicit
there. As decided on #123 (ADR-0021): a pytest plugin and a vitest helper that
mark a fixture's value `source: mock`, **opt-in per fixture**, and assert no
mock taint reaches golden outputs (the check is the egress guard, #120). The
pytest plugin is a module of the package that registers itself; the vitest
helper is a subpath that never imports vitest; the core stays
dependency-free. Walking a structure of marked values is #544.

---

### 31. Envelope transport — canonical JSON serialization convention

**Priority: high** · Milestone: v0.15.0 (from `track:boundaries`, via v1.0.0 and v0.12.0) · GitHub: #124

Envelopes are in-memory objects; taint evaporates at every HTTP response, DB
write, file, or queue — today the guarantee only holds inside one process, and
taint systems historically die exactly here (taint cleared at a serialization
boundary gets routed around). A normative SPEC section: how an envelope embeds
in a JSON payload (canonical key, camelCase wire form, version field per #5)
and how `parse`/`revive` restores it losslessly, both languages,
conformance-pinned. Foundation for #32 and #33.

---

### 32. File-artifact sidecar convention

**Priority: medium** · Track: `track:boundaries` · GitHub: #125 · depends on #31

Data teams pass files around; taint dies at the file boundary. Define
`<name>.provenance.json` sidecars for CSV/parquet/JSON artifacts (whole-file or
per-column envelopes), write/read helpers in both languages, and audit-skill
awareness: an output artifact with no sidecar is a P8 finding.

---

### 33. HTTP provenance-context header

**Priority: medium** · Track: `track:boundaries` · GitHub: #126 · depends on #31

Envelope context that travels across services the way W3C `traceparent`
carries trace context: a header carrying the compact envelope so a consuming
service `mark`s the received value with its true upstream provenance instead
of defaulting to `real`. Header format in SPEC.md, middleware for the
fetch/requests/httpx adapters (#2), a worked two-service example. This is the
"OpenTelemetry for certainty" claim made concrete.

---

### 34. Agent-run epistemic-state spec

**Priority: high** · Milestone: v1.0.0 (moved from `track:agent-state`; a 1.0 gate) · GitHub: #127

The audit skill's coverage-honesty machinery (traversal plan,
read/partial/not-read map, honest denominator — #19) is the seed of a general
spec for **honest agent self-reporting**: what an agent read, assumed, and
skipped, at what confidence. "It confidently acts like it found everything" is
true of every agent everywhere, not just this auditor. Extract the format into
a small versioned spec (like `report-format`) that other skills — and other
tools entirely — can adopt. This is the identity track.

---

### 35. Agent-output provenance convention + hook

**Priority: high** · Track: `track:agent-state` · GitHub: #128 · depends on #23, #34

A convention whereby agent-produced claims and code carry envelopes:
`source: inferred` (pending #23), stated confidence, lineage recording the
evidence actually consulted (#34's denominator). Documented against SPEC.md; a
Claude Code hook that stamps provenance on agent-written artifacts; guidance in
the method skill.

---

### 36. OpenLineage exporter

**Priority: low (demand-driven)** · Track: `track:ecosystem` · GitHub: #129

plumb-line is value-level lineage; OpenLineage is dataset/job-level. An
exporter mapping envelope lineage onto OpenLineage facets slots plumb-line into
Airflow/dbt/Marquez shops as the fine-grained complement, not a competitor.
Design note first; build when a real user asks.

---

### 37. W3C PROV-O vocabulary mapping

**Priority: medium (cheap)** · Milestone: v0.15.0 (docs rider; from `track:ecosystem`, via v0.12.0) · GitHub: #130

A documented mapping from the envelope schema to PROV-O terms
(Entity/Activity/Agent, `wasDerivedFrom`, …). A reference document, not code —
and immediate credibility with the research/scientific-software audience the
README names as primary. Lives in `reference/`.

---

### 38. dbt adapter — source/confidence through the DAG

**Priority: low (demand-driven)** · Track: `track:ecosystem` · GitHub: #131

SQL is where most real-world derivation happens and neither primitive touches
it. Models declare `source`/`confidence` meta tags; a macro or post-hook
propagates the conservative-combination law through the DAG and surfaces the
result in docs/exposures. Largest potential audience of any adapter, furthest
from the current codebase — validate with a design note + one pilot user first.

---

### 39. Type-level enforcement — `Marked<T>` + mypy plugin

**Priority: low** · Track: `track:runtime` (unscheduled) · GitHub: #132

Stronger than the AST lint (#1): a TypeScript branded type `Marked<T>` and a
Python `typing.Annotated` + mypy plugin so functions declared to return
provenance-bearing values fail to *compile* when they return bare ones. The
lint finds absence heuristically; the type system proves it. They compose:
lint for gradual adoption, types for the committed core.

---

## Deferred — Known Issues

Deferred work is tracked as GitHub issues labelled `audit-deferral`
(`gh issue list --label audit-deferral`), not in this file. The dogfood
deferrals this section once listed have all shipped: GH #23, #25 and #26;
GH #24 (the dual-import shim) and GH #96 (non-plain-object parity), both in
v0.7.1 (milestone v0.7.0); and the `audit_meta` totality bug GH #80, in v0.4.1. See
[CHANGELOG.md](CHANGELOG.md).

---

## Completed

See [CHANGELOG.md](CHANGELOG.md) for shipped work.
