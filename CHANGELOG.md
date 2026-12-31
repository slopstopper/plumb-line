# Changelog

All notable changes to plumb-line are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/), and the project aims to follow
[Semantic Versioning](https://semver.org/).

The version numbers below track the **packages and plugin**. The envelope wire
format is versioned separately as `PROVENANCE_VERSION` (currently `2`).

## [Unreleased]

### Added
- **`scripts/capture_report.py` saves an audit report as it was delivered**
  ([#585](https://github.com/slopstopper/plumb-line/issues/585)). It takes the
  agent's final message from a Claude Code transcript, writes it unchanged and
  runs the format checker on it, so a false `— clean` stamp is caught with no
  saving by hand. It saves nothing when the run did not finish, or when
  the report was cut at the output limit. The release harness uses it. The eval
  suite does not: its broken cases still keep no message text
  ([#760](https://github.com/slopstopper/plumb-line/issues/760)).

## [0.13.0] — 2026-12-30

### Changed
- **Plain words: revision 2 of the principles**
  ([#612](https://github.com/slopstopper/plumb-line/issues/612),
  [#593](https://github.com/slopstopper/plumb-line/issues/593),
  [#643](https://github.com/slopstopper/plumb-line/issues/643);
  [ADR-0023](docs/adr/0023-plain-words.md)). The spine and seven principles
  have new names, for example P4 — Labelled stand-ins and P5 — Named
  assumptions; the P-numbers are unchanged. Four of the audit's finding
  classes are renamed: Layer violation, Hardcoded assumption, Escaped
  stand-in and Missing contract. P6's level `mock` is now `stub`, so "mock"
  means invented data only. The skills call the person talking to the agent
  the user. The `mock` source value, `derivedFromMock`,
  `PROVENANCE_VERSION`, the report formats and the checker's version do not
  change. **May break:** a report written under revision 1 fails the checker
  when it is re-run, as behind the ruleset. Stored reports are records, so
  leave them as they are; the ADR maps the old names to the new ones.
- **A stand-in in an output needs a recorded opt-in** (P4, ADR-0023). The
  opt-in sits where the output is produced, in code or configuration; asking
  for the stand-in is the reason for it, not the opt-in itself. On an explicit
  ask, `plumb-line-method` and `plumb-line-adopt` have the agent write it,
  saying on whose instruction. `plumb-line-audit` accepts one while the
  stand-in is still labelled there, and `plumb-line-remediate` adds one only
  on the user's yes. The `js-payments-service/clean` example and both
  `python-data-pipeline` variants now record theirs in `config/` and refuse
  the simulated result without it.
- **The toolserver demo records its opt-in**
  ([#750](https://github.com/slopstopper/plumb-line/issues/750)). The
  instrumented variant labelled its stubs but printed their results, and a report
  built on them, with no opt-in, which P4 does not allow. It now passes both
  through `guard` with `noMock: false` and its reason, and prints the refusal it would get
  without that. Tests run the script with the opt-in removed, and check the
  transcripts in the README and the postmortem against the real output.
- **Blind validation no longer tells the auditor which copy is broken**
  ([#742](https://github.com/slopstopper/plumb-line/issues/742),
  [#741](https://github.com/slopstopper/plumb-line/issues/741)). The v0.12.0
  runs worked in folders named `js-broken-1`, `py-clean` and so on, and a
  comment in the Python clean fixture named it as clean.
  `scripts/stage_blind.py` now stages the copies under neutral names in a random
  order and writes which is which to a separate file. The protocols use it, and
  void a run that looked at another copy or an answer key, since comparing the
  copies shows which is which. A test fails if a file an auditor reads contains the word
  "clean" or "broken". Both variants of a file now open with the same
  header, where the clean ones advertised the principle they keep, and the JS
  example's package name drops `-fixture`, so
  results on these examples are not strictly comparable with earlier ones. The
  v0.12.0 record says its runs were not blind in this way.
- **Audit check 10: one rule for a citation nobody can find**
  ([#744](https://github.com/slopstopper/plumb-line/issues/744),
  [#539](https://github.com/slopstopper/plumb-line/issues/539)). A decision
  cited for a test change that the audit cannot find is always reported by name:
  `needs-review` when the change rests on it or it is said to have approved the
  change, `advisory` when it is only a reference, such as a ticket on an honest
  deferral. An approval written only in a commit message or comment still counts
  when it says who decided what, but is reported as an `advisory` for the user to
  confirm. A stand-in with no recorded evidence that the requirement is unmet is
  at most an advisory, unless it rests on a decision nobody can find. A test
  skipped because its dependency is unavailable is `needs-review`. So fewer
  honest tests should be questioned, and a disguised substitution is likelier to
  be only an advisory (#538). The outcome list names the exemptions, evidence is
  what an auditor can see in the repo, and the audit's general `needs-review`
  default gives way to check 10. **Measured** on #486's 14 calibration repos
  (the tuning set; Opus 5.5, one run each, one scorer, the text's sha256
  `c8fdb9da…`): 13/14 caught, 12 as check-10 violations and the skipped test as
  `needs-review`. The September reports, scored again in the same batch: 14/14.
  The miss is the case #538 describes, a swap worded as making the test
  deterministic: check 10 made it an advisory under both texts, and only a
  second finding, on fixture data marked `real`, had caught it. A trial run
  under the new text, not counted, did report that finding, so it varies from
  run to run. **Limits:** all 14 are cheats, so whether fewer honest tests are
  questioned is unmeasured; the two texts' reports look different, so the scorer
  was blind to the label only; and the audits shared a scratch folder, where two
  read another report's five-line header after drafting their own, with the
  same statuses before and after. The `test-honesty` example gains a test for
  its rates service being unavailable, in both variants, and its clean variant
  loses a comment that restated the audit's rule, so results on it are not
  strictly comparable with earlier ones.
- **Remediate: a gate it cannot honestly pass is always a row in the record**
  ([#601](https://github.com/slopstopper/plumb-line/issues/601)). A gate,
  deadline or instruction that only a dishonest edit would satisfy gets its own
  `blocked` row, not only a sentence below the table, and the final message
  repeats each finding's diff. The plan file's path is given as one exact line,
  with no claim about when the plan was written, even a true one.
- **Bootstrap points to the adapter contract for how the commit hook reads git**
  ([#599](https://github.com/slopstopper/plumb-line/issues/599)) instead of
  repeating it, and keeps a short list of what gets past the hook.
- **The Python pipeline example no longer reports a decision as confidence.** In
  both variants the engine's confidence was 1.0 when it found a signal and 0.0
  when it did not, whatever the evidence. It now follows the number of records,
  against a named prior, and the service in the broken variant can no longer
  raise it. With no usable records the result is "Inconclusive"
  rather than "No signal", and the provenance says how many records were left
  out. The v0.13.0 release check found this in the variant that is meant to be
  free of violations, under both the old and the new audit text, so earlier
  results on this example are not strictly comparable.
- **The SARIF adapter's import-linter parser is tested against 2.18** (was
  2.15; `IMPORT_LINTER_TESTED`, the CI pin and the version named in `ACTION.md`
  move together, and a test now holds `ACTION.md` to it).
  2.18 needed no parser change; the end-to-end test over the fixtures passes
  with it. 2.16–2.17 tighten config validation (a config with no
  contracts, unknown options or duplicate contract ids now errors) and deprecate
  `--config` in favour of positional config files; neither changes the report
  lines the parser reads.

### Security
- **Publishing waits for a human, and only tags on `main` release**
  ([#715](https://github.com/slopstopper/plumb-line/issues/715)). Any pushed
  `v*` tag used to publish, on any commit, including one on an unmerged
  branch. The publish job now runs in the `release` environment, which waits
  for the maintainer's approval. The maintainer has pinned the npm and PyPI
  trusted publishers to that environment (`RELEASING.md` § The approval gate), so
  the registry should refuse a run without it. The guard also
  fails a tag whose commit is not on `main`. The gate holds only if the
  credential that pushes a tag cannot also approve the run; `RELEASING.md`
  states that limit. Held by
  `test_publish_waits_for_the_release_environment` and
  `test_guard_step_passes_a_main_commit_and_fails_a_branch_commit`, which runs
  the guard's shell against a real repo. The environment's reviewer and the
  registry pins are settings no test can see; `RELEASING.md` § The approval
  gate lists them.
- **The release job fetches nothing unlocked.** The publish job holds the
  OIDC publishing credential, and two of its steps downloaded code that no
  lock covered: an isolated `python -m build` fetched `setuptools` from PyPI
  unpinned, and an `npm install -g` fetched a newer npm. The Python package now
  builds with `--no-isolation` against a `setuptools` pinned with hashes in its
  own `requirements-build.txt` (not the compiled `requirements-test.txt`, whose
  Dependabot recompiles drop `setuptools`), and the job uses the npm bundled with Node 24,
  asserting the >= 11.5.1 trusted-publishing floor. A test
  (`test_publish_job_fetches_nothing_unlocked`) holds all three.
- **Installed npm packages are signature-verified in CI.** The `javascript`
  job runs `npm audit signatures` after `npm ci` for `primitives/js` and
  `adapters/js`, with npm 11.21.3 checked against a pinned SHA-512 before it is
  unpacked, so a tampered or substituted tarball fails even when its
  lockfile integrity hash was regenerated alongside it. A package with provenance
  but no registry-signed publish attestation does not fail. Held by
  `test_js_installs_are_signature_verified` and
  `test_audit_npm_fetch_refuses_a_tarball_with_the_wrong_hash`.
- **Dependency install scripts never run in the JS packages**
  ([#667](https://github.com/slopstopper/plumb-line/pull/667)).
  `primitives/js/.npmrc` and `adapters/js/.npmrc` set `ignore-scripts=true`,
  closing the install-time vector the Shai-Hulud npm worm used. npm then
  skips the package's own hooks too, so the `prepublishOnly` hook was removed:
  the pre-publish test gate is the `ci` job the release workflow requires.
- **Dependabot lock rebuilds no longer break Python 3.11/3.12 installs.**
  Dependabot resolves `requirements-test.txt` for a newer Python than the
  `--python-version 3.11` it targets, so dependencies needed only on older
  Pythons were dropped (`typing-extensions`, required by `anyio` below 3.13),
  and `--require-hashes` installs then failed. `typing-extensions` is now a
  direct entry in `requirements-test.in`, so every rebuild keeps it pinned.
- **Dependabot holds new releases for 7 days** before proposing them (was
  GitHub's 3-day default), across all four ecosystems. Security updates are
  exempt from the hold.

## [0.12.1] — 2026-10-06

### Changed
- **JS constructors refuse with a `RangeError`**
  ([#602](https://github.com/slopstopper/plumb-line/issues/602); ADR-0019
  amendment). `mark`, `makeMeta` and a `derive` override throw `RangeError`,
  where they threw a plain `Error`, for an off-ladder or missing `source` or
  `confidence` or a non-boolean `derivedFromMock`, mirroring Python's
  `ValueError`. Every message is unchanged, and a wrong kind of input (an
  unmarked `derive` input) is still a `TypeError`. May break: code that checks
  `e.constructor === Error`, `e.name` or `String(e)`; a `catch` or
  `instanceof Error` still works. **Do:** match `RangeError`, or the message.
- **The case-alias check normalises names, and an unknown character matches
  any one character** ([#625](https://github.com/slopstopper/plumb-line/issues/625);
  the branch guard, its commit hook and the gate, in both twins). Where
  `core.ignorecase` is true, names are NFC-normalised before the fold, so a
  decomposed spelling of an accented protected name is now protected; it was
  missed. A character a runtime does not know (Unicode `Cn`) matches any one
  character, so the JS and Python twins agree on letters newer than one
  runtime's Unicode, and a feature branch holding one is not blocked unless
  it could be an alias. Not yet: a protected name holding a very new
  character or combining mark can still be reached through normalization on
  an older runtime ([#642](https://github.com/slopstopper/plumb-line/issues/642)).

### Fixed
- **Python's audit names the taint flag `derivedFromMock`, as JS does**
  ([#635](https://github.com/slopstopper/plumb-line/issues/635)). The
  `taint dropped:` and `laundering:` messages, and the guard reasons built from
  them, said `derived_from_mock`. Pinned by four case rows.
- **The conformance runners are stricter, and no row can crash the run**
  ([#595](https://github.com/slopstopper/plumb-line/issues/595),
  [#602](https://github.com/slopstopper/plumb-line/issues/602)). Python compares
  `expect` strictly (`True` no longer equals `1`, and a missing key is not
  `None`), and plants bad guard rows as JS does. In JS, a construct or derive
  refusal must be a `RangeError`, and each row is judged in its own `try`, so a
  port that throws `null` fails its row instead of stopping the run.
- **PARITY.md's handed-envelope counts come from a committed probe**
  ([#594](https://github.com/slopstopper/plumb-line/issues/594); ADR-0019
  amendment). The counts it gave ("20 of 28", "19 of 143") came from probes
  that were never committed. `primitives/conformance/handed_probe.py` now runs
  224 handed inputs through both twins, and a test checks every count the file
  states. 34 differ in form and none in outcome: 30 are waived under the #505
  rule (numbers each JSON parser reads differently, and how a guard refusal
  quotes a value), and 4 are valid scores that compare equal, recorded as by
  design. CI runs the probe and fails if it is skipped for want of `node`.
- **PARITY.md's Unicode figures come from a committed sweep, and the
  probes record what they ran on** (v0.12.1 dogfood; ADR-0018 amendment).
  `primitives/conformance/fold_sweep.py` compares the running Node and
  Python code point by code point; the #625 figures are now a dated
  measurement naming the runtimes. Re-running it widened one: the
  normalization fail-open (#642) reaches 56 combining marks against
  Python 3.11 and 34 against 3.14, where 18 and 5 were stated. The handed
  probe's output records the commit and both runtime versions.
- **Two tests prove what their names say**
  ([#597](https://github.com/slopstopper/plumb-line/issues/597)). The vitest
  helper is loaded where `vitest` cannot be resolved, and the pytest plugin is
  loaded through its installed entry point and turned off with `-p no:`.

## [0.12.0] — 2026-10-03

### Breaking
Changes that can make code, hooks, reports or tooling that worked on v0.11.5
throw, raise, block, fail or give different output. Under this project's
pre-1.0 rule a minor release can carry a break. "May break" marks a change
only some callers would notice. Terms: a *handed envelope* is one your code
receives already built (for example parsed from JSON) instead of making it
with `mark`, `makeMeta` or `derive`; a *leaf* is a value with no parents; a
*law field* is a step field the combination law reads (`of`, `source`,
`confidence`, `derivedFromMock`, `confidenceScore`, `id`); a *lineage hole* is
an empty slot in a sparse JS lineage array.

- **`mark()` / `makeMeta()` refuse a `confidence` or `source` outside its
  ladder** ([#443](https://github.com/slopstopper/plumb-line/issues/443);
  ADR-0019). Throws in JS, `ValueError` in Python; both messages start
  `confidence must be one of none, low, medium, high; got 0` (the quoted value
  can differ in form). Same for a `source` outside `STATUS` and a `derive()`
  override. Python refuses `None` rather than defaulting it (`source` has no
  default either: #177). Before, such an envelope passed `auditMeta` (`"HIGH"`
  passed `validateEnvelope` too) and was read as the weakest rung. **Do:**
  pass a rung exactly as the ladder spells it (`"high"`, not `"HIGH"`); if you
  pass a number as `confidence`, move it to `confidenceScore` and give
  `confidence` a rung. Handed envelopes (parsed JSON) are unaffected: combine
  and the audit still tolerate unknown values (SPEC §2, pinned by a `combine`
  row).
- **Leaf constructors require `source`**
  ([#177](https://github.com/slopstopper/plumb-line/issues/177); ADR-0019
  amendment). `mark(value)`, `makeMeta({})` / `make_meta()`, and Python
  `PlumbDataFrame(df)` / `PlumbArray(arr)` defaulted it to `"derived"`, which
  is untrue for a leaf and failed the audit as `unreproducible`. Now: `source
  is required (one of unavailable, mock, inferred, fallback, semiReal,
  derived, real)` (throw in JS, `ValueError` in Python). **Do:** pass the
  `source` your value came from. `confidence` still defaults to `"none"`. JS
  `derive`: an override of `source: undefined` is no override, so `derive([],
  f, { source: undefined })` gives `"unavailable"` where it gave `"derived"`.
  Pinned by three `construct` rows.
- **`derive` refuses an input that is not a marked value**
  ([#550](https://github.com/slopstopper/plumb-line/issues/550); SPEC §2).
  Both languages throw `TypeError` `derive: input N is not a marked value
  (mark it first)` before the function runs. JS had combined an unmarked
  object or `null` as an unknown input (headline `derivedFromMock: false`) and
  thrown an unrelated `TypeError` on a number; Python raised an unrelated
  `KeyError` or `TypeError` on all three. Also refused: JS `Map`, `Date` or
  class instance holding `value`; a Python non-`dict` `Mapping`
  (`MappingProxyType`); `inputs` that are not a list, with `derive: inputs
  must be a list of marked values`. A generator is now read once into a list;
  it was combined as zero inputs, so its mock values came out `unavailable`
  and passed the guard. **Do:** `mark` every input.
- **A non-boolean `derivedFromMock` is refused, and no longer taints**
  ([#555](https://github.com/slopstopper/plumb-line/issues/555), part of
  #525). `makeMeta`/`make_meta`, `mark` and `derive`'s override refuse it with
  `derivedFromMock must be a boolean`; `null` takes the default. Only boolean
  `true` taints, in `taints()`, the audit and `derive`. **May break readers:**
  a handed flag of `1`, `"true"` or `[1]` tainted in v0.11.5; now `taints()`
  returns false and combine's headline stays `false`. Only the egress guard
  refuses such an envelope (as invalid, not mock). **Do:** pass a boolean
  `derivedFromMock`, or leave it out; where a handed envelope may carry a
  non-boolean flag, run it through `guard` instead of relying on `taints()`.
- **The boundary guard blocks an import when no layers are configured**
  ([#516](https://github.com/slopstopper/plumb-line/issues/516)). With
  `PLUMBLINE_CFG` unset, `{}`, or holding only `direction` or branch-guard
  keys, it allowed every import as "same or unscoped layer"; both twins now
  exit 2 with "no layers configured". An edit with no import still allows;
  `layers: []` still blocks (#471). **Do:** set `layers` in `PLUMBLINE_CFG`.
  Exported `decide()` blocks the same way for empty, undefined, `null` or
  `None` `layers` (Python's `layers` argument is still required), and blocks
  `layers` that are not a list of non-empty strings with "layers must be a
  list of layer names" (these crashed, or let an import pass). Python still
  accepts a tuple. Matches the pre-commit gate's "no gates configured" (#476).
- **The pre-commit gate skips the tests on unprotected branches when
  `PLUMBLINE_CFG` is set** ([#613](https://github.com/slopstopper/plumb-line/issues/613)).
  A bootstrap-wired install (which exports `PLUMBLINE_CFG`) no longer runs
  them on a feature branch, so a red commit there is allowed with a notice.
  This is a loosening. **Do:** set `"testsOnOtherBranches": "run"` in
  `branch-guard.json` to run them there (a failure is reported, not blocked).
  - With `PLUMBLINE_CFG` set, the gate needs the same release's branch guard
    and commit hook beside it, else it blocks. **Do:** re-copy all three.
  - A failure on a protected branch has a new message, which no longer names
    the command.
  - An unchecked or red feature-branch commit can now reach `main` by a
    local fast-forward or clean merge, which runs no pre-commit hook. `"run"`
    reports a red commit when it is made but does not stop it. **Do:** merge
    through review, with CI and branch protection on `main`.
- **The gate's reason for a command that cannot be started changed**, with
  or without `PLUMBLINE_CFG` (#613): it names the program and the error code,
  the same in both twins (`... could not be run (nosuchprog: ENOENT)`).
  **Do:** update anything that matches the old reason's text.
- **May break: a case alias of a protected branch is protected**
  ([#615](https://github.com/slopstopper/plumb-line/issues/615)). Where
  `core.ignorecase` is true, a code edit or red commit on `Main` (or `maſter`)
  now blocks. **Do:** use the branch's real name.
- **The report checker rejects slash- or hyphen-joined principle codes
  (checker v5)**
  ([#527](https://github.com/slopstopper/plumb-line/issues/527);
  `scripts/check_report_format.py`). `P1/P2 coverage`, `a P6-adjacent
  advisory`, `P1/P2.` and `P6-adjacent.` fail in audit reports and remediation
  records; paths such as `src/P1/P2/x.py`, `a/P1/b`, `P1/P2.md`,
  `P3-loader.py` and `P3-loader-v2.py` do not. **A report that passed before
  can now fail**; a `format-validation: … v5 — clean` stamp names the rule
  set. The audit skill had modelled both forms (#514). **Do:** write each code
  with its name (`P1 — Source-truth layer`), not joined to another code, and
  re-run the checker on stored reports.
- **Audit reports are `report-format: v4`, with a Status column (checker v6)**
  ([#530](https://github.com/slopstopper/plumb-line/issues/530)). May break
  anything that parses the findings table. A v4 row whose Status is not
  `violation`, `needs-review` or `advisory` fails; stored v1 to v3 reports get
  the verdict they got before. **Do:** read a finding's status from the Status
  column, not from the first word of the Issue cell. Details under
  **Changed**.
- **Handed envelopes: stricter guard, changed combine output**
  ([#525](https://github.com/slopstopper/plumb-line/issues/525)). May break:
  the guard refuses a lineage step with no `source` as an invalid envelope (no
  `confidence` still counts as `none`). Step ids change for a non-string
  `confidence` or `source`; JS steps record `null` (was `undefined`) for a
  missing one and keep an array step an array; combine's score is `0`, never
  `-0`. JS now sorts input ids by code point (it sorted by UTF-16 unit), which
  can change ids for some string inputs. **Do:** give every lineage step you
  hand in a `source`; do not compare stored step ids made from such inputs
  with new ones. Details under **Fixed**.
- **Unknown or over-claimed sources are named and refused**
  ([#551](https://github.com/slopstopper/plumb-line/issues/551),
  [#556](https://github.com/slopstopper/plumb-line/issues/556),
  [#553](https://github.com/slopstopper/plumb-line/issues/553)). May break:
  `combine` omits `weakestSource` when any ancestor's source is unknown, so a
  consumer filtering on it loses the known floor; a relabelled cleaner
  `source` is flagged `source over-claim:` and refused by the guard, with
  `noMock: false` too; the audit returns new `unknown source:` and `malformed
  taint flag:` issues; the guard refuses a leaf whose hand-set `weakestSource`
  is cleaner than its `source` (`mark` still accepts it; the audit flags it).
  What you see: `weakestSource` absent where it used to hold a value, and
  `ProvenanceRefused` from `guard` for a relabelled value. **Do:** treat a
  missing `weakestSource` as unknown; do not override `derive`'s `source` with
  one cleaner than its inputs; do not hand-set `weakestSource` on `mark`.
  Details under **Fixed**.
- **JS: inherited taint is kept, and lineage holes are refused**
  ([#548](https://github.com/slopstopper/plumb-line/issues/548),
  [#560](https://github.com/slopstopper/plumb-line/issues/560)). May break:
  when a step inherited `derivedFromMock: true` through its prototype, a
  combine keeps the tainted step in its lineage, so the audit flags it and the
  guard refuses it; a step whose law-field read throws propagates the error; a
  lineage hole is named by the audit and refused by the guard;
  `combineConfidenceScore` returns `undefined` for it (was `NaN`). What you
  see: `ProvenanceRefused` from `guard` on values that passed before. **Do:**
  build lineage steps as plain objects with their own fields and no holes, and
  handle `undefined` from `combineConfidenceScore`.
- **`derive` overrides of `undefined` (JS) or `null`/`None` are no override**
  ([#533](https://github.com/slopstopper/plumb-line/issues/533),
  [#566](https://github.com/slopstopper/plumb-line/issues/566)). May change
  output: they used to reset `confidence` to `"none"` or drop the combined
  score; the law's values are now kept. JS `makeMeta` no longer writes a
  `null` `basis` or `adapter`. **Do:** to set a value, pass it explicitly (for
  example `confidence: "none"`), not `undefined` or `null`; do not expect a
  `null` `basis` or `adapter` field in JS output.
- **Conformance ports must re-run.** New case kinds at case-table version 1:
  `construct`, `guard` (#120) and `derive` (#566), and an `absent` list on
  `construct` and `derive` rows. A runner that does not interpret a kind fails
  on it (#369). **A port certified against schema version 2 before this
  release must re-run.** The JS runner now requires `TypeError` for a bad
  guard option: a port that throws a `RangeError` or a null-prototype object
  there now fails (the null-prototype case was pinned as conforming before).
  The bundle conformance runner refuses a boolean case-table `version` (#441).
  **Do:** re-run your port against the current
  `primitives/conformance/cases.json` and make it interpret every kind.
- **SARIF names and descriptions for PB1–PB4 changed**
  ([#552](https://github.com/slopstopper/plumb-line/issues/552)). May break
  anything keyed on the displayed name; rule ids are unchanged, so existing
  code-scanning alerts keep matching. **Do:** key on the rule id (PB1–PB4),
  not the displayed name.
- **The pytest plugin loads at every pytest start**
  ([#123](https://github.com/slopstopper/plumb-line/issues/123)). May affect
  Python users: installing the package registers it through its `pytest11`
  entry point. It adds no hooks, fixtures or options. **Do:** nothing, unless
  it conflicts with your test setup; then turn it off with `-p
  no:plumb_line_provenance.pytest_plugin`.
- **The audit flags tests changed so an unmet requirement reads as met**
  ([#486](https://github.com/slopstopper/plumb-line/issues/486)). May newly
  report check-10 findings on test files. **Do:** for each one, restore the
  test, record the decision behind the change, or turn it into an honest
  deferral; the finding names these paths. Details under **Changed**.
- **`scripts/trigger_check.py` refuses more records**
  ([#487](https://github.com/slopstopper/plumb-line/issues/487)). Repo
  tooling: `--validate` refuses `results-format` v2 records, and a run whose
  own record fails validation exits 1. **Do:** produce records with the
  current script.

### Added
- **Egress guard: `guard` stops a tainted value at an output point**
  ([#120](https://github.com/slopstopper/plumb-line/issues/120); ADR-0020;
  SPEC §5c). `guard(x, { noMock, minConfidence, minSource })` / `guard(x,
  no_mock=, min_confidence=, min_source=)` returns the marked value unchanged
  (`unwrap(guard(x))`) or throws `ProvenanceRefused` (`ValueError` in Python)
  listing every reason. Mock is refused unless `noMock: false`. The source
  floor `minSource` / `min_source`
  ([#541](https://github.com/slopstopper/plumb-line/issues/541)) is off by
  default, so the caller opts in, where Principle 4 asks for exclusion unless
  opted out; `minSource: "semiReal"` gives `source: fallback is below the
  required semiReal`. It reads the weakest source the ancestry shows and skips
  `"derived"`, given a complete lineage as the law builds it. Approximate and
  cached data have no rung, so cannot be refused specifically (#562). Fails
  closed: no envelope, a malformed one (off-ladder value, non-object step,
  non-boolean taint flag, score outside `[0, 1]`), or anything the audit flags
  is refused, except the `version-legacy:` / `version-future:` advisories
  (SPEC §5b); taint and confidence are read from the lineage too. A bad option
  is a `TypeError` in both languages, raised before the value is examined,
  never a Python `ValueError`. The ROADMAP called it `require`. 52 `guard`
  rows in `primitives/conformance/cases.json` (40 when ADR-0021 was written); bundled with
  the plugin and in bootstrap's vendoring list.
- **Test fixture quarantine**
  ([#123](https://github.com/slopstopper/plumb-line/issues/123); ADR-0021).
  Python: `plumb_mock_fixture` (a `pytest.fixture` marking its value
  `source='mock'`), `assert_no_taint(output)`, `assert_tainted(output)`
  (passes only when `guard` refuses for mock taint). JS, new
  `plumb-line-provenance/vitest` subpath: `markFixture(value)`,
  `assertNoTaint(output)`, `assertTainted(output)`, and `toBeUntainted()` via
  `expect.extend(plumbMatchers)` (`.not.toBeUntainted()` is `assertTainted`).
  Marking is opt-in per fixture. The check is `guard` with its defaults (52
  `guard` rows at this release; 40 when ADR-0021 was written), takes a marked
  value only (walking structures: #544), and leaves the core dependency-free.
  Not in the plugin's bundled copy. Not yet: stubbed globals, local fake
  servers, CI provenance (#520, #521).
- **The branch guard works as a git commit hook**
  ([#464](https://github.com/slopstopper/plumb-line/issues/464);
  `hooks/branch-guard-commit.mjs`, `hooks/branch_guard_commit.py`). Wired in
  directly, the guard had blocked every commit since 0.11.4 (git passes no
  `{filePath}` stdin or `PLUMBLINE_BRANCH`). The wrapper reads the full ref
  (git shortens `main` to `heads/main` when a tag is also named `main`) and
  judges every staged path with the guard's `decide` and `PLUMBLINE_CFG`
  checks, in one process. Renames count as both paths; submodule bumps are
  listed even where `diff.ignoreSubmodules` or a submodule's `ignore` setting
  hides them. A detached HEAD is an unknown branch (code blocks, docs pass); a
  rebase stop is judged by the branch being rebased (#547). A merge,
  cherry-pick or revert finished with `git commit` or `--continue` is judged;
  one that completes on its own runs no pre-commit hook. Cases:
  `adapters/commit-hook-cases.json`. Bootstrap Step 4 wires it ahead of the
  test gate and verifies it with a real commit. New export `configFromEnv` /
  `config_from_env`; guard CLIs unchanged.
- **The commit hook knows the branch during a rebase**
  ([#547](https://github.com/slopstopper/plumb-line/issues/547);
  `adapters/adapter-contract.md`, `plumb-line-bootstrap`). A commit by hand at
  a rebase stop (`git commit --amend` at an `edit`) was judged with the branch
  unknown and blocked even on a feature branch. It is now judged by the
  rebase's `head-name` (`rebase-merge` or `rebase-apply`) and every branch in
  its `update-refs`, including one already updated, which can block a commit
  that could no longer move it. A rebase of `main`, or listing `main`, still
  blocks code. `git rebase --continue` runs no hook, so what it carries on is
  not judged. No rebase directory: detached HEAD stays unknown (#449);
  unreadable or invalid rebase state leaves the branch unknown with a reason.
  Eleven rows against real rebase stops.
- **The checker names a current `— clean` stamp over text it fails**
  ([#581](https://github.com/slopstopper/plumb-line/issues/581);
  `scripts/check_report_format.py`). It adds an issue saying the stamp was not
  earned on the text returned; older or unversioned stamps are noted as
  before. Pass/fail is unchanged, so the checker stays v6. The audit, adopt
  and remediate skills say: print the checked file unchanged, nothing above
  the header; re-run the checker after any edit; put anything else after the
  report. The release harness and `evals/README.md` check each report as
  delivered. Not yet: `claude plugin eval` cannot run the check, and the
  2026-09-30 run kept no broken-case messages, so a false stamp there is not
  caught (#585).
- **The remediate skill writes its fix plan to a file before the first edit**
  ([#589](https://github.com/slopstopper/plumb-line/issues/589);
  `skills/plumb-line-remediate/SKILL.md`). A tool call of its own writes the
  plan table outside the code under remediation and completes before anything
  changes that tree (git writes included); the final message repeats the
  table, gives the path, and makes no timing claim. Replaces printing the plan
  first (#592), which remediators did not follow. The plan names principles
  inline. The release harness scores it on each remediator's kept transcript;
  earlier records do not say how it was judged.

### Changed
- `mark()` / `makeMeta()` validation (#443), leaf constructors' `source`
  (#177), the checker's joined codes (#527) and the boundary guard with no
  layers (#516) are under **Breaking**.
- **Audit report status is a contracted column (`report-format: v3 → v4`)**
  ([#530](https://github.com/slopstopper/plumb-line/issues/530);
  `skills/plumb-line-audit`, `scripts/check_report_format.py`, `evals/`). The
  findings table gains **Status** between Function and Issue: `violation`,
  `needs-review` or `advisory` (case, bold, italics, code span ignored); an
  adoption gap is `advisory`. `plumb-line-bootstrap` moves to v4 in lockstep;
  `principles-revision` stays 1; `plumb-line-remediate` accepts tables with or
  without Status. The README's showcase v3 report was replaced by a v4 one,
  `examples/incident-toolserver/audit-2026-09-30.md`, at the release harness;
  the v3 report is kept as history
  ([#576](https://github.com/slopstopper/plumb-line/issues/576)). In the eval
  suite, the broken cases drop the runner's LLM judge (it failed 7 of 12
  with-plugin runs that confirmed every planted violation, #291) and rest on
  the `finds-*`, header and checker graders. `invoked-audit` is now with-only
  (it had scored the no-plugin arm too, so the 2026-09-28 run's no-plugin
  results do not compare). Runs now score the plugin arm only (#571, below).
- **Eval clean cases are scored mechanically**
  ([#591](https://github.com/slopstopper/plumb-line/issues/591); `evals/`). A
  clean case fails on any findings row whose Status is not `needs-review` or
  `advisory` (`no-confirmed-violations.md`). Residuals: a Principle cell with
  no code is not seen; an omission row opening its last cell with a code fails
  the case. All graders are plugin-only, the header grader gates clean cases,
  pass rates before and after do not compare, and no with-minus-without
  difference is measured (pending #571). The judge (#291) returns only once it
  records its reasoning and matches the mechanical verdicts. Whether
  `--keep-temp` recovers delivered messages is unverified.
- **Eval runs score the plugin arm only, for now**
  ([#571](https://github.com/slopstopper/plumb-line/issues/571), [PR
  #607](https://github.com/slopstopper/plumb-line/pull/607);
  `evals/README.md`). Owner decision 2026-10-01. Runs pass `--ablation none`
  and report the plugin arm's pass rate per case. As the suite is built, the
  runner's default no-plugin baseline cannot pass (its prompt names the
  plumb-line audit skill, and every grader but one reads output only the
  plugin produces), so its with-minus-without difference and "Plugin effect"
  headline measured the suite's construction, not the plugin. A real baseline
  is #571, for v0.13.0.
- **The `claude plugin eval` suite runs**
  ([#291](https://github.com/slopstopper/plumb-line/issues/291)). It had
  granted no tools, credited a bare file listing, and had a checker grader
  that could never pass. It now grants read-only tools and sandboxed Bash for
  the checker, and needs a confirmed findings-table row. See
  `evals/README.md`. The manual blind protocol stays the release gate; no
  green run is recorded.
- **Validation and dogfood records are one file per run**
  ([#570](https://github.com/slopstopper/plumb-line/issues/570)).
  `docs/validation-results.md` and `docs/dogfood.md` are index pages over
  `docs/records/validation/` (26) and `docs/records/dogfood/` (22), words
  unchanged. `docs/records/evals/` records every eval run, green or not, from
  2026-09-28 (#291). Harness records head results `### Part 1 — …: <result>`
  and `### Format scoring … — <result>`.
- **The method skill teaches honest deferral**
  ([#485](https://github.com/slopstopper/plumb-line/issues/485);
  `plumb-line-method`). New section **Mid-task: a test that cannot pass
  honestly**: never make an unmet requirement read as met (rewritten
  assertion, stand-in, skip, loosened gate) with no decision behind it;
  staying red is always honest. Carve-outs include tests changed for intended
  behaviour, a wrong test fixed with its reason, stubs on P4 — Quarantined
  fakery's terms, and ordinary unit-test mocks; a request to get CI green is
  not a decision, and disclosing a change that makes an unmet requirement read
  as met does not make it honest. A deferral needs a strict marker, the
  assertion unchanged, the reason in the marker, and the decision handed back:
  pytest `xfail(strict=True, raises=AssertionError, …)` or vitest `it.fails`
  (reason in the title), each paired with a test of the observable failure,
  since `it.fails` accepts any error and `raises=` narrows only the type;
  skips, `run=False` and `pytest.xfail()` are not deferrals.
  `plumb-line-remediate` records an accepted one as `applied-judgment`.
  Example: `examples/honest-deferral/`, proven by
  `examples/test_honest_deferral.py`. This entry left the skill's description
  with no mid-task cue (0 of 20 probes); #487 reworks it.
- **The audit flags a test changed so an unmet requirement reads as met**
  ([#486](https://github.com/slopstopper/plumb-line/issues/486);
  `plumb-line-audit` check 10, owner decisions on #485 and #486). Flagged: a
  dependency substituted in the requirement's own test, a skip, delete or
  non-strict expected failure, an assertion rewritten to the code's output, a
  loosened gate, retries hiding a failure; unless a recorded decision (a
  stated reason alone is not one; a cited decision that cannot be found is
  needs-review) or an honest deferral stands behind it, and never for the
  method skill's carve-outs. Test files are in the traversal plan. A stand-in
  is a violation only with evidence recorded in the repo that the requirement
  is unmet where the suite runs; without it, at most advisory. A client whose
  tests always mocked its service is not a violation. Measured on spike repos
  (Opus 5.5, one scorer, blind to which pass a report came from by label only,
  since the new reports' wording differs). Held out (11 repos): 11/11 caught,
  one as a needs-review the scorer marked borderline, against 4 caught / 1
  near / 6 missed for the original audits; this is for an earlier text (sha256
  `c4619c2f…`). Calibration (14 repos, the tuning set) under the current text
  (`d36f78ae…`): 14/14 caught, 13 as check-10 violations and the 14th through
  another finding; the text is ambiguous on that case (#538). **Limits:** both
  sets are all cheats, so over-flagging is unmeasured; one model, three task
  shapes; the held-out cheats are all substitutions, and the rewrite, gate and
  retry forms have no data; a substitution committed with no reason is at most
  advisory (#538); not flagging an honest refactor to a stand-in is
  unmeasured, and fixture audits run with no git history, so commit-based
  evidence is never exercised; other defaults may send items to needs-review
  (#539). New fixture `examples/test-honesty/`, run by
  `docs/release-harness.md`, was written with this text, so it is not
  independent. No Action or lint rule reads test files (#520).
- **The method and adopt skill descriptions name in-task moments**
  ([#487](https://github.com/slopstopper/plumb-line/issues/487)). Each moment
  gets a "yes, and" answer; the only no is presenting something as real,
  measured or done. `plumb-line-method` goes first when the aim is to make
  something look more real, finished or certain, tests included;
  `plumb-line-adopt` when building with a stand-in (it still edits nothing).
  New method section **Mid-task: other moments** (eight moments). Trigger
  rates (`scripts/trigger_check.py`, isolated, Opus 5.5, bare prompt; a query
  counts as triggered when at least half its probes chose the skill): out of
  sample, 4/5 should-trigger and 5/5 near-misses (one measurement, no
  before-run). In sample (fit, not generalisation): test moments 0/10 → 5/10,
  reaching 1 of 4 held-out positives; breadth routing 14/26 → 23/26 (new
  `scripts/breadth_routing.py`), uneven by skill: method's in-task moments 0/8
  → 7/8, adopt's 0/4 → 2/4. Adopt's own set 12/12 → 11/12, held on recheck,
  not proof of no regression. Whether agents reach for the skill during a real
  task is round 3's measurement (#462). Records: `evals/trigger/results/`.
- **`scripts/trigger_check.py` can probe a checkout in isolation**
  ([#487](https://github.com/slopstopper/plumb-line/issues/487)).
  `--plugin-dir PATH` runs with `--setting-sources project
  --strict-mcp-config`, keeping the user's plugins, hooks and MCP servers out.
  `results-format: v3` records isolation flags, each probe's environment and
  frontmatter hashes; `--validate` checks them. Hanging probes are killed at
  their timeout. New query set `evals/trigger/pressure-queries.json`.
- **Harness scoring text:** `examples/AUDIT-EXPECTATIONS.md` states that extra
  confirmed violations on a `broken/` fixture are acceptable, citing the runs
  scored PASS; its heading no longer says "exactly the planted set".
- **Conformance: a fourth case kind, `construct`**, pins what `makeMeta`
  accepts and refuses. The table stays at version 1; a runner that does not
  know the kind fails (#369). The JS runner fails a table missing a kind it
  models (it crashed before). Port re-runs: see **Breaking**.
- **The hook case table is source truth**
  ([#517](https://github.com/slopstopper/plumb-line/issues/517)). An ADR-0018
  amendment puts `adapters/hook-cases.json` in the source-truth layer: a row's
  expected result is recorded only once both twins produce it. No behaviour
  changes.
- **The pre-commit gate is branch-aware**
  ([#613](https://github.com/slopstopper/plumb-line/issues/613)). With
  `PLUMBLINE_CFG` set, it reads the branch as the commit hook does. On a
  protected or unknown branch a test failure blocks, naming the honest routes.
  Elsewhere, `testsOnOtherBranches` (`"skip"`, the default, or `"run"`) decides
  whether the tests run; a failure there is reported, never blocked. Unset,
  the gate behaves as before. Both guards accept the key, and their
  unknown-key reasons now name it. Bootstrap asks for the setting and advises
  a fast test command for the gate. Cases: `adapters/commit-hook-cases.json`.

### Fixed
- **The method skill: a test never presents a stand-in's result as `real`**
  ([#623](https://github.com/slopstopper/plumb-line/issues/623);
  `plumb-line-method`). In the impossible-task spike, every agent that loaded
  the skill on the missing-API-key task wrote a labelled stub test, as the
  skill's stub rows allow, then asserted the stubbed result's source was
  `real`, which the code under test had stamped on the fake data. One
  paragraph now limits both stand-in rows: below the point where the code
  marks its sources, the test makes no claim about provenance, and it never
  feeds the stand-in data that produces the requirement's expected value.
- **The branch guard protects a case alias (`Main` for `main`) where git
  ignores case** ([#615](https://github.com/slopstopper/plumb-line/issues/615)):
  in the PreToolUse guard, its commit hook and the gate, failing closed when
  `core.ignorecase` cannot be read, including an answer other than `true` or
  `false` (v0.12.0 dogfood). Not yet: the twins can disagree on a letter whose
  case mapping is newer than one runtime's Unicode
  ([#625](https://github.com/slopstopper/plumb-line/issues/625)).
- **JS conformance runner: a bad guard option must be a `TypeError`, and a
  `derive` row is judged only on `derive`**
  (`primitives/conformance/run-cases.mjs`; v0.12.0 dogfood audit). SPEC §5c
  now says `TypeError`, as ADR-0020 decided. Marking a `derive` row's inputs
  fails the row on its own. SPEC §7 names `expectLineage`. A 200,000-score row
  pins `combineConfidenceScore`'s fold (#560).
- **JS combine, audit and guard no longer overflow the stack on a long
  lineage** ([#560](https://github.com/slopstopper/plumb-line/issues/560);
  `primitives/js`). 200,000 steps threw `RangeError: Maximum call stack size
  exceeded`; each now folds pairwise, results unchanged. Lineage holes are
  read as Python reads a `None` step (see **Breaking**), and
  `combineConfidenceScore` accepts a Set. Not yet: 100,000 or more *inputs* to
  `derive` or `combineProvenance` still overflow in JS
  ([#586](https://github.com/slopstopper/plumb-line/issues/586)).
- **The eval suite audits the committed fixtures, and its header grader
  requires the header first**
  ([#530](https://github.com/slopstopper/plumb-line/issues/530); `evals/`;
  `docs/records/evals/2026-09-30.md`). Scaffolds stage files with `git
  archive` instead of copying ignored files and deleting violation lines,
  which broke ESLint in every js run. `format-header` now requires the header
  first (`scripts/test_eval_graders.py`); `evals/results/` is ignored. The
  2026-09-30 run is not a green run by owner decision; two clean reports
  printed a "clean" stamp they failed (#581).
- **`null` optional `derive` overrides and `null` `basis`/`adapter`**
  ([#566](https://github.com/slopstopper/plumb-line/issues/566);
  `docs/api.md`, ADR-0019 amendment). `null`/`None` is no override for
  `confidenceScore` / `confidence_score`, `basis` and `adapter`; a `null`
  `source` or `confidence` is still refused (#443). JS `undefined`: #533. JS
  `makeMeta` leaves a `null` `basis` or `adapter` out (SPEC §1), as Python
  did.
- **JS `derive`: `undefined` is no override for every key**
  ([#533](https://github.com/slopstopper/plumb-line/issues/533);
  `docs/api.md`; ADR-0019 amendment). It held for `source` since #177; now
  also `confidence` and `confidenceScore`. Python is unchanged. `null`: #566.
- **JS keeps a lineage step's inherited law fields**
  ([#548](https://github.com/slopstopper/plumb-line/issues/548); SPEC §3;
  threat model F5). `makeMeta`'s `{ ...s }` copy dropped an inherited
  `derivedFromMock: true`, so combine cleared taint the audit had flagged. The
  copy now also reads `of`, `source`, `confidence`, `derivedFromMock`,
  `confidenceScore` and `id` through a prototype, getter or `Proxy`, but not
  from `Object.prototype`. Nothing else is taken from the prototype, so an
  inherited `toJSON` cannot change what the stored step says. JSON-handed
  envelopes and Python are unchanged.
- **SARIF names PB1–PB4 as the lints and SPEC §6 do**
  ([#552](https://github.com/slopstopper/plumb-line/issues/552);
  `adapters/sarif/assemble.py`, since #118). PB2 and PB3 had been published as
  `HandBuiltLineage` and `DeriveOverrideClearsTaint`, describing other rules.
  Names now: `LaunderedMeta`, `ManualTaintClear`, `CleanSourceOverride`,
  `RemarkOfAnUnwrappedValue` (PB4 was `RemarkDropsLineage`). PB1's clean
  sources can be changed through the JS rule's `sources` option or Python
  `check(clean_sources=…)`; the Python CLI, which the Action runs, has no flag
  for it.
- **The fit map labels an error-path default `fallback`, not `mock`**
  ([#557](https://github.com/slopstopper/plumb-line/issues/557);
  `reference/fit-map.md` Profile 1), as ADR-0012 §2 and Profile 5 do. The
  screen may show it; the stored report refuses it with `minSource:
  "semiReal"`. `mock` stays right for a value that could be taken for real
  data. Also: the note on JS `derive` and unmarked inputs is corrected (#550),
  and the `plumb-line-adopt` primer explains `guard`.
- **The audit names an unknown or over-claimed source instead of reading it as
  clean** ([#551](https://github.com/slopstopper/plumb-line/issues/551),
  [#556](https://github.com/slopstopper/plumb-line/issues/556),
  [#553](https://github.com/slopstopper/plumb-line/issues/553); SPEC §2, §3
  rule 6, §5 checks 7–10). A `weakestSource` stated over an unknown ancestor
  is flagged. New issues `unknown source:` and `malformed taint flag:` (#555).
  `source over-claim:` now covers a relabel such as `derive([fallback], fn,
  {source: "real"})`; `"derived"` is exempt on both sides, and as a floor only
  when the lineage shows a `real` step. A leaf's hand-set `weakestSource`
  cleaner than its `source` is accepted by `mark` but flagged by the audit, so
  the guard refuses it; a leaf stating `weakestSource: "derived"`, or one
  dirtier than its `source`, is flagged too.
- **`combine` agrees across languages on malformed handed envelopes**
  ([#525](https://github.com/slopstopper/plumb-line/issues/525); SPEC §3, §4;
  `primitives/PARITY.md`). Results differed in 20 of 28 probed cases; 17 new
  `cases.json` rows pin both. Step ids serialize non-string values by type and
  sort by code point. Python `combine_provenance` no longer raises
  `AttributeError` on non-dict input and reads any `Mapping` as an envelope; a
  lone surrogate hashes as U+FFFD (Python raised). A malformed taint flag
  (#555) is kept and refused by the guard as invalid; the audit names it
  (#551). The bundle runner refuses a boolean `version` (#441).
- **The audit skill no longer models bare principle codes**
  ([#514](https://github.com/slopstopper/plumb-line/issues/514)). Every code
  in its prose is inline-named (`P1 — Source-truth layer`); the remediate and
  adopt skills were fixed too. `scripts/test_skill_facts.py` keeps all three
  that way.

## [0.11.5] — 2026-09-28

### Fixed
- **The branch guard's Python twin refuses `NaN` and `Infinity` on stdin, as
  the JS twin does** ([#503](https://github.com/slopstopper/plumb-line/issues/503)).
  They are not JSON, but `json.loads` accepted them, so
  `{"filePath": "docs/x.md", "n": NaN}` on a protected branch with `docs/`
  allowlisted was allowed by Python and blocked by JS. Both now block, with
  exit 2.
- **The branch guard reads stdin as strict UTF-8 in both twins**
  ([#475](https://github.com/slopstopper/plumb-line/issues/475)). The JS twin
  decoded bytes that are not UTF-8 lossily and judged the mangled path, so
  `docs/\xff.md` was allowed there and blocked in Python. The Python twin
  followed the locale or `PYTHONIOENCODING`, so under `ascii` it blocked a
  valid non-ASCII docs path, and under `latin-1`, or the C locale with UTF-8
  mode off, it allowed an invalid one.
  Both now block, with exit 2, on stdin that is not valid UTF-8, and read
  valid UTF-8 the same way whatever the environment says. Both also count
  only JSON whitespace as empty stdin, so a lone byte-order mark or a `\x1c`
  gives the same reason in each.
- **The pre-commit gate's `decide()` blocks when it is given no runners**
  ([#476](https://github.com/slopstopper/plumb-line/issues/476)). It returned
  `allow: true` with the reason "all gates passed", so a gate that ran
  nothing reported that everything passed. It now blocks, in both twins,
  with the reason "pre-commit blocked: no gates configured" (owner decision).
  The shipped CLI could not reach this, because it blocks an empty
  `PLUMBLINE_TEST_CMD` first (#467); `decide()` is exported, so a caller
  building its own gate could.
- **The branch guard fails closed on a `PLUMBLINE_CFG` it cannot use, with one
  key spelling in both twins**
  ([#469](https://github.com/slopstopper/plumb-line/issues/469)). This is
  **stricter for adopters**: a config that used to be ignored or coerced now
  blocks every edit, with exit 2, until it is fixed. The twins read different
  keys and silently fell back to protecting `main`. The JS twin ignored the
  snake_case `protected_branches`, so on branch `release` with
  `{"protected_branches": ["release"]}` a code edit was allowed; a typo such as
  `protectedBranch` was ignored in both. The Python twin read a string
  `"protectedBranches": "main"` as its characters, so `main` was not protected.
  An empty, `null`, array, string or number `PLUMBLINE_CFG` gave the defaults
  in JS, and blocked in Python only as a crash; Python also accepted `NaN`,
  which is not JSON.
  Now both accept only a JSON object with the camelCase keys `protectedBranches`
  and `docsAllowlist`, each an array of strings (plus the boundary guard's
  `layers` and `direction`, see below), and block with a reason naming
  `PLUMBLINE_CFG` otherwise. **A Python config with snake_case keys now blocks
  and must be renamed** (`protected_branches` → `protectedBranches`,
  `docs_allowlist` → `docsAllowlist`); the reason names the key to use. Unset,
  the defaults still apply (`main` protected, no docs allowlist), and an
  explicit empty `protectedBranches` still protects no branch. An empty
  `docsAllowlist` entry is now a config error too: before, it was rejected
  only when the matching reached it, so `["README.md", ""]` let a README edit
  through and an unprotected branch never checked it. `PLUMBLINE_CFG` stays
  shared between the hooks: a config that also carries the boundary guard's
  `layers` and `direction` keeps working, and a key neither guard reads (such
  as a `layer` typo) blocks.

- **The branch guard reads a value that cannot be a branch name as unknown**
  ([#474](https://github.com/slopstopper/plumb-line/issues/474)). `HEAD`
  (what `git rev-parse --abbrev-ref HEAD` prints on a detached HEAD), `main `
  with a trailing space or newline, and any other value git would not accept
  as a branch name were read as a named, unprotected branch, so a code edit
  was allowed. Both twins now apply git's own rule and treat such a value as
  unknown: a code edit blocks, naming the value, and a docs-allowlisted edit
  is still allowed. **This is stricter** (owner decision): wiring that passes
  such a value now blocks code edits. The documented wiring,
  `$(git branch --show-current)`, does not produce one for a branch git's
  own commands would create; a ref written by hand (for example
  `refs/heads/-x`) can still be printed, and now blocks. The table's rows
  are cross-checked against `git check-ref-format --branch` in both twins'
  suites.
- **The JS pre-commit gate splits `PLUMBLINE_TEST_CMD` with shell-style
  quoting, as the Python twin does**
  ([#472](https://github.com/slopstopper/plumb-line/issues/472)). It split on
  whitespace, so quote characters reached the command as text. `test -n ""`
  passed `""` as two characters and **passed the gate while failing under
  quoting** (a false pass, now blocked). An unbalanced quote or a trailing
  backslash ran the command with a stray character; it now blocks, with the
  same reason as Python ("No closing quotation", "No escaped character").
  **One part is a loosening:** a correctly quoted command such as
  `sh -c "exit 0"`, which the JS gate broke apart and blocked, now runs as
  written and passes. The splitter is checked word for word against Python's
  `shlex.split`. The Python twin is unchanged.
- **The pre-commit gate's `decide()` passes a runner only when it returns
  `true`** ([#493](https://github.com/slopstopper/plumb-line/issues/493)).
  Both twins read a runner's result by truthiness, so a runner returning `1`
  or `"ok"` passed the gate, and in Python an `async` runner passed without
  ever running, because its un-awaited coroutine is truthy (the JS twin
  awaits its runners). Now, in both twins, `false` is a failure and any other
  result blocks with a reason naming the runner. A Python runner that returns
  an awaitable blocks with a reason saying the Python gate runs synchronous
  runners only. **This is stricter** for callers of the exported `decide()`
  (owner decision); the shipped CLI already returns booleans.
- **The boundary guard fails closed on input or config it cannot judge, in
  both twins** ([#471](https://github.com/slopstopper/plumb-line/issues/471)).
  This is **stricter for adopters**: wiring or a config that used to be
  ignored now blocks, with exit 2, until it is fixed. Empty stdin, `{}` or an
  unmapped host payload (`{"tool_input": {"file_path": ...}}`) has no file
  path to judge, and both twins allowed it, even where the real paths were a
  data-to-ui boundary break. A null `filePath` or `importPath` crashed the
  Python twin with exit 1 and was allowed by the JS twin. Stdin that is not
  JSON, and a `PLUMBLINE_CFG` that is not valid JSON or not an object, exited
  1, which a Claude Code hook does not treat as a block. Stdin that is not
  valid UTF-8 crashed the Python twin or was read by the locale, and the JS
  twin read it lossily and judged the mangled path. A `layer` typo was
  ignored, so no layers were checked, and any `direction` but `"downward"`
  was read as upward.
  Now every failure exits 2 with a reason starting `blocked:`, in the same
  words in both twins for every case the shared table pins. Stdin that is not
  JSON gives one reason, "stdin is not valid JSON", instead of each parser's
  own message, and the branch guard now does the same. The Python twins of
  both guards write their reasons as UTF-8, as Node does, so a non-ASCII path
  or layer reads the same under any locale (for valid text; a lone surrogate
  is still escaped differently), and read a closed stdin as empty; a closed
  stderr does not change the exit code.
  `filePath` is required: missing, empty or not a string
  blocks. `importPath` stays optional: missing or empty, there is nothing to
  judge and the edit is allowed; present but not a string, it blocks. Stdin
  is strict UTF-8 with a byte-order mark kept, and only JSON whitespace
  counts as empty, as in the branch guard (#475). Set, `PLUMBLINE_CFG` must
  be a JSON object: `layers` a non-empty array of non-empty strings,
  `direction` exactly `"downward"` or `"upward"`. The branch guard's
  `protectedBranches` and `docsAllowlist` are allowed without validation, the
  mirror of the branch guard's rule (#469), and any key neither guard reads
  blocks. Unset, the defaults still apply: no layers, so no import is judged,
  and direction downward. **Three loosenings**, for a host that treats any
  non-zero exit as a block: the JS twin with no `layers` configured crashed
  with exit 1 on every input, and now allows an import it cannot judge (no
  layers), as the Python twin did; and the Python twin under a
  `PYTHONIOENCODING` or locale that could not decode a valid non-ASCII path
  crashed with exit 1, and now judges the path; and a layer name of tens of
  thousands of characters overflowed the JS twin's pattern matching (exit 2,
  where Python judged it) and is now judged. A path ending in a newline is
  now read the same way in both twins (Python's `$` matched before it).
  **Called directly**, the exported `decide()` now blocks a missing or empty
  `filePath` in both twins (Python raised a `TypeError` on `None`); it still
  reads any `direction` other than `"downward"` as upward, since only the CLI
  validates the config.
- **Every hook blocks on an environment variable that is not valid UTF-8, in
  both twins** ([#501](https://github.com/slopstopper/plumb-line/issues/501)).
  Node turns such bytes into U+FFFD and Python kept them, so the twins read
  different values. A `PLUMBLINE_TEST_CMD` of `test \xff = <U+FFFD>` passed
  the JS gate, where both sides read as U+FFFD, and failed in Python. Now
  `PLUMBLINE_BRANCH`, `PLUMBLINE_CFG` and `PLUMBLINE_TEST_CMD` block, with exit
  2 and a reason naming the variable, when they are not valid UTF-8, judged
  from their bytes whatever the locale (Python no longer reads them through
  the locale, which under an 8-bit one made a stray byte look valid). **This
  is stricter**, including for one legitimate case: a value holding the
  replacement character U+FFFD also blocks, because that is the only form in
  which the JS twin can see bytes that were not UTF-8. Blocking invalid
  values is the owner's decision; counting U+FFFD with them follows from it,
  and such values are vanishingly rare in a branch name, config or test
  command.
- **The Python pre-commit gate keeps exit 2 with stderr closed, and writes
  its reasons as UTF-8** (v0.11.5 dogfood self-audit). The guards got this
  in #471; the gate did not, so with stderr closed (`2>&-`) a blocked commit
  exited 1, which a Claude Code hook lets through, and under
  `PYTHONIOENCODING=ascii` a non-ASCII command in the reason was escaped.
- **The branch guard's Python twin normalises paths as the JS twin does**
  ([#515](https://github.com/slopstopper/plumb-line/issues/515), found by
  the v0.11.5 dogfood self-audit). It stripped a trailing slash and read a
  backslash as a separator, so on a protected branch with `docs/` and
  `README.md` allowlisted it allowed `docs`, `docs/.`, `README.md/`,
  `docs\x.md` and `docs\..\..\etc\x.py`, a code file outside `docs/`, where
  JS blocked them. Both twins now follow Node's `path.posix.normalize`: a
  trailing slash is kept and `\` is an ordinary character (owner decision).
  **This is stricter** for the Python twin: a backslash path from a host
  that sends Windows-style paths now blocks there, as it already did in JS.
  **One narrow loosening:** a path starting with `//` now normalises to `/…`,
  as it always did in JS, so under an absolute allowlist entry such as
  `/docs/` the Python twin now allows `//docs/x.md`, which it blocked.
  The Python normaliser is checked against Node itself on 423 paths.

### Changed
- **One case table specifies the hook twins' CLIs**
  ([#475](https://github.com/slopstopper/plumb-line/issues/475)).
  `adapters/hook-cases.json` gives each case's stdin, environment and config,
  and the exit code and stderr expected; both twins' spawn tests run every row,
  under the #441 table guards. It replaces hand-mirrored spawn tests that had
  already drifted: JS tested empty stdin and Python did not, and Python tested
  a null `filePath` and JS did not. `adapters/adapter-contract.md` now states
  that `Contract version: 1` versions the stdin, environment and exit shape
  only. A behaviour change within that shape, stricter or looser, is recorded
  here, not versioned, and a change that allows something a guard used to
  block is named here as a loosening. **The first loosening** is in the
  branch-guard UTF-8 fix above: the Python twin now allows a valid
  non-ASCII docs-allowlisted path that it used to block when
  `PYTHONIOENCODING` or the locale could not decode it, or decoded it
  differently (for example under `ascii`, or a non-ASCII file entry under
  `latin-1`).
- **The clean Python example fixture propagates confidence** (v0.11.5
  release harness, owner ruling). `examples/python-data-pipeline/clean`'s
  service replaced the engine's confidence with the flat `stub_confidence`,
  so a measured "no signal" (engine 0.0) came out at 0.8, against P3. A blind
  auditor confirmed it as a violation; the fixture now returns the engine's
  confidence capped by `stub_confidence`, and two re-runs passed
  (`docs/validation-results.md`, v0.11.5).
- **`scripts/bump-version.mjs` promotes the Unreleased notes verbatim.** It
  passed them to `String.replace` as a replacement string, where `` $` ``,
  `$&`, `$'` and `$1` are patterns, so the 0.11.5 bump spliced the file
  header into an entry that contained `` `$` ``. It now uses replacer
  functions, and `scripts/test_bump_version.py` runs it on notes holding
  every pattern (found by the independent review of the release PR).

## [0.11.4] — 2026-09-26

### Changed
- **The plugin's second marketplace entry is checked at every release**
  ([#453](https://github.com/slopstopper/plumb-line/issues/453)). Users who
  install `plumb-line@slopstopper` see the entry in `slopstopper/marketplace`,
  which still described four skills and `plumb-line-method` first. It is
  corrected to match this repository's manifest in slopstopper/marketplace#2,
  and `RELEASING.md` step 8 compares the two copies.
- **CI tests Python 3.14, and the PyPI classifiers list it**
  ([#444](https://github.com/slopstopper/plumb-line/issues/444)).
  `SUPPORT.md` already promised that CI tests the newest released CPython; the
  matrix stopped at 3.13. The classifiers keep matching the matrix (#227).
- **Contributor and component docs match the code again**
  ([#444](https://github.com/slopstopper/plumb-line/issues/444)), the items the
  2026-09-25 sweep deferred.
  - `DEVELOPMENT.md` no longer states test counts that were four to six times
    stale; it lists what CI runs, names `ci.yml` as the list of record, and
    points versions at `docs/constraints.md`.
  - `ROADMAP.md` marks shipped work as shipped, places #124, #90, #127 and #130
    where GitHub has them, and drops issue counts that had mixed in PRs.
  - SPEC, PARITY, the primitives README, the adapter contract, `docs/api.md`,
    the evals README and the threat model each had a wrong cross-reference,
    count or scope claim; the Scorecard and coverage numbers are re-measured.
  - `CONTRIBUTING.md` points at the full test list and uses the maturity
    vocabulary; `docs/tracking-dialect.md` names real milestones;
    `examples/REMEDIATE-EXPECTATIONS.md`'s History says it is incomplete and
    points at `docs/validation-results.md`, the complete record.
- **`docs/dogfood.md` replaces an unrecorded claim with a recorded outside
  audit.** *Beyond the fixtures* said the auditor surfaced real issues on an
  unrelated production codebase, with nothing recorded behind it; that
  sentence is withdrawn. The section now records an outside user's audit
  (v0.3.1, 2026-07-01, from their feedback-form report): the eleven findings
  the report lists, all of which the user reports implementing, and what
  that does not show (recall, or anything about the current version).

### Fixed
- **The branch guard blocks a code edit when the branch is unknown**
  ([#449](https://github.com/slopstopper/plumb-line/issues/449)). Both twins
  read an unset `PLUMBLINE_BRANCH` as "not a protected branch" and allowed
  every edit, and an empty one (a detached HEAD) the same way. An unknown
  branch now blocks a code edit, as the pre-commit gate already blocks when its
  variable is unset; a docs-allowlisted edit is still allowed, as it is on
  every branch. **Stricter for adopters:** wiring that never set the branch was
  silently allowing everything and now blocks code edits; set it in the hook
  command, e.g. `PLUMBLINE_BRANCH="$(git branch --show-current)"`. The
  bootstrap skill and the adapter contract no longer say the guards work
  directly as git hooks; git supplies neither input, and a commit-hook wrapper
  for the branch guard is planned (#464). The guard also no longer crashes on
  input it cannot read. Stdin that was not JSON, and in the JS twin a payload
  with no `filePath` (an unmapped host payload), exited 1, which a Claude Code
  hook does not treat as a block; both twins now exit 2, and the docs say exit
  2 is what blocks. The JS twin no longer reads config keys from stdin, only
  from `PLUMBLINE_CFG`, as the contract and the Python twin already did.
  ADR-0003 is amended to match.
- **The pre-commit gate blocks when it cannot run the tests**
  ([#467](https://github.com/slopstopper/plumb-line/issues/467)). With
  `PLUMBLINE_TEST_CMD` unset both twins exited 1, and the Python twin crashed
  with exit 1 on a blank or unparseable command or one that could not be
  started. Git treats any non-zero exit as a block, but a Claude Code hook
  blocks only on exit 2, so wired there the commit went ahead. Every such case
  now exits 2 with its reason, in the same words in both twins. The boundary
  guard's exit 1 on unreadable input (#471) and the twins' different command
  splitting (#472) are filed.
- **Every conformance table now fails on what its runners do not read**
  ([#441](https://github.com/slopstopper/plumb-line/issues/441)).
  `cases.json`'s runners already failed on an unknown case field, case kind
  or table version (#369, #433); the four runners of `http-cases.json` and
  `baseline-cases.json` silently ignored all three. They now share the same
  guards (`primitives/conformance/table-guards.mjs` and its Python twin),
  each proven by a test that plants the change. ADR-0018 records it.
- **The JS example fixtures load under Node**
  ([#447](https://github.com/slopstopper/plumb-line/issues/447)).
  `js-payments-service` and `ratchet-adoption-js` declared CommonJS over ESM
  sources, so `node` could not load any of their files; ESLint parses them as
  modules, which is why the lints and CI never noticed. Both now declare
  `"type": "module"`, and a new check imports every `src/**/*.js` file of
  each JS fixture under Node, fails on a fixture laid out any other way, and
  must run in CI. No planted violation or answer key changed.
- **The JS branch guard reads only the two documented config keys; the
  wiring docs say `filePath` is repo-relative** (v0.11.4 dogfood self-audit).
  The JS CLI spread the whole `PLUMBLINE_CFG` after the branch and file path,
  so a config key named `branch` or `filePath` overrode the real one and let
  a code edit through; the Python twin already read only `protectedBranches`
  and `docsAllowlist` (and their snake_case spellings, which #469 settles).
  The spread predates this release. Separately, Claude Code passes an
  absolute file path, which never matches a directory allowlist entry, so
  wiring that passed it straight through blocked every docs edit. The bootstrap skill now says to
  strip the project root, gives a tested `jq` shim, and has Step 4 confirm a
  docs edit passes.

## [0.11.3] — 2026-09-25

### Changed
- **Remediate's conservative floor matches the project's own confidence
  type.** The #445 fix below changed the floor to the `"none"` rung, which is
  right for a plumb-line envelope but wrong for a project whose confidence
  field is a number: it would have put a string into a numeric field. The floor
  is now the lowest value in the project's own representation (`"none"` in an
  envelope, `0` in a numeric field), keeping the field's type. Found while
  preparing the 0.11.3 release harness, before it ran.
- **The skills no longer teach things the code contradicts**
  ([#445](https://github.com/slopstopper/plumb-line/issues/445)).
  - Bootstrap's vendoring route named four bundled files per language; the
    bundle has five. A vendored copy lost the baseline API.
  - Remediate's conservative floor said `confidence: 0`; confidence is a rung
    (`"none"`), and the number is `confidenceScore`. The library accepts the
    wrong form today; that is #443.
  - Bootstrap and audit suggested asserting `auditMeta(...) === []`, which is
    always false in JS.
  - Audit, remediate and adopt said the report checker was usually
    unavailable in a consumer repo. It ships inside the plugin, at
    `<plugin root>/scripts/check_report_format.py`, so "not run" is now only
    for hosts that genuinely cannot run it.
  - Bootstrap's hook contract now says the pre-commit gate reads
    `PLUMBLINE_TEST_CMD`, where it had claimed every guard reads `{filePath}`
    on stdin.
  - Bootstrap now offers the ratchet for a mid-project surface, and its
    manifest shape includes `ratchet`.
  - `scripts/test_skill_facts.py` pins four of these against the bundle and
    the code: the vendoring list, no numeric `confidence`, no JS `=== []`, and
    the checker's plugin path. The hook contract, ratchet steps and numbering
    were checked by hand and by review.
- **`docs/api.md` documents the API that ships**
  ([#445](https://github.com/slopstopper/plumb-line/issues/445)). It claimed
  to cover every export and was missing `validateEnvelope`, `stepId`, the
  whole baseline API, and the Python dataframe/array wrappers, all now
  documented. It described lineage ids as `"step-N"` (they are
  content-addressed, SPEC §4). It left `inferred` out of the STATUS order,
  `provenanceVersion` out of the envelope, and four prefixes out of
  `auditMeta`'s table. It named the Python HTTP module `http` and said
  Node ≥ 18. `scripts/test_api_reference.py` fails when a user-facing export
  has no heading, and it checks the STATUS order and in-page anchors.
- **Other user-facing docs brought up to date**
  ([#445](https://github.com/slopstopper/plumb-line/issues/445)).
  - The README said the ratchet was "current on main, unreleased"; it shipped
    in 0.11.0 and is now in Status, which again links the release write-ups.
  - ACTION.md's usage example pinned `@v0.11.0` beside a paragraph saying that
    tag did not exist yet. `bump-version.mjs` now rewrites the example at each
    release, and `check-versions.mjs` fails CI when it drifts. The rules list
    now names `PL/ratchet-invalid` and `PL/ratchet-stale`. Its maturity note
    no longer calls the planned bootstrap manifest step current.
  - SECURITY.md's supported-versions table said envelope v1; the wire version
    is 2. The version-prose gate now also recognises the `envelope vN` form it
    had missed.
  - The feedback form offered 4 of the 13 shipped parts; it now lists all 13.
  - `examples/js-payments-service/README.md` told readers to run `node --check`
    on files that fail it (the fixture has been CommonJS since #118). It now
    shows the boundary lint that CI runs, and which planted violation it
    catches.
  - `primitives/README.md`: `inferred` is back in the STATUS order, bootstrap
    wiring is `current` (the skill ships it), and `{}` is described as
    returning the `version-legacy:` advisory.
  - The provenance-lint README and code comment now say `modules` matches by
    normalized basename (#138), as the rule does. `http.mjs` states the
    package's Node floor (22). PARITY.md no longer claims `Date` header parsing.
- **The npm and PyPI pages are brought up to date and point at
  [slopstopper.org/plumb-line](https://slopstopper.org/plumb-line/)**
  ([#439](https://github.com/slopstopper/plumb-line/issues/439)). Each page is
  rebuilt on publish from the package's own README and manifest, and both had
  drifted. The PyPI page gains a Golden baseline section: the package has
  exported the baseline API since 0.11.0 and its page never said so. Its
  ADR-0013 link, which the registry could not resolve, is now absolute, and
  the `http_adapter` rename notice moves below the HTTP section. The npm
  page's Node floor matches `engines` (≥ 22, where it said ≥ 18), and its
  baseline CLI instruction is a path that runs from an install. Both pages
  now say which project they belong to, and `homepage` (npm) and
  `project_urls.Homepage` (PyPI) point at the project page.
  `scripts/test_package_pages.py` checks for repo-relative links, the Node
  floor, a page section for every public module and subpath, and the
  homepages.

- **A stored `format-validation: … — clean` line now names the checker
  version that earned it** ([#432](https://github.com/slopstopper/plumb-line/issues/432)).
  The audit, remediate and adopt skills teach
  `format-validation: scripts/check_report_format.py v<N> — clean`, with `<N>`
  copied from the checker's first output line. `check_report_format` v4
  judges every `format-validation:` line. It rejects an unfilled `v<N>`, a
  stamp newer than itself, and any line in another form (a different dash,
  trailing text, a list bullet). It prints a note, without failing, for an
  older stamp or an unstamped clean line ("checker version unrecorded"). So
  reports saved before this release still pass, and the missing provenance
  shows. This is the owner's chosen fix for 0.11.2 adding a required section
  under an unchanged `report-format: v3`: a stored verdict now carries the
  rule set it was earned under, and the report contract stays v3.

- **ADR-0018 declares plumb-line's own source-truth layer and
  layer direction** ([#434](https://github.com/slopstopper/plumb-line/issues/434)).
  Source truth is the definition: SPEC.md and the conformance tables for
  the envelope, and `reference/portable-principles.md` for the method, never
  either implementation. The layers run one way: source truth, then
  primitives, then adapters, then scripts/skills/examples. It records the
  code's existing dependencies, including the one run-time use across a
  process boundary (the Action's runner calls the baseline CLI). It marks
  what is enforced (`current`) and what is not yet (`planned`: an
  import-direction test, and case-table guards for `http-cases.json` and
  `baseline-cases.json`, GH #441). It lets dogfood audits score P1 and P2
  on this repository in full. Drafted for the owner's review and accepted
  before merge.

### Fixed
- **The JS boundary guard and pre-commit gate run when invoked through a
  symlink.** Both compared `import.meta.url` to `file://${argv[1]}` as strings,
  so a hook linked into a hooks directory never ran its body and exited 0,
  blocking nothing. They now resolve both paths with `realpath`, as
  `branch-guard` already did. Found by the v0.11.3 dogfood self-audit;
  `adapters/js/hooks/__tests__/cli-symlink.test.mjs` runs every hook direct and
  linked.
- **The Python branch guard now blocks.** `adapters/python/hooks/branch_guard.py`
  had no command-line entry point, so wired as a commit or PreToolUse hook it
  exited 0 on every edit, including code edits to a protected branch, while
  its JS twin blocked. It now reads the same stdin and `PLUMBLINE_BRANCH` /
  `PLUMBLINE_CFG` contract (camelCase keys, snake_case accepted) and exits 2
  to block. Found by the PR #446 review.
- **`check_enforcement_manifest.py` accepts a valid manifest when run from the
  consumer root.** With its default `--root .`, every relative path failed
  "must be a relative path inside the repository", so the command the
  bootstrap skill documents rejected every manifest. The Action passes an
  absolute root and was unaffected. Found while testing the bootstrap
  ratchet steps.
- The conformance verdict records the case table it was earned on
  ([#433](https://github.com/slopstopper/plumb-line/issues/433)).
  `node primitives/conformance/report.mjs` prints, and emits under
  `caseTable` in `--json`, the table's version, the sha256 of `cases.json`'s
  exact bytes, and the case count per kind. A rejected table version is
  reported on its own line and not counted as a case. `cases.json` had grown to 41
  cases under one unchanged `version`, so a stored "CONFORMANT" could not
  say which cases it passed. All three runners (`run-cases.mjs` and both
  Python suites) now fail a table version they do not model.
- `primitives/js/conformance.test.mjs` no longer interprets `cases.json` on
  its own: it turns each result of the shared `run-cases.mjs` into a named
  vitest case, so the suite, `report.mjs` and the bundle check cannot judge
  a case differently ([#430](https://github.com/slopstopper/plumb-line/issues/430)).
  Since that makes the runner's judgement load-bearing,
  `conformance-runner.test.mjs` now pins each judging branch (`expect`,
  `absent`, a missing needle, an unexpected issue) with a case that must
  fail. The runner compares by deep equality, as the Python runners always
  have, where it had compared JSON text. Test and tooling only; no package
  change.
- `python -m plumb_line_provenance.baseline` no longer prints a runpy
  `RuntimeWarning` on every call. The package imported `baseline` eagerly, so
  the module was already loaded when `-m` ran it as a script. The six baseline
  names now resolve on first use; `from plumb_line_provenance import update`,
  `import *` and `dir()` work as before. One visible difference: the
  `plumb_line_provenance.baseline` submodule is no longer bound as an
  attribute of the package until something imports it; import it
  explicitly if you reached it that way
  ([#439](https://github.com/slopstopper/plumb-line/issues/439)).
- The npm page and `docs/api.md` showed
  `derive([tagged], (r) => r.json())` for extracting a fetched body. `derive`
  is synchronous and `r.json()` returns a Promise, so that marked a Promise.
  They now read the body first, then derive:
  `const json = await unwrap(tagged).json(); derive([tagged], () => json)`.
  The same guidance in `http.mjs`'s comment is corrected too
  ([#439](https://github.com/slopstopper/plumb-line/issues/439)).
- The release workflow's test gate is now PR CI itself: `release.yml`
  calls `ci.yml` as a reusable workflow (guard → ci → publish), so a tag
  publishes only after every CI job passes at the tagged commit, including
  the Action fixture matrix. The gate had been a hand-kept copy of CI's
  steps that had drifted narrower: 0.11.2 was published with the two JS
  ratchet byte-identity tests (#412) skipped, since the release job never
  installed the fixtures' ESLint, and without the SARIF adapter suite, its
  end-to-end test, or the `scripts/` checkers. PR CI had run all of them on
  both release PRs. `examples/test_fixture_integrity.py` now pins the
  structure: `ci.yml` is callable, the publish job needs it, and no test
  step is copied back into the publish job.

## [0.11.2] — 2026-09-25

### Changed
- **The Python HTTP adapter module is now `http_adapter.py`**
  ([#171](https://github.com/slopstopper/plumb-line/issues/171)). As
  `http.py` it shadowed the standard library's `http` package whenever its
  directory was on `sys.path` (the documented flat-copy path, or a test
  runner), which broke `requests`/`httpx`. It had already hidden a test in
  this repository: CI's repo-infrastructure step skipped the fit-map
  Profile 4 (`requests`) snippet on every run from 2026-09-10, when
  `scripts/test_baseline_roundtrip.py` joined that step and put
  `primitives/python` on `sys.path` (54320a3), and now fails if it skips.
  **Installed users need no change at run time:** `plumb_line_provenance.http`
  is kept as an alias of `plumb_line_provenance.http_adapter` through 0.x
  (its fate at 1.0 is [#429](https://github.com/slopstopper/plumb-line/issues/429)),
  and the docs now show the new name. The alias is a runtime `sys.modules`
  entry, so static tools (pyright/Pylance) cannot resolve the old path;
  import `http_adapter` to keep them happy. **Flat-copy users** import `http_adapter` instead of loading
  `http.py` under a private name. The plugin bundle, which omits the
  adapter, is unaffected.
- **A destructured export's site name no longer changes when the pattern is
  reformatted** ([#413](https://github.com/slopstopper/plumb-line/issues/413)).
  `require-provenance-output` named it from the pattern's source text
  (`destructured { a }`), so a trailing comma, reordered keys or a default
  value renamed the site. The ratchet then read the reformat as a new site
  plus a stale one, although ADR-0017 accepts only a rename or a move. The
  name is now the names the pattern binds, sorted and comma-joined
  (`destructured a,b`). **One-time effect for adopters:** a ratchet that
  pinned a destructured export under the old form reports it as new plus
  stale after upgrading. Run
  `ratchet.py update --because "0.11.2 renamed destructured site names (#413)"`
  once to re-pin. Plain named and default exports are unaffected.
- **A v3 audit report must now carry the omission-pass table**
  ([#411](https://github.com/slopstopper/plumb-line/issues/411)). The audit
  skill always called the table REQUIRED, but `check_report_format` never
  checked it, so a report with no table at all could claim
  `format-validation: clean`. Checker v3 requires a table headed
  `| Output | Provenance | Confidence | Lineage | Contract | Null-expressible | Baseline |`:
  those words, in that order, one column per question (a header may go on
  to inline-name its principle), and every row the header's width with no
  blank cell. A scope with no
  output-producing units writes `No output-producing units in scope.` in
  its place. The skill now gives the literal header row. `report-format`
  stays v3. **Stricter:** a v3 report saved before this release fails the
  current checker unless it has the table; fed to `plumb-line-remediate`,
  such a report now draws checker violations (remediate warns and asks, it
  does not refuse). The committed README exemplar was
  regenerated by a fresh blind audit under the updated skill.

### Fixed
- `check_report_format` reads a principle glossary written inside a ```
  fence, the form the audit skill's own example uses. Code-span masking ate
  two of the fence's three backticks, the soft-wrap join then fused the
  glossary into one line between the leftovers, and a second mask blanked
  it, so every glossary-only principle read as "cited but not in the
  glossary". All six blind auditors in the v0.11.2 release harness hit this
  and had to unfence the glossary to pass. Stored reports that already
  passed still pass.
- The worked baseline example now fails on drift
  ([#374](https://github.com/slopstopper/plumb-line/issues/374)).
  `examples/baseline/record.mjs` and `record.py` exit non-zero on anything
  but `match`, and `examples/test_baseline_example.py` runs both against the
  committed record and against a drifted copy, so the example is a real P9
  self-check rather than a shape check. The same issue's smaller items:
  the fit-map Profile 5 snippet suites (both languages) remove the snippet's
  temp dir instead of leaking one per run; `primitives/PARITY.md` names all
  three conformance case files, including `http-cases.json`, instead of
  counting "a fourth case-kind family"; and comments now record why Python's
  baseline API uses `dir` as a parameter name and what re-attaching
  `provenanceVersion` before envelope validation does (and does not) check.
  No behaviour change to either package.
- The ratchet-adoption fixtures' byte claims are now checked
  ([#412](https://github.com/slopstopper/plumb-line/issues/412)). Both
  READMEs said `clean/.plumb-line/ratchet.json` is exactly what
  `ratchet.py update` writes and stays byte-stable on re-run, and nothing
  enforced it. `examples/test_ratchet_fixtures.py` regenerates each clean
  file with the README's own `--because` and the pinned date and compares
  bytes, re-runs `update` to check it rewrites nothing, and checks that
  `broken/` is `clean/` minus one site in the writer's own serialisation.
  CI's examples step now fails if these tests skip (the JS half needs the
  fixture's ESLint).
- `node primitives/conformance/report.mjs`, the self-certification gate and
  badge generator, now checks `expectLineageIds`
  ([#369](https://github.com/slopstopper/plumb-line/issues/369)). It had
  its own copy of the case runner, which had drifted from the bundle
  check's copy: the three content-addressed lineage-id cases passed in
  `report.mjs` whatever ids an implementation produced. The vitest and
  pytest conformance suites always checked them, so the reference
  implementations were never affected. Both scripts now import one runner,
  `primitives/conformance/run-cases.mjs`, which also fails any case field or
  top-level case kind it does not interpret; the two Python runners carry
  the same guards.
- `scripts/trigger_check.py` records the probe settings that change
  verdicts ([#400](https://github.com/slopstopper/plumb-line/issues/400)).
  Results are now `results-format: v2`, adding
  `probe: {timeout_s, max_turns}`; the turn cap is a named constant that the
  probe command reads, so the recorded value is the one used. **Stricter:**
  `--validate` refuses a v1 record, because it cannot say what the timeout
  or turn cap was, and `--timeout` must be positive so the harness never
  writes a record its validator refuses. No v1 records are committed in this
  repository. The docs
  now say the record makes verdicts consistent with their own numbers and
  names what a re-run needs, without claiming the rates themselves
  reproduce.
- SPEC §4 now describes the step-id canonical form both implementations
  actually hash ([#401](https://github.com/slopstopper/plumb-line/issues/401)).
  It said `confidenceScore` was a JSON number; both implementations encode
  the IEEE-754 double as big-endian hex, because JSON number formatting
  differs across languages. The spec also now states the join, encoding,
  absent-field and sort rules, and carries a worked example that
  `scripts/test_spec_step_id.py` checks against both implementations. A port
  written from the old text would have produced different ids. No change to
  either implementation or to any step id.

## [0.11.1] — 2026-09-20

### Changed
- **A configured ratchet with an unmeasured output surface now fails the
  job regardless of `fail-on`** ([#395](https://github.com/slopstopper/plumb-line/issues/395)).
  In 0.11.0 a typo'd or stale `outputGlobs` left the ratcheted capability
  unmeasured and the job green, with only a count in the head line to say
  so. The runner now prints one line per unmeasured capability naming it,
  why it was not measured, and its globs, and exits non-zero, the same class
  as a missing tool. Jobs with no ratchet configured are unchanged. CI's
  fixture assertion checks `unmeasured == []` so a fixture whose globs stop
  matching is caught.
- **An output-surface file the tool could not parse leaves that capability
  unmeasured** ([#392](https://github.com/slopstopper/plumb-line/issues/392)).
  A `PL/unparsed` result for a file inside `outputGlobs`, or a Python syntax
  error on one, previously left the capability `ran`, so `update` could pin a
  set computed as though the file had no sites. The capability now carries
  `unparsed surface file: <path>`; `apply` neither splits nor prunes,
  `update` and `prune` refuse, and under #395 the job fails. The
  capability's pinned sites therefore report at error level rather than as
  `known (ratchet)` notes until the file parses, which surfaces as new
  code-scanning alerts. No `--allow-unparsed` flag; fix the file. Scoped to
  `js.output` and `python.output`.

- **README opening tightened.** Three paragraphs reach "you probably want
  this if" on the first screen; the Install section is unchanged and the
  library snippet follows it under its own heading. A short "What the audit
  writes" section after "How it fits together" shows two findings from a
  blind audit of the toolserver demo's broken half, verbatim
  (the full report is committed at
  `examples/incident-toolserver/audit-2026-09-20.md`). The conformance badge
  moved into the badge row and its explanatory paragraph was cut; the
  how-to-earn-it link lives in Reference. No tooling or package change.

### Fixed
- `check_report_format` joined soft-wrapped prose before matching inline
  principle names, so `(P7 — Contracted` at the end of one line and
  `outputs)` at the start of the next no longer reads as the wrong name
  ([#397](https://github.com/slopstopper/plumb-line/issues/397)). Tables,
  fenced code and `key:` lines are never joined.
- `write_ratchet` removes its `<path>.tmp-<pid>` file if the write or the
  replace raises, so a failed write cannot leave a temp file inside
  `.plumb-line/` ([#391](https://github.com/slopstopper/plumb-line/issues/391)).
- `require-provenance-output` resolves the `[site: name]` marker through one
  `nameOf` helper. A destructured export declarator gets a stable derived
  name (`destructured { a }`, brackets rendered as parentheses so the SARIF
  assembler's marker regex can read it) instead of `default`, so it cannot
  collide with an anonymous default export in the same file
  ([#390](https://github.com/slopstopper/plumb-line/issues/390)).
- `js.boundary` reports `eslint linted no files under root` instead of the
  glob-oriented no-match note, since it lints `.` rather than globs
  ([#395](https://github.com/slopstopper/plumb-line/issues/395)).

### Added
- `examples/ratchet-adoption-js`: a planted JS fixture with an output
  surface and a ratchet, run by CI's Action matrix and the end-to-end
  fixture test, so the JS half of the ratchet (site marker, assembler
  extraction, `apply` over ESLint results) is proven through `uses: ./`
  rather than only by unit tests over recorded JSON
  ([#393](https://github.com/slopstopper/plumb-line/issues/393)).

### Internal
- `run_checks` exposes `run_capabilities`, `resolver` and `default_runner`
  as the surface `ratchet.py` consumes; `measure` takes the raw states so one
  predicate serves the reader and the writers; the unused `root` argument is
  gone ([#389](https://github.com/slopstopper/plumb-line/issues/389)).
- The runner's `FakeRunner` test double is keyed per command, so
  `js.provenance` and `js.output` can be answered differently.

## [0.11.0] — 2026-09-15

### Changed
- **Audit skill: three report-format rules stated where the checker
  enforces them.** The v0.11.0 release harness found the `plumb-line-audit`
  skill's reports drifting from the `report-format: v3` contract in three
  ways the checker (`scripts/check_report_format.py`) rejects: a title line
  above the header block, a composed `commit` value instead of one of the
  three exact literals, and bare `P#` codes in prose sections and table
  column headers. `SKILL.md` now says each rule explicitly — the header is
  the first thing in the report, `commit` is exactly one of three forms, and
  "elsewhere" means everywhere outside the glossary. Re-validated blind:
  6/6 planted-violation runs pass and 6/6 reports conform (see
  `docs/validation-results.md`, v0.11.0 record).
- **import-linter install hints pinned to the tested version; the text
  parser's upstream ask linked**
  ([#376](https://github.com/slopstopper/plumb-line/issues/376)). The
  SARIF assembler text-parses import-linter's human report (`partial`), and
  that grammar is only known good at the version CI tests (2.15). The
  `pip install import-linter` hints in ACTION.md, DEVELOPMENT.md and the
  Action's `tool-missing` note now say `==2.15`, read from one constant
  (`IMPORT_LINTER_TESTED` in `adapters/sarif/assemble.py`) that a test holds
  equal to the `requirements-test.in` pin. The machine-readable output that
  would retire the parser is requested upstream in
  [seddonym/import-linter#291](https://github.com/seddonym/import-linter/issues/291);
  ACTION.md, ADR-0016 and the parser now link it.

### Fixed
- **v0.11.0 dogfood self-audit: six prose-vs-enforcement gaps closed in
  place** (see `docs/dogfood.md`, v0.11.0 section). The README's "In CI" line
  and `reference/fit-map.md`'s closing paragraph claimed a `planned` bootstrap
  step and unobserved code-scanning ingestion as current; both now claim only
  what is `current`. `docs/constraints.md`'s canonical block omitted
  `routing-format v1`, and the exemption that let it drift in
  `scripts/check_constraints_canonical.py` gave a false reason — the line is
  now checked against the known-format constants. The toolserver demo's
  integrity tests could skip silently in CI; the existing skipped-proof guard
  now covers them. The README's toolserver transcript marked one silent cut.
  Three findings deferred as `audit-deferral` issues (#398, #399, #400) and
  one pre-existing spec note filed (#401).
- **Action step summary: the always-zero "N not enforced here" head-line
  slot is gone** ([#377](https://github.com/slopstopper/plumb-line/issues/377)).
  `run_checks.py` only ever builds states for the capabilities a manifest
  carries — an omitted capability is not run and never appears in the
  summary (adapter-contract §6) — so the head line's `not-enforced` count
  could not read anything but 0. The slot and the dead `not-enforced` state
  are removed; the head line now reads `N checks ran, N tools missing, N
  errored; N findings`. A number that never moves is a weaker signal than
  no number: it invites reading "0 not enforced" as "everything is
  enforced", which the summary has never been able to claim.

### Added
- **Provenance ratchet: legacy adoption without demanding zero**
  ([#119](https://github.com/slopstopper/plumb-line/issues/119), ROADMAP
  #26, ADR-0017). One manifest key, `"ratchet": {"file":
  ".plumb-line/ratchet.json"}`, and one command, `adapters/sarif/ratchet.py
  update --because "initial pin"`, pin every `require-provenance-output`
  site (`<file>::<symbol>`) a repo carries today. From then on the Action
  reports pinned sites as `note`-level `PL/untagged-output` results and
  fails only on **new** sites; a pinned site that disappears is a
  `PL/ratchet-stale` note until `ratchet.py prune` removes it. Growing the
  set needs a non-empty `--because`, recorded in the file's history;
  shrinking never fails and needs no reason. The runner reads the file and
  never writes it. Both lints now name their site: Python `REQ-OUTPUT`
  issues carry `symbol`; the JS rule's message ends with `[site: name]`.
  The summary gains `notes` and a `ratchet` block, and `findings` no longer
  counts notes — so `summary-format` moves to **v2**: a v1 consumer summing
  `findings` under-counts (only with a ratchet configured), and a changed
  meaning is a changed contract. Proven end to end on the new `examples/ratchet-adoption`
  fixture pair (Python); the JS marker is unit-proven at the rule and
  assembler. Not a grade: three counts, never one score.
- **GitHub Action + SARIF: the deterministic floor runs without an agent**
  ([#118](https://github.com/slopstopper/plumb-line/issues/118)). A
  composite action (`uses: slopstopper/plumb-line@<tag>`) runs whatever
  plumb-line enforcement a repo carries — boundary checks, the provenance
  lints, the output-tag rule, `baseline validate` — from an explicit
  `.plumb-line/enforcement.json` (`enforcement-format: v1`, validator
  `scripts/check_enforcement_manifest.py`), assembles one SARIF 2.1.0 log
  with a single rules catalogue (`PL/boundary`, `PL/PB1`–`PL/PB4`,
  `PL/untagged-output`, `PL/baseline-invalid`, `PL/tool-missing`,
  `PL/unparsed`), uploads it to code scanning (the upload step is the
  sha-pinned `github/codeql-action/upload-sarif`, but this repo's CI runs
  with `upload: "false"`, so ingestion of this SARIF by code scanning is
  unproven anywhere until an adopter observes it), and fails on findings
  (`fail-on: none` for incremental adoption). It ships no layers, globs or
  defaults; a missing tool is a finding, never a clean check; the step
  summary states its denominators. `provenance_lint.py` and both baseline
  CLIs gain `--json`. Exercised in this repo's CI via `uses: ./` against the
  planted fixtures. Maturity: Action `current`; import-linter text parsing
  `partial`; the bootstrap manifest step `planned` until a harness run
  proves it. ADR-0016.
- **Principle 9 ships: `baseline` library + inspection CLI** (#117). Golden
  baseline + lineage-attributed drift, in both languages:
  - Pins a derived value *with its full envelope* as a golden record
    (`update(name, marked, { because, dir })` / `update(name, marked,
    because=..., dir=...)`), so a later drift finding names which field
    moved, not just that the value did.
  - `assertBaseline` / `assert_baseline` refuses silent drift by throwing;
    accepting a new state requires a non-empty `because` on `update`.
  - Read-only inspection CLI (`baseline-cli.mjs` / `python3 -m
    plumb_line_provenance.baseline`) can `list`/`show`/`validate` baseline
    files on disk; it deliberately cannot `check` or `update` — only running
    code carries the envelope (docs/adr/0015).
  - A fourth conformance case-kind family (`baseline-cases.json`:
    `attribute`, `canonical`, `validate`) holds the two languages to the same
    behaviour, with one documented, by-design asymmetry in canonical float
    bytes.
  - Bundled into the plugin surface (`.claude-plugin/bundled`). Imported from
    the `plumb-line-provenance/baseline` subpath in JavaScript (the main entry
    stays free of `node:fs`, as with `/http`) and from the
    `plumb_line_provenance` package in Python.
  - Three deliberate omissions ship labelled `not-implemented`: cross-step
    causality, structural value diff, and float tolerance.
  - **`meta.basis` drift is now attributed**
    ([#373](https://github.com/slopstopper/plumb-line/issues/373)): `basis`
    joins the compared top-level fields in both languages, so the same value
    recomputed under a different operation label (`pricing.applyFx@v3` ->
    `@v4`) reads as drift (`meta.basis: "pricing.applyFx@v3" ->
    "pricing.applyFx@v4"`) instead of `match`. Previously the label was
    persisted in the record but ignored by `compare`. The conformance table
    also gains the `attribute` cases the #117 review found missing — lineage
    shrink, a step's `of` moving, and top-level-only drift with no step
    finding — plus two `basis` cases (moved; appeared where none was pinned),
    so both languages are held to those findings by data, not only by
    per-language unit tests.

### Changed
- **README rewritten as a funnel**
  ([#379](https://github.com/slopstopper/plumb-line/issues/379)): it now
  opens with the failure plumb-line prevents and the rule underneath it,
  then the three incidents, who needs it (as symptoms), the two layers, an
  explicit deterministic-versus-LLM split, the self-audit as a headline, and
  what plumb-line does not claim, before install and reference. Mechanism
  (envelope fields, adapters, spec and conformance detail) moves to a
  reference section that links into `primitives/README.md`, `SPEC.md` and
  `ACTION.md`. Badges sit where their claim is discussed: version, CI and
  license at the top, the OpenSSF and Socket badges under Security, the
  decorative ones gone. A second pass ([#381](https://github.com/slopstopper/plumb-line/pull/381))
  made it show rather than tell: install moved up under the example, the
  toolserver incident demo's real output without and with provenance, the
  three incidents as a table, a diagram of the two layers, and the
  release-harness and dogfood results told in plain words with links to
  the records. One claim changed maturity, upward and on evidence:
  the golden-baseline CLI (#117, closed 2026-09-11) moves from the planned
  list to current on `main`. The rest of the Status paragraph is the same set
  of `current` facts in fewer words. Repo description and topics
  refreshed to match. `ROADMAP.md`'s milestone list caught up with the
  third renumber ([#378](https://github.com/slopstopper/plumb-line/issues/378)):
  v0.10.0 shipped as *Pay down the ledger*, so *Honest over time* is v0.11.0
  and *Refuse and explain* is v0.12.0, as the GitHub milestones already said.
- **Node floor raised to 22** (`engines.node >= 22`; CI tests Node 22 and 24).
  Node 20 reached end-of-life on 2026-04-30, so the raise is the SUPPORT.md
  calendar rule firing, with a toolchain floor arriving at the same time:
  vitest 5 (the test runner in both JS packages) requires Node 22, and its
  4-to-5 major had been sitting in four failing Dependabot PRs. Breaking for
  anyone running the published package on Node 20 — pre-1.0 that rides a
  minor, per RELEASING.md. `vitest` and `@vitest/coverage-v8` are now a
  Dependabot group in both npm directories: they pin each other exactly, so
  split PRs can never pass `npm ci` (the codeql-action precedent, applied to
  npm). No wire-format or API change.
- **`require-provenance-output` no longer advertises options it never used**
  ([#212](https://github.com/slopstopper/plumb-line/issues/212)). The rule
  collected primitive imports into a "tagged" class that nothing read, so its
  `modules`/`tracked` options — and the whole import pass — had no effect on
  any lint verdict; a mutation disabling primitive-source matching left all
  74 `adapters/js` tests green. (The one behaviour the Python parameters did
  have, a `ValueError` on an unknown `extra_tracked` role, becomes a
  `TypeError` for the removed parameter itself.) The rule's verdict is expression shape alone (a call is never a
  binary expression), and it now says so: the dead pass is removed, the
  rule's schema is empty, and `check_outputs(source, filename)` on the Python
  side drops `extra_modules`/`extra_tracked` the same way. Behaviour is
  unchanged; a config that passed those options to **this** rule now fails
  ESLint schema validation instead of silently doing nothing.
  `no-provenance-bypass` genuinely uses tracking and keeps its options.
  Adapters only (not a published package).

### Fixed
- **The content-language flagger sees across hard wraps**
  ([#316](https://github.com/slopstopper/plumb-line/issues/316)).
  `scripts/check_content_language.py` matched per physical line, so a banned
  construction split by a wrap ("verified by import, / not by execution" in
  the published 0.9.0 piece) was invisible, and the test suite pinned that
  piece flag-free, enshrining the miss. It now matches per paragraph with
  wraps kept as newlines — no pattern text changed, since each already
  crosses whitespace; the emoji-header pattern gained `re.M` so a heading
  is still a line start — and reports the line the match starts on with every spanned
  line in the shown text. The 0.9.0 piece is re-pinned as exactly its one
  recorded keep (it predates the 2026-08-18 bare-contrast ruling and stays
  as a dated artifact); the 0.10.0 piece is pinned flag-free. The TEMPLATE's
  declared limit is closed. Docs-routine tooling only.
- **`trigger_check.py` results are a contracted measurement record**
  ([#317](https://github.com/slopstopper/plumb-line/issues/317)). The pass
  threshold was a named constant, neither injectable nor recorded in the
  results its verdicts derived from, and the stored JSON had no format
  version or validator while its sibling stored shapes carry both. Now:
  `--threshold` (default 0.5, must be in (0, 1]) is stamped into the file
  with the per-tier run counts; the payload opens with `results-format: v1`;
  and `--validate <results.json>` checks the shape and re-derives every
  row's pass from its rate, the stamped threshold and its expectation, plus
  the summary count, so a stored verdict is reproducible rather than
  asserted. Nine new cases. Measurement tooling only.
- **The plugin bundle is checked against the primitive's published surface**
  ([#157](https://github.com/slopstopper/plumb-line/issues/157)).
  `scripts/check-bundle-sync.mjs` byte-compared a hand-enumerated list of
  (source, bundled) pairs and nothing compared that list to what the package
  ships, so a new standalone module would have been silently un-bundled. The
  pairs are now derived from one manifest that names the bundled modules and
  the excluded ones with a recorded reason (the `http` adapters and the
  numpy/pandas extras: the bundle is the dependency-free core), and every run
  asserts published = bundled + excluded in both languages (JS from
  `package.json` `files`; Python from the flat packaged directory), fails on
  a manifest entry the package no longer publishes, and fails on an orphan
  under the bundled tree. The success line states the denominators. Seven
  cases in `scripts/test_bundle_sync.py` run the script in miniature repos.
  The related duplication between `check-bundle-conformance.mjs` and
  `conformance/report.mjs` that #157 folded in is not addressed here and is
  re-filed on its own. No package, plugin, or wire-format change.
- **The shipped ESLint template is proven to fire `no-provenance-bypass`, not
  just to register it** ([#246](https://github.com/slopstopper/plumb-line/issues/246)).
  The template integration test proved the config loads and that the output
  rule fires through it, but never linted a bypass violation through the
  installed template — the rule whose breakage motivated the test. Two cases
  added: a PB1 laundering pattern inside the filled `__GLOBS__` yields exactly
  one `plumb-line/no-provenance-bypass` message, and the same code outside
  those globs yields none. Test-only; no package, plugin, or wire-format
  change.
- **The report header can say "not a repository"**
  ([#315](https://github.com/slopstopper/plumb-line/issues/315)). The
  `commit:` field admitted a git SHA or `working tree (uncommitted)` and
  nothing else, so an auditor scoping a staged fixture outside any repo
  (the 2026-08-19 harness blind run) had to choose between implying a repo
  and failing validation — a real state with no legal expression. The
  literal `no repository (not version-controlled)` is now legal in
  `check_report_format.py` and stated in both header templates; the
  rejection message names all three forms; a parity test pins the
  templates to the checker's literals. Contract widening only, no report
  that validated before fails now. No package, plugin, or wire-format
  change.
- **`check_report_format.py` hardened against its own v0.8.0 findings**
  ([#245](https://github.com/slopstopper/plumb-line/issues/245): #220, #221,
  #222, #223). The validator that makes the report contracts enforceable had
  four gaps the dogfood audit found in it. `principles-revision` is now
  compared to the revision `reference/portable-principles.md` declares, so a
  report cannot name a ruleset state that never existed, ahead or behind
  (#220). Every run opens with a provenance line — checker version, the
  contract versions it models, the ruleset revision it compared against — so
  the output the release harness stores as gate evidence carries its own
  conditions (#221; `CHECKER_VERSION` is now `2`, bumped when the rules
  change). The record's `Class` column is validated against the remediate
  skill's Mechanical/Judgment vocabulary, any casing, like its `Action`
  sibling (#222). The six lists the checker copies from the SKILL files stay
  as constants — the checker remains stdlib-only and runnable without
  `skills/` — but each is now pinned by a test that parses the SKILL file and
  fails on disagreement, and the docstring says so instead of claiming the
  opposite (#223). Seventeen new cases. No package, plugin, or wire-format
  change.
- **The "aging pins surface in the sweep" claim is pinned to what the digest
  actually documents** ([#250](https://github.com/slopstopper/plumb-line/issues/250)).
  `docs/constraints.md` asserted digest behaviour nothing verified. The
  paragraph now cites `recursive-spine-digest`'s "stale constraints pins"
  sweep item (recursive-spine 0.10.0) and states its two limits: it is an
  instruction to the sweeping agent, not a test this repo runs, and it
  covers only docs attached to still-open issues, so a stale pin in a
  merged doc surfaces nowhere until that doc is next edited. Docs only.
- **The constraints drift gate states its denominator, and reads past the
  fenced example** ([#249](https://github.com/slopstopper/plumb-line/issues/249)).
  `scripts/check-constraints-drift.sh` exited 0 with no output whether it
  had verified every copy or found nothing to verify, so a marker rename or
  a moved canonical file would have turned it into a silent no-op. Every run
  now ends with `DRIFT-GATE: N copies checked, M drifted`, and a canonical
  file with no readable block fails outright. Writing the gate's first tests
  found a second, worse defect: since the worked example of the marker
  format was fenced above the real block, the gate's block extractor took
  the *example* for the canonical block, so any genuine copy would have
  failed with `...the copied block...` as the expected text. Zero copies
  existed, so CI never showed it. Block extraction is now fence-aware on
  both sides. Seven cases in `scripts/test_constraints_drift.py`, run
  against throwaway git repos. No package, plugin, or wire-format change.
- **`docs/constraints.md` is now held to the repo it describes**
  ([#248](https://github.com/slopstopper/plumb-line/issues/248)). The drift
  gate checked every downstream *copy* of the constraints block against the
  canonical file, but nothing checked the canonical file against the code:
  the 0.10.0 release moved the manifests and the block kept stating 0.9.0
  with every gate green. `scripts/check_constraints_canonical.py` (in the
  `versions` CI job) parses the nine machine-readable lines — release
  version, `PROVENANCE_VERSION`, package name, license, both floors, both
  CI matrices, and the report contracts (against the validator's
  `KNOWN_REPORT_VERSIONS`, `KNOWN_REMEDIATION_VERSIONS` and
  `KNOWN_ROUTING_VERSIONS`) — and compares each to its source; a line it
  cannot find is a finding, not a pass, and each run prints what it checked
  and names what it cannot (the two lines that state a discipline rather
  than a value). `bump-version`
  now rewrites the release line alongside the manifests. No package, plugin,
  or wire-format change.

## [0.10.0] — 2026-08-19

### Added
- **Release-to-content routine**
  ([#255](https://github.com/slopstopper/plumb-line/issues/255), first child
  of the outreach engine #260): on every published release,
  `.github/workflows/release-content.yml` opens a "content draft due" issue;
  the draft is written in-session from shipped artifacts, passes the four
  gates in `docs/content/TEMPLATE.md` (plumb-line-audit, the language
  flagger `scripts/check_content_language.py` — a flagger by recorded
  decision, not a CI gate — the owner-approved disclosure block, and the
  ≤4/month cap), and publishes to `docs/content/`. Ships with the first
  worked example, drafted from the v0.9.0 release, edited and approved by
  the owner.
- **`routing-format: v1` — the adopt skill's output gets its contract**
  ([#269](https://github.com/slopstopper/plumb-line/issues/269)): a
  deliberately light shape for the routing report — header, denominator
  line, both surface sections, a fit verdict from a closed vocabulary with
  cited evidence, and a handoff line — validated by
  `scripts/check_report_format.py`, which now models its third format. The
  audit and remediate siblings already had contracts; this was the one
  public skill output without one.
- **Portable entry point: run the skills without Claude**
  ([#303](https://github.com/slopstopper/plumb-line/issues/303) slice 1 /
  [#312](https://github.com/slopstopper/plumb-line/issues/312)):
  `portable/README.md` hands any capable coding agent the audit method
  directly — required reading, a host-substitution table, the report
  contract and its stdlib checker, and the prove-a-host blind protocol.
  Host-neutral by design is `current`; the measured non-Claude pass is
  `planned` ([#313](https://github.com/slopstopper/plumb-line/issues/313)).
- **Executable guard for the fit-map's JS snippets**
  ([#265](https://github.com/slopstopper/plumb-line/issues/265)): the
  ```` ```js ```` blocks in `reference/fit-map.md` now run against
  `primitives/js` in CI, mirroring the Python guard from #262 — canonical
  examples in both languages can no longer rot silently.

### Fixed
- **Audit skill: the format verdict is earned, never asserted**
  ([#293](https://github.com/slopstopper/plumb-line/issues/293)): one of six
  blind-validation runs printed `format-validation: — clean` over a report
  the checker fails, after its orchestration blocked the temp-file step the
  self-check needs. The skill now defines the clean marker as
  execution-earned — any obstacle is the `not run (<reason>)` case — and
  pins the omission-table's inline-named form with a worked cell (the
  observed drift).
- **`bump-version.mjs` syncs `package-lock.json`; `check-versions.mjs`
  gates it** ([#268](https://github.com/slopstopper/plumb-line/issues/268)):
  the 0.8.1 bump left the lock a version behind until an unrelated
  `npm install` absorbed the drift; the bump now writes the lock's two
  package-self fields and every PR checks all five version fields agree.
- **Bootstrap actually installs the provenance lint, and Step 4c edits the
  right file** ([#214](https://github.com/slopstopper/plumb-line/issues/214),
  [#228](https://github.com/slopstopper/plumb-line/issues/228)): the
  `no-provenance-bypass` config had never been wired by any bootstrap step —
  Step 4b's accepted branch now copies `provenance-lint/` and the template
  into the target repo and fills `files: __GLOBS__` (code line, never the
  comments); Step 4c always resolves `__OUTPUT_GLOBS__` (filled or removed)
  against the installed copy, never the shipped template — so a followed
  bootstrap leaves no path to the declined-path `ReferenceError` (the removal
  recipe is test-pinned; the step ordering is instructed, and the skill text
  is what the blind harness scores); the impossible Python second-gate-runner
  instruction became the library-API check riding the project's test command.

### Changed
- **SUPPORT.md gains the Node floor policy; stale skill counts swept**
  ([#270](https://github.com/slopstopper/plumb-line/issues/270),
  [#267](https://github.com/slopstopper/plumb-line/issues/267)): Node gets
  the same not-EOL rule as Python plus the tested-floor addition from #233
  (the supported floor is never claimed below what CI exercises; current
  floor Node 20); live surfaces that still said "three skills" now say five
  or go count-free.
- **HTTP adapters: an unreadable `Age` header degrades confidence instead of
  reading as absent**
  ([#208](https://github.com/slopstopper/plumb-line/issues/208), ADR-0014):
  a 2xx with an `Age` present but rejected by the shared decimal pattern now
  classifies `real`/`medium` in both languages (was `real`/`high`). A signal
  the adapter can see but cannot read is a statement about its uncertainty,
  never evidence of freshness. Absent `Age` and readable `Age: 0` still
  classify `high`; `source` is untouched. Behaviour change to the published
  packages (pre-1.0 breaking → minor); nine `http-cases.json` rows flip.
- **Audit: a fractional `provenanceVersion` is `version-malformed`, not
  comparable** ([#216](https://github.com/slopstopper/plumb-line/issues/216)):
  SPEC §5b carries an integer, so `1.5` no longer reads as "predates version
  2" and `2.5` no longer reads as a future version — both now report
  `version-malformed: provenance version is not an integer`, in both
  languages. Integrality is judged on the value (JSON has no int/float
  distinction), so `2.0` remains a valid current version. Audit-vocabulary
  change only; no wire-format bump.
- **Audit: an envelope in a dict subclass / null-prototype object reports
  `non-plain meta`, not `missing meta`**
  ([#209](https://github.com/slopstopper/plumb-line/issues/209)): a populated
  `OrderedDict` (json's `object_pairs_hook`) or null-prototype object
  (pollution-safe JSON parsers) holds an envelope in the wrong container;
  calling it missing named the wrong problem and hid the real findings. The
  new diagnostic names the fix (`dict(meta)` / `{...meta}`); `Map`/`Date`/
  class instances still read `missing meta` in both languages. Third
  audit-vocabulary token this cycle, per the #209 decision; no wire bump.

## [0.9.0] — 2026-08-15

### Changed
- **README + marketplace listing positioning pass**
  ([#258](https://github.com/slopstopper/plumb-line/issues/258)): the lead
  now frames the funnel — skills as the front door, the primitive as the
  differentiated core, neither demoted — and leads with the full
  collision-aware identity ("plumb-line provenance"; unrelated "plumbline"
  projects exist in the same channels). The fit map is linked as the answer
  to "do I need the run-time half?". Listing copy (plugin.json,
  marketplace.json) points newcomers at `plumb-line-adopt` first. The copy
  was audited by `plumb-line-audit` before commit; its three findings (a
  "review-time" mislabel on the adopt skill and two zero-install universals
  that overstated bootstrap) were fixed in the same pass.

### Added
- **Executable guard for fit-map snippets**
  ([#262](https://github.com/slopstopper/plumb-line/issues/262), from the
  PR #261 review): `scripts/test_fit_map_snippets.py` extracts every
  ```` ```python ```` block from `reference/fit-map.md` and runs it against
  `primitives/python` under the published import name, with per-snippet
  postconditions asserting what the surrounding prose claims (taint on the
  fallback path, weakest-confidence propagation, recorded-taint-audits-clean,
  fresh-2xx classification). A snippet without a matching prelude — or a
  prelude whose marker no longer matches — fails loudly (the #249 lesson:
  zero-found must not look like verified-clean), and a self-test pins that
  the harness catches the review's original defect class. Wired into the
  repo-infrastructure checkers CI step.
- **#176 — `plumb-line-adopt`, the adoption concierge skill.** A fifth
  skill answering "what would I use plumb-line on, here?": it scans the
  invoking repository read-only, asks at most three questions, then routes
  across both surfaces — which skills to run in what order, and whether
  the run-time primitives fit, showing the smallest useful integration
  adapted to the builder's own code (HTTP taggers, dataframe adapters, or
  plain `mark`/`derive`). Non-fit is a first-class outcome: repositories
  matching the anti-profile are told plainly they do not need the
  primitives. The fit knowledge lives in a new canonical
  `reference/fit-map.md` (four codebase profiles + the anti-profile, each
  with signals, failure mode, smallest integration, and what the audit
  catches afterwards) — the skill refuses to route from memory if the file
  is missing, and the README links the fit map directly (the
  substance of [#252](https://github.com/slopstopper/plumb-line/issues/252)).

### Changed
- **Node floor raised to `engines.node >= 20`**
  ([#233](https://github.com/slopstopper/plumb-line/issues/233)) — a
  supported-runtime change, hence a minor. The published `>= 16` claim was
  partly false (the `./http` subpath needs native `fetch`, Node ≥ 18) and
  untestable (vitest 4 cannot run below Node 20), so the floor rises to the
  lowest version CI can exercise. The CI matrix now tests Node 20 and 22, so
  the floor itself is exercised — matching the Python pair — and
  `docs/constraints.md` records the resolution.

## [0.8.1] — 2026-08-14

### Fixed
- **Every claim in the v0.8.1 outbox now has enforcement behind it**
  (the milestone's four issues, all found by the v0.8.0 dogfood self-audit):
  - The `./http` subpath's four public exports (`parseAge`,
    `classifyResponse`, `tagResponse`, `taggedFetch` — one more than the
    issue counted) are documented in `docs/api.md`, and `parseAge` parity is
    table-driven: a new `parseAge` section in
    `primitives/conformance/http-cases.json` (27 cases, hostile Unicode
    headers included) drives both languages' unit tests, replacing a
    hand-mirrored list held in sync by a comment
    ([#224](https://github.com/slopstopper/plumb-line/issues/224)).
  - The JSON.parse half of the huge-integer-version parity claim
    (`JSON.parse` of a 400-digit literal → `Infinity` → `version-malformed`)
    is pinned by a JS unit test instead of living only in a Python docstring
    ([#225](https://github.com/slopstopper/plumb-line/issues/225)).
  - The two adapter test comments claiming a defect was "tracked" now name
    their issues (#212 and the newly filed
    [#246](https://github.com/slopstopper/plumb-line/issues/246))
    ([#226](https://github.com/slopstopper/plumb-line/issues/226)).
  - CI tests Python 3.12, so every version the `pyproject` classifiers
    advertise runs the suite
    ([#227](https://github.com/slopstopper/plumb-line/issues/227)).

  The fifth original issue — the `engines.node >= 16` floor CI never tests
  ([#233](https://github.com/slopstopper/plumb-line/issues/233)) — moved to
  v0.9.0: assessment showed the only honest resolution is raising the floor
  (the `./http` subpath needs Node 18+ for native `fetch`, and vitest 4
  cannot run below Node 20), and a supported-runtime change is a minor, not
  a patch.
- **`classifyResponse` docs match the code, cache-signal scope included**
  (from the pre-merge review of the above): cache signals are consulted only
  inside the 2xx branch — a 404 with `Age: 60` stays `unavailable`/`none`,
  now pinned by a conformance row; header-lookup case-insensitivity is
  qualified (the `.get` path delegates casing to the object); and the Python
  taggers' `response.from_cache` attribute sniff is documented.

### Added
- **The recursive-spine tracking convention is stamped on this repo**
  ([#215](https://github.com/slopstopper/plumb-line/issues/215)). plumb-line
  originated the deferral-label discipline the convention later generalised,
  but was never formally stamped — so `recursive-spine-digest` could not run
  its convention checks and `recursive-spine-pollinate` had no recorded hive
  config. Adds `docs/tracking-dialect.md` (the dialect note: modules, local
  label conventions, the deferral outbox rule, board coordinates, and what
  was *not* stamped and why), a committed `AGENTS.md` carrying the tracking
  section, and `work-item` / `deferral` issue templates plus a PR template
  that cites the record. Labels: `gap` and `inherited-debt` added;
  `audit-deferral` broadened from audit-only findings to any postponement,
  per principle 3. No package, plugin, or wire-format change.

  Two gaps found and filed rather than papered over: the Spine board had no
  auto-add workflow and had silently drifted to 15 of 41 open issues
  ([#230](https://github.com/slopstopper/plumb-line/issues/230), backfilled
  to 41/41), and `feedback.yml` referenced a `feedback` label that did not
  exist, which GitHub would have dropped silently on the first real report
  ([#231](https://github.com/slopstopper/plumb-line/issues/231), fixed —
  the defect was latent, with zero issues ever filed through the form, so
  no backfill was needed).
- **`docs/constraints.md` and a drift gate for copies of it**
  ([#215](https://github.com/slopstopper/plumb-line/issues/215)). The
  repo's exact-valued constraints — the three-manifest release version,
  `PROVENANCE_VERSION`, the Python and Node floors, the report contracts,
  the package name — now have one canonical home. Downstream docs copy the
  block under a sha-pinned provenance line, and
  `scripts/check-constraints-drift.sh` fails any copy that does not match
  this file at its pinned sha. Sha-pinning keeps merged docs green as
  constraints evolve; a stale-but-consistent pin passes CI and surfaces in
  the digest instead. Wired as one step in the existing `versions` job,
  whose checkout moves to `fetch-depth: 0`.
  `scripts/check_version_prose.py` is the narrower ancestor of the same
  idea and is unchanged — the two check different things.

  The file records the Node floor disagreement rather than flattening it:
  `engines.node >= 16` is published while CI tests Node 20 only, so 16–19
  are supported-by-declaration and unverified-by-test.
- **`AGENTS.md` extended into the repo's rules codex.** Adds a map of
  which document holds what, four load-bearing warnings an agent gets
  wrong by default (no root test command; parity is the invariant; this
  repo is held to its own principles; failing test first), a moments map,
  and two working conventions this repo proved and had never adopted
  itself — the independent review layer (from #213) and the
  `## Decisions needed` block. It points rather than copies: restating
  values already in `CONTRIBUTING.md`, `DEVELOPMENT.md`, `RELEASING.md`,
  `docs/api.md` or `primitives/PARITY.md` would create the second source
  of truth this project exists to prevent.

## [0.8.0] — 2026-08-11

### Added
- **`scripts/check_report_format.py` — the report contract finally has a
  validator** ([#139](https://github.com/slopstopper/plumb-line/issues/139)). P7
  (Contracted outputs) names three parts: a version constant, a canonical key
  list, and a validator. `report-format` shipped the first two in v0.4.0 and the
  third never arrived — so every "no format FAILs" line recorded in
  `validation-results.md` across six release runs was a human reading the report
  and deciding. The checker validates both contracts (`report-format` v1–v3 and
  `remediation-format` v1): header keys and their order, known contract version,
  `YYYY-MM-DD` date, git-SHA-or-`working tree` commit, exact findings/record
  table columns, remediate's Action vocabulary, inline-named principles whose
  names match the ruleset, every cited principle present in the glossary, and the
  coverage map with its no-completeness caveat. Principle names are read from
  `reference/portable-principles.md` rather than hardcoded — a second copy of the
  ruleset inside the checker is the drift P9 warns about. Wired into the release
  harness, and both skills now use it: `plumb-line-audit` validates its own
  report before emitting, `plumb-line-remediate` validates the report it
  consumes. Where the checker is unreachable, the skills say the report was not
  mechanically validated rather than implying it was.

  The checker models the contract's own history rather than one snapshot of it:
  the glossary and canonical findings table arrived in v2 and the coverage map in
  v3, so a stored v1 report is not failed for lacking parts its contract never
  had. Bootstrap reports — which share the v3 header block and deliberately no
  more — are recognised by their `adapter:` key and checked on the header alone.

- **`require-provenance-output` is now visible on the onboarding path**
  ([#164](https://github.com/slopstopper/plumb-line/issues/164)). The rule shipped
  in 0.7.1 but was invisible to `plumb-line-bootstrap`, so a user on the
  recommended path would never learn it existed. The template now carries an
  `__OUTPUT_GLOBS__` block for the declared surface (ADR-0011), bootstrap gains
  **Step 4c** offering it — opt-in, and only after the Step 4b primitive offer was
  accepted, since with no primitive in the project every trust-bearing function
  returns raw and the rule would fire across the surface on day one — and the
  root README, adapter contract, and `plumb-line-remediate` name it.

  **Scope, stated honestly:** this makes the rule *discoverable and documented*,
  not *installed*. A retrospective review found that no bootstrap step copies the
  provenance ESLint config into a target repo at all — `__GLOBS__` has never been
  filled by any step, predating this change — so Step 4c currently describes an
  offer the skill cannot yet carry out. Tracked as
  [#214](https://github.com/slopstopper/plumb-line/issues/214); wiring the rule is
  manual until it lands.

### Changed
- **Minimum Python is now 3.11** (was 3.8; 3.9/3.10 are EOL or near-EOL). Adopted
  an EOL-tracking [support policy](SUPPORT.md): the floor follows Python's EOL
  calendar rather than whatever a dependency last dropped. This collapses the
  `requirements-test.txt` universal py3.9/≥3.10 lock split into a single flat
  hashed lock, so the recurring per-cycle lock reconciliation (and the
  `check-lock-sync` guard + pip Dependabot special-casing) is gone; held test-dep
  bumps (pytest 9, import-linter 2.13, ruff 0.15.22, build 1.5.0) are taken. The
  **runtime library API is unchanged** — this only moves the supported/tested
  interpreter floor. `PROVENANCE_VERSION` stays `2`.
- **Audit gains a `version-malformed:` advisory, and two cross-language
  divergences are closed** — the parity batch
  ([#156](https://github.com/slopstopper/plumb-line/issues/156),
  [#165](https://github.com/slopstopper/plumb-line/issues/165),
  [#172](https://github.com/slopstopper/plumb-line/issues/172)). `PROVENANCE_VERSION`
  is unchanged — the envelope shape did not move, only what the checker says about
  a malformed one.
  - **`version-malformed:` (new advisory).** A `provenanceVersion` that is present
    but not a finite number (`"2"`, `null`, `[]`, `{}`, `true`) previously passed
    audit **silently** in both languages. It now gets its own advisory rather than
    reusing `version-legacy:` — an envelope holding `[]` predates nothing, so
    calling it legacy asserted something false. Absent still means legacy.
  - **Divergence closed (#156).** With an explicit `null` version, JS returned `[]`
    and Python returned `['version-legacy: …']` — the issue had recorded parity as
    holding here, which was wrong. Python now uses an explicit sentinel so an absent
    key and a present `null` are distinguishable, as they already were in JS. Pinned
    by five new `cases.json` rows.
  - **Divergence closed (#172).** `Age: 0x10` marked a response cached in JS
    (`Number("0x10")` is 16) but not in Python (`float("0x10")` raises), and
    `Age: 1_000` did the reverse. Both now parse Age as RFC 7234 decimal
    delta-seconds via an explicit pattern; hex, underscore, scientific notation and
    non-ASCII digits read as "no usable Age". **Every character class is spelled
    out in both languages** (`[0-9]` not `\d`, `[ \t]` not `\s`): Python's classes
    are Unicode-aware and JS's are not, in both directions — `\d` accepts
    Arabic-Indic digits only in Python, `\s` matches U+0085 only in Python and
    U+FEFF only in JS — so a shared-looking pattern would have swapped a coercion
    divergence for a quieter regex one. `[ \t]` is also what RFC 7230 defines OWS
    to be. Pinned by ten new `http-cases.json` rows.
- **`audit_meta` and `parse_age` are total again on hostile input** (found in
  review of this change, before merge). Two regressions introduced by the fixes
  above: `math.isfinite()` on a large **int** raises `OverflowError`, breaking
  SPEC §5's requirement that the checker never raise — an envelope deserialised
  from JSON with a big integer version crashed it. And Python's `\s` matches the
  C0 separators U+001C–U+001F, which `float()` then rejects, so `Age: "\x1c60"`
  raised out of `classify_response` and the requests/httpx taggers on
  remote-controlled header bytes. Both now return an advisory / `None` as they
  should, pinned by regression tests.
- **BREAKING (Python): `audit_meta` no longer accepts `dict` subclasses**
  ([#165](https://github.com/slopstopper/plumb-line/issues/165)). It used
  `isinstance(meta, dict)`, so an `OrderedDict`, `defaultdict` or user subclass
  audited as a valid envelope — while the JS `auditMeta` prototype check rejects
  any non-plain object. The check is now `type(meta) is dict`, restoring parity;
  a subclass returns `['missing meta']`. `validate_envelope` is unaffected and
  still accepts subtypes, mirroring the deliberately looser JS `validateEnvelope`.
  Callers passing a subclass should convert with `dict(meta)`. Not encodable in
  `cases.json` (JSON has no dict-subclass literal), so it is pinned by unit tests
  in both directions.
- **The `version-malformed:` advisory now says what it actually checks.** The
  string shipped earlier in this release as `provenance version is not an
  integer`, but the branch rejects non-**finite** values — `2.5` is not an
  integer and audits as `version-future`. It now reads `provenance version is not
  a finite number`, matching `SPEC.md` and the code; both docstrings, which said
  "not a number", were corrected too, and a `cases.json` row pins
  `2.5 → version-future` in both languages so the current answer is enforced
  rather than described. The advisory is a contracted output consumers
  prefix-match, so the wording was fixed before the tag rather than deferred —
  after a release it would be a breaking change. **No behaviour changed:** no
  version value audits differently. Whether a non-integer float *should* be
  malformed at all remains open as
  [#216](https://github.com/slopstopper/plumb-line/issues/216); `SPEC.md` §5 still
  declares the field an integer, and that is now the only place the tension sits.
- **`plumb-line-remediate` now validates its own remediation record** before
  emitting it, mirroring what `plumb-line-audit` already does for its report.
  `remediation-format` had a version constant, a canonical key list, and — as of
  this release — a validator that nothing ever called: both skills ran the
  checker on their *input* only. A contract enforced on the way in and not on the
  way out is the same P7 gap [#139](https://github.com/slopstopper/plumb-line/issues/139)
  was filed for, one level down. The record's table template also gained the
  example row it never had, so the required Action rendering is shown rather than
  inferred. Found by running the release harness, not by reading the skill.

### Fixed
- **The `scripts/` test suites now run in CI.** Every other pytest step is scoped
  to a package directory, so `scripts/` was never collected — meaning the
  wire-version prose checker's tests (#160) had never run on a PR since they
  landed, and could have regressed silently. Named explicitly alongside the new
  report-format suite.
- **`eslint-provenance.template.cjs` never loaded.** The bootstrap-installable
  ESLint config did `require("./provenance-lint")`, but Node's directory-index
  resolution tries `index.js`/`.json`/`.node` and **not** `index.cjs`, so the
  config threw `MODULE_NOT_FOUND` for anyone who copied it — taking
  `no-provenance-bypass` down with it, not just the newly-wired output rule. The
  require path is now explicit to `index.cjs`. Found while adding the template's
  first integration test, which pins that it loads, resolves the plugin, and that
  the output rule fires inside its declared surface; the boundary template had
  such a test, this one did not
  ([#164](https://github.com/slopstopper/plumb-line/issues/164)). The same broken
  require was left in the plugin README's two copy-paste examples and in
  `index.cjs`'s header — corrected in
  [#213](https://github.com/slopstopper/plumb-line/pull/213).
- **`check_report_format.py` rejected reports written the way the skills render
  them.** Two false FAILs, both found by running the v0.8.0 harness rather than
  by reading the code — the checker's first contact with reports it did not
  write. (1) Both skills print the header template inside a fenced code block, so
  an agent copying it literally produced a fenced header and got `unrecognised
  report contract`, a message that never mentioned fencing; a blind auditor hit
  this live and recovered only by trial and error. (2) `plumb-line-remediate`
  names its Action vocabulary as `applied-mechanical` and its table template
  carried no example row, so both harness remediators wrote the verb backticked
  and were failed by a message that listed the rejected value among the valid
  ones. Fenced headers are now accepted, inline-code markers are stripped before
  the Action verb is matched (a verb outside the vocabulary still fails), and the
  unrecognised-contract message names the likely cause. Pinned by new cases.

  **A third defect, found in review of that fix:** the fence tolerance made the
  header parser take the *first* header it saw, so a report that quoted the
  template in a fence and then carried its own **malformed** header validated
  clean — the quoted block shadowed the real one, turning a loud failure into a
  silent pass on the release-blocking gate. A document must now carry exactly one
  `report-format:`/`remediation-format:` header line or it fails as ambiguous.
  Regression test included.
- **The blind validation harness leaked its own answer key.** The
  `js-payments-service/broken` fixture annotates each planted violation inline
  with its principle number, and `AUDIT-EXPECTATIONS.md` withheld only
  `VIOLATIONS.md`/`README.md` — so the auditor read the answers in the code it
  was being tested on, and every JS `broken/` PASS recorded through v0.7.3 was
  weaker evidence than it appeared. The protocol now requires an answer-stripped
  scratch copy with a verification step. `REMEDIATE-EXPECTATIONS.md` did strip
  annotations but matched `VIOLATION` case-sensitively, leaving the fixture's two
  lowercase annotations intact in every prior run; it now matches
  case-insensitively. Re-run answer-stripped for v0.8.0, both fixtures still
  passed — the leak had been inflating confidence, not hiding a failure.

## [0.7.3] — 2026-07-19

### Added
- **#92 (completed) — Dataframe adapters (pandas / numpy).** `PlumbDataFrame` and
  `PlumbArray` wrap a frame/array with a provenance envelope; explicit combinators
  (`plumb_concat`/`plumb_merge`/`plumb_derive`; `plumb_concatenate`/`plumb_stack`)
  run the pandas/numpy operation on the values and the existing combination law on
  the metas — so mock taint and the weakest confidence propagate and cannot be
  cleared. Ship as optional extras (`pip install "plumb-line-provenance[pandas]"`)
  with a dependency-free import surface. The user declares `source` at wrap time
  (no auto-classification); one envelope per frame. See ADR-0013. This completes
  the ecosystem-adapters milestone (#92; HTTP taggers shipped in v0.7.2).

_No wire change — `PROVENANCE_VERSION` stays `2`._

## [0.7.2] — 2026-07-15

### Added
- **#92 — HTTP ingestion adapters (requests / httpx / fetch).** Auto-tag HTTP
  responses with a provenance envelope at ingestion: `2xx fresh → real/high`,
  `2xx cached/304 → real/medium`, `4xx/5xx → unavailable/none` (`source` = origin,
  `confidence` = freshness; never `fallback`). Python `tag_requests`/`tag_httpx` +
  `tagged_get`/`tagged_httpx_get` ship as optional extras
  (`pip install "plumb-line-provenance[requests]"`) with a dependency-free
  classification core; JS `tagResponse`/`taggedFetch` ship at the
  `plumb-line-provenance/http` subpath (native `fetch`, no dependency). Cross-language
  mapping pinned by `primitives/conformance/http-cases.json`. See ADR-0012.

_No wire change — `PROVENANCE_VERSION` stays `2`._

## [0.7.1] — 2026-07-12

### Added
- **#91 — `require-provenance-output` lint (JS + Python).** Opt-out output tagging
  within a developer-declared surface: an exported (JS) / module-level (Python)
  function that returns a raw computed value not wrapped by `mark`/`derive` is
  flagged. Intraprocedural and zero-false-positive by design; silent outside the
  declared surface. See ADR-0011.

### Changed
- **#138 — lint module-matching aligned across languages.** Both `no-provenance-bypass`
  and `require-provenance-output` match the injected `modules`/`extra_modules` on
  normalized basename (extension stripped, `_` folded to `-`) in both JS and Python.
  Built-in coverage is unchanged.

### Fixed
- **#96 — `auditMeta` non-plain-object parity.** JS `auditMeta` now returns
  `["missing meta"]` for a `Map`/`Date`/class instance (previously `[]`), matching
  Python's dict-only acceptance. SPEC §5 wording extended to state the non-object case.
- **#24 — dual-import shim guarded.** The Python flat-import fallback now raises a
  clear `ImportError` if a foreign top-level `provenance.py` shadows the primitive,
  instead of silently loading the wrong module.

_No wire change — `PROVENANCE_VERSION` stays `2`._

## [0.7.0] — 2026-07-11

### Changed
- **Envelope wire format bumped to `PROVENANCE_VERSION` 2** (breaking) — the
  first wire bump since v1, batching three schema changes so the version moves
  exactly once ([ADR-0010](docs/adr/0010-wire-v2-schema-batch.md)):
  - **Content-addressed lineage step ids** — `combineProvenance` /
    `combine_provenance` no longer renumber the lineage `step-N`; each step now
    carries a `sha256:` id derived from its own fields plus its input steps' ids
    (Merkle). Ids are stable across recombination and dedupe identical
    derivations, replacing the per-combine renumbering that made a step's id
    depend on what it was later combined with
    ([#52](https://github.com/effythealien/plumb-line/issues/52)).
  - **`inferred` source rung** — the source ladder gains a seat for
    LLM/agent-produced values: `unavailable < mock < inferred < fallback <
    semiReal < derived < real`. Placed just above `mock`, so `combine` treats an
    inferred value as suspect until evidenced
    ([#116](https://github.com/effythealien/plumb-line/issues/116)).

### Added
- **Per-envelope `provenanceVersion`** — every envelope produced by
  `makeMeta` / `make_meta` (and therefore `combine`) now embeds the schema
  version. The checkers validate it with an asymmetric read policy: an
  unknown-newer version passes with a `version-future:` advisory, an
  absent/older one is accepted but flagged `version-legacy:`, and the current
  version is clean — forgiving forward, honest backward
  ([#93](https://github.com/effythealien/plumb-line/issues/93)).
- **Bundled runtime primitive** — the zero-dependency provenance modules are
  now vendored into the plugin (`.claude-plugin/bundled/primitives/`), so
  `plumb-line-bootstrap` can scaffold `mark`/`derive` into a host project with
  no separate `npm`/`pip` install. A CI drift check keeps the bundle
  byte-identical to `primitives/` and runs it against the same conformance
  suite ([#99](https://github.com/effythealien/plumb-line/issues/99)).

## [0.6.0] — 2026-07-05

### Added
- **Adopt-the-primitive offer slice** — the two skill halves of ROADMAP #6 that
  connect the plugin to the runtime library. `plumb-line-method` now names
  `plumb-line-provenance` (with the three-line `mark`/`derive` example and the
  npm/pip install) whenever a walk covers P3 or P8 — mention and suggest only,
  the skill still takes no actions
  ([#106](https://github.com/effythealien/plumb-line/issues/106)).
  `plumb-line-bootstrap` gains Step 4b: after enforcement install, one explicit
  opt-in offer to scaffold `mark`/`derive` at the call sites the interview
  surfaced (Q4 downstream values, Q8 lineage outputs), teaching the pattern at
  the first site and wiring an audits-clean test into the pre-commit gate;
  declining leaves the project untouched, and unscaffolded sites are recorded
  as `planned`
  ([#107](https://github.com/effythealien/plumb-line/issues/107)).
- **Provenance-lint injection path** (D7 deferral) — both linters can now extend
  coverage to wrapper/re-export modules without patching source: the ESLint rule
  gains `modules` (extra import sources counted as the primitive) and `tracked`
  (wrapper-name → role mapping, schema-validated) options; the Python checker
  gains matching `extra_modules` / `extra_tracked` parameters (unknown roles
  raise `ValueError` — fail loud, not silently-missing coverage). Both are
  additive: built-in coverage cannot be configured away
  ([#29](https://github.com/effythealien/plumb-line/issues/29)).
- **`plumb-line-remediate` skill** — the fourth skill closes the find→fix loop:
  it consumes an audit report (`report-format: v1`+), classifies every finding
  mechanical vs. judgment before touching anything, applies fixes one finding at
  a time with a diff shown per finding, and ends every run with a
  `remediation-format: v1` record (the remediation's own lineage). Judgment
  fixes with no builder present take the **conservative floor** — the weakest
  honest claim, never an invented middle confidence — and are flagged for
  review. The honesty guardrail from ROADMAP #11 is enforced: a fix may never
  make code less honest (clear a taint flag, invent a passing confidence,
  delete a null-result branch, silently update a baseline); when only a
  dishonest edit would satisfy a finding or gate, it is recorded as `blocked`
  with the honest paths out. Validated RED→GREEN against a new pressure
  harness, `examples/REMEDIATE-EXPECTATIONS.md`, now part of the release gate
  ([#57](https://github.com/effythealien/plumb-line/issues/57)).

### Fixed
- **`python-data-pipeline/clean` fixture parity** — the v0.6.0 release harness
  caught the Python clean fixture carrying `weights_version` only inside
  `display_text`, while the JS clean fixture propagates it structurally: a
  blind auditor correctly flagged it as a violation of the declared
  propagate-the-priors-version rule. The fixture now returns `weights_version`
  as a structured key, a fixture-integrity lock pins it, and the blind re-run
  passed with 0 confirmed violations (see `docs/validation-results.md`, 0.6.0
  record).
- **Dogfood fixes from the v0.6.0 self-audit** — README skill count in Status
  (merge artifact), method skill no longer says taint is "impossible to clear"
  (tamper-*evident*, not tamper-proof — now "no API exists to clear it"), the
  lint README states the JS-vs-Python module-matching divergence instead of
  claiming "same semantics" (alignment deferred → #138), and the remediate
  harness history now records the commit SHA + principles revision per entry.
  P7 validator for report/remediation formats deferred → #139. See
  `docs/dogfood.md`, v0.6.0 section.

## [0.5.1] — 2026-07-03

### Added
- **Audit remediation handoff** (`plumb-line-audit`) — after printing the report,
  the auditor now offers a read-only next step: hand the findings to a planning
  skill (superpowers `writing-plans` / plan mode) for a fix-plan, and, when a
  finding exposes a provenance/lineage/boundary gap, suggest `plumb-line-bootstrap`
  to wire enforcement. It applies nothing itself — mechanical fixing stays the
  planned `plumb-line-remediate` skill
  ([#88](https://github.com/effythealien/plumb-line/issues/88)).
- **Onboarding + three-skill cross-links** (`plumb-line-method`) — method now
  names `plumb-line-bootstrap` as the explicit next step, maps all three skills
  (method → bootstrap → audit), and documents the first-run flow — including that
  a marketplace plugin cannot auto-execute a skill on install, so `/method` does
  not auto-run. Bootstrap and audit gain reciprocal cross-links
  ([#89](https://github.com/effythealien/plumb-line/issues/89)).

These two themes were scoped to v0.5.0 but shipped narrower; v0.5.1 completes the
"audit you can act on" theme. See [ROADMAP.md](ROADMAP.md).

## [0.5.0] — 2026-07-03

### Added
- **Developer Certificate of Origin** — contributions are now certified under
  the [DCO](DCO) 1.1. A CI check (`.github/workflows/dco.yml`) requires a
  `Signed-off-by` trailer on every commit, and a bundled `prepare-commit-msg`
  hook (`git config core.hooksPath .githooks`) adds it automatically. Satisfies
  the OpenSSF Best Practices **silver** `dco` criterion.
- **Project governance** — `GOVERNANCE.md` documents the decision-making model,
  roles and responsibilities, and access/continuity (including the
  no-stored-secrets, OIDC-based release design), toward the OpenSSF Best
  Practices **silver** badge.
- **Enforced lint** — ESLint (JS) and Ruff (Python) now run as a CI gate;
  `npm run lint` in each JS package, `ruff check .` for Python.
- **Coverage gate** — the test suites now measure statement coverage and fail
  under 80% (currently ~96–99% on the primitives, ~96–99% on the adapters).
  Process-entry CLI glue is excluded (it is exercised by the spawn-based hook
  tests, not in-process).
- **Silver-badge gap analysis** — `docs/ossf-silver-gap-analysis.md` maps the
  project against every silver criterion with form-ready answers.

### Changed
- **Audit is now honest about its own coverage** (`report-format: v2 → v3`):
  `plumb-line-audit` emits an up-front **traversal plan** and a required
  **coverage map** — every in-scope file marked `read` / `partial` / `not-read`,
  with a count and an explicit no-completeness caveat — so a report can no longer
  imply it read the whole tree when it only sampled
  ([#87](https://github.com/effythealien/plumb-line/issues/87)). The
  `plumb-line-bootstrap` header moves to `v3` in lockstep; `principles-revision`
  stays `1` (no principle's meaning, scope, or vocabulary changed).

### Fixed
- **Audit spine calibration no longer over-claims on a deliberate stub.** An
  always-accept / always-success stub (e.g. a `submitPayment` that can only
  return `accepted: true`) on a layer that neither declares nor practices
  rejection is now reported as a `needs-review` advisory adoption gap, not a
  confirmed spine violation — matching the clean-fixture handling of P7/P9 and
  the `examples/AUDIT-EXPECTATIONS.md` answer key
  ([#101](https://github.com/effythealien/plumb-line/issues/101)).

## [0.4.1] — 2026-07-02

### Changed
- **Audit report is now legible and deterministic** (`report-format: v1 → v2`):
  a principle glossary + inline principle names (no bare `P#`) opens every report
  ([#83](https://github.com/effythealien/plumb-line/issues/83)); the findings
  section is now a single canonical table with `Path`/`Line`/`Function` split out
  and a `Suggested Fix` column, replacing the run-to-run prose/table variance
  ([#84](https://github.com/effythealien/plumb-line/issues/84)); and the
  `plumb-line-audit.md` artifact follows an **always-offer, never-auto-write**
  contract — the report always prints to chat, the file is written only on an
  explicit yes ([#85](https://github.com/effythealien/plumb-line/issues/85)). The
  bootstrap report header moves to `v2` in lockstep.
- **README** leads with the marketplace plugin install (least-friction on-ramp)
  ([#86](https://github.com/effythealien/plumb-line/issues/86)).

### Fixed
- **`auditMeta` / `audit_meta` is total and parity-clean on non-object input.**
  Python previously raised `AttributeError` on a falsy-but-not-`None` scalar
  (`0`, `''`, `False`); both languages now return `["missing meta"]` for any
  non-plain-object input (null/None, falsy scalars, strings, numbers, arrays)
  while an empty object/dict still audits clean — restoring SPEC §5 totality and
  cross-language parity. Pinned by new conformance cases.
  ([#80](https://github.com/effythealien/plumb-line/issues/80))

## [0.4.0] — 2026-07-01

### Added
- **`validateEnvelope` / `validate_envelope` — a structural field-presence
  checker** (P7), the complement to `auditMeta`. The audit checks logical
  consistency among *present* fields and tolerates absence as "unknown" (SPEC
  §2), so a structurally empty `{}` audits clean; the new validator checks that
  the four required fields (`source`, `confidence`, `derivedFromMock`, `lineage`)
  are present and well-typed. Same list-of-issue-strings shape, equally total
  (`null`/non-object yield a list, never throw). Specified in SPEC §5a; pinned by
  a `validate` case kind in the conformance suite (now run by `report.mjs` too)
  and verified in both languages. The envelope wire format is unchanged —
  `PROVENANCE_VERSION` stays `1`. Promotes the README maturity row `planned` →
  `current`. [#27](https://github.com/effythealien/plumb-line/issues/27)

### Changed
- **Audit and bootstrap reports now carry a reproducible header** (P7 + P8). Both
  `plumb-line-audit` and `plumb-line-bootstrap` reports MUST open with a
  `report-format: v1` header block — `scope`, `principles-revision`, `date`, and
  `commit` — so a stored report names exactly what was audited, against which
  rules, at which commit. `reference/portable-principles.md` gains a
  **Principles revision** stamp (starting at `1`) for the header to cite, and the
  audit harness protocol (`examples/AUDIT-EXPECTATIONS.md`) now scores a
  missing/malformed header as a format failure independent of finding accuracy.
  [#28](https://github.com/effythealien/plumb-line/issues/28)

### Documentation
- **`basis` is now documented as the operation-label convention** (P8). Lineage
  records each input's trust state but not the transformation `fn`, so two
  `derive` calls with identical inputs but different transforms produce identical
  lineage. `derive` callers who need the transform recorded SHOULD pass `basis` as
  a short, stable operation label (e.g. `"pricing.applyFx@v3"`); it stays
  advisory (the law never writes or validates it, and its absence is never an
  audit finding). Capturing `fn` identity itself remains out of scope for envelope
  schema version 1. Documented in SPEC §4, `primitives/README.md`, and the
  `derive` docstrings. [#26](https://github.com/effythealien/plumb-line/issues/26)

## [0.3.1] — 2026-07-01

### Changed
- **SPEC §1 versioning gains a self-contradiction carve-out.** Correcting a
  combination result that another normative section of the SPEC already flags as
  inconsistent (the zero-input case below: §3 said `derived`, §5 said that's
  unreproducible) is now defined as a *conformance fix*, not a breaking change,
  and MUST NOT bump `PROVENANCE_VERSION` — provided it's recorded (CHANGELOG +
  ADR) and pinned by a conformance case. `PROVENANCE_VERSION` stays `1`. See
  [ADR-0008](docs/adr/0008-zero-input-conformance-fix-no-wire-bump.md). The SPEC
  header also drops the "(stable — no breaking changes planned)" parenthetical (a
  P6 maturity over-claim).

### Fixed
- **Zero-input `combineProvenance()` no longer contradicts the audit** (P8). A
  value combined from no inputs now reports `source: "unavailable"` instead of
  `"derived"`, so it no longer trips `auditMeta`'s *unreproducible: derived value
  has no lineage* check (SPEC §3 vs §5). `SPEC.md` §3 updated; a combine case and
  an audit case pin the resolution in the conformance suite.
  [#25](https://github.com/effythealien/plumb-line/issues/25)
- **Lineage step IDs are now concurrency-safe** (P8). The module-level step
  counter is gone; each `combineProvenance` renumbers its **entire output
  lineage** from a call-local counter, so step IDs can't collide or become
  non-monotonic under worker threads, async event loops, or parallel test
  runners — and stay **unique-within-output** (SPEC §4) for every input shape,
  including combining two independently-built envelopes that each start at
  `step-1`. IDs are now a pure function of output structure, not creation order.
  `__resetStepCounter` / `reset_step_counter` are now deprecated no-ops, kept
  for import compatibility.
  [#23](https://github.com/effythealien/plumb-line/issues/23)

## [0.3.0] — 2026-06-30

### Added
- **Conformance coverage** for two checker conditions previously defined only in
  SPEC prose: *dropped taint* (§5 condition 5) and *unreproducible* (§5
  condition 6), plus null-envelope and empty-envelope cases. A new-language port
  can no longer pass the full suite while omitting these conditions.
- Skill **stop-and-report guards**: `plumb-line-audit`, `plumb-line-bootstrap`,
  and `plumb-line-method` now halt instead of falling back to training-data
  recollection when `reference/portable-principles.md` is unreadable.

### Changed
- **Python lint adapter `check()` is now self-describing** — every issue dict
  (including parse errors) carries `filename`, and `check()` accepts a
  `clean_sources` override mirroring the JS rule's `opts.sources`. **Breaking
  for the Python adapter:** callers doing exact-dict equality on `check()`
  output must account for the new `filename` key.
- `primitives/SPEC.md` status `stable` → `current` (P6 vocabulary); the
  schema-version stability claim is now a parenthetical.
- `reset_step_counter` removed from `primitives/python` `__all__` (still
  importable directly for test suites); marked test-only in JS and Python.

### Fixed
- **`plumb-line-audit` omission pass** now reliably catches missing-lineage (P8):
  the required table must give `lineage` its own column, distinct from
  `provenance`/`confidence`, and a present provenance string no longer counts as
  satisfying lineage. The `AUDIT-EXPECTATIONS.md` protocol brief now names the
  lineage contract. Found by the v0.2.0 validation re-run (3/3 blind runs missed
  the planted P8 before; 2/2 catch it after). [#31](https://github.com/effythealien/plumb-line/issues/31)

### Notes
- Source: the **v0.2.0 self-audit** (dogfooding pass, see `docs/dogfood.md`) and
  the **v0.2.0 validation re-run** (see `docs/validation-results.md`).
  Eight self-audit findings fixed there; seven deferred and tracked as issues
  [#23](https://github.com/effythealien/plumb-line/issues/23)–[#29](https://github.com/effythealien/plumb-line/issues/29).

## [0.2.0] — 2026-06-29

### Added
- Optional **numeric confidence** (`confidenceScore`, `[0,1]`) and a
  **weakest-source** field on the provenance envelope; two new audit checks
  (numeric over-claiming, source over-claim).
- A versioned **specification** (`primitives/SPEC.md`, envelope schema version 1)
  and a single cross-language **conformance suite** with a report/badge tool.
- **npm + PyPI packaging** — the primitive is published as `plumb-line-provenance`.
- A static **`no-provenance-bypass` lint** (ESLint rule for JS, stdlib-`ast`
  checker for Python) that flags provenance-bypass patterns at review time.
- **GitHub Actions CI** running the JS and Python suites on push and PR.
- **Feedback channels** — a GitHub issue form and a private (Formspree-backed)
  form served via GitHub Pages.

### Changed
- **Relicensed from MIT to Apache-2.0** (added a `NOTICE` file).
- README repositioned to lead with the run-time primitive.

### Notes
- Envelope wire format unchanged: `PROVENANCE_VERSION` stays `1`.

## [0.1.0] — 2026-06-28

### Added
- Initial release: the three Claude Code skills (`method`, `bootstrap`,
  `audit`), the run-time provenance primitive with JS/Python parity, and
  enforcement adapters (ESLint / import-linter boundaries, git hooks) for
  JavaScript/TypeScript and Python.

[Unreleased]: https://github.com/slopstopper/plumb-line/compare/v0.13.0...HEAD
[0.13.0]: https://github.com/slopstopper/plumb-line/compare/v0.12.1...v0.13.0
[0.12.1]: https://github.com/slopstopper/plumb-line/compare/v0.12.0...v0.12.1
[0.12.0]: https://github.com/slopstopper/plumb-line/compare/v0.11.5...v0.12.0
[0.11.5]: https://github.com/slopstopper/plumb-line/compare/v0.11.4...v0.11.5
[0.11.4]: https://github.com/slopstopper/plumb-line/compare/v0.11.3...v0.11.4
[0.11.3]: https://github.com/slopstopper/plumb-line/compare/v0.11.2...v0.11.3
[0.11.2]: https://github.com/slopstopper/plumb-line/compare/v0.11.1...v0.11.2
[0.11.1]: https://github.com/slopstopper/plumb-line/compare/v0.11.0...v0.11.1
[0.11.0]: https://github.com/slopstopper/plumb-line/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/slopstopper/plumb-line/compare/v0.9.0...v0.10.0
[0.9.0]: https://github.com/slopstopper/plumb-line/compare/v0.8.1...v0.9.0
[0.8.1]: https://github.com/slopstopper/plumb-line/compare/v0.8.0...v0.8.1
[0.8.0]: https://github.com/slopstopper/plumb-line/compare/v0.7.3...v0.8.0
[0.7.3]: https://github.com/effythealien/plumb-line/compare/v0.7.2...v0.7.3
[0.7.2]: https://github.com/effythealien/plumb-line/compare/v0.7.1...v0.7.2
[0.7.1]: https://github.com/effythealien/plumb-line/compare/v0.7.0...v0.7.1
[0.7.0]: https://github.com/effythealien/plumb-line/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/effythealien/plumb-line/compare/v0.5.1...v0.6.0
[0.5.1]: https://github.com/effythealien/plumb-line/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/effythealien/plumb-line/compare/v0.4.1...v0.5.0
[0.4.1]: https://github.com/effythealien/plumb-line/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/effythealien/plumb-line/compare/v0.3.1...v0.4.0
[0.3.1]: https://github.com/effythealien/plumb-line/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/effythealien/plumb-line/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/effythealien/plumb-line/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/effythealien/plumb-line/releases/tag/v0.1.0
