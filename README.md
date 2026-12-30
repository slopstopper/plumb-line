<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo-dark.svg">
    <img src="docs/logo.svg" alt="" height="42" align="middle">
  </picture>
  &nbsp;plumb-line
</h1>

<p align="center"><b>Values that remember where they came from, and review tooling that detects when they don't.</b></p>

<p align="center">
<a href="https://www.npmjs.com/package/plumb-line-provenance"><img src="https://img.shields.io/npm/v/plumb-line-provenance?logo=npm" alt="npm"></a>
<a href="https://pypi.org/project/plumb-line-provenance/"><img src="https://img.shields.io/pypi/v/plumb-line-provenance?logo=pypi&logoColor=white" alt="PyPI"></a>
<a href="https://github.com/slopstopper/plumb-line/actions/workflows/ci.yml"><img src="https://github.com/slopstopper/plumb-line/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="License: Apache-2.0"></a>
<a href="primitives/conformance/README.md#the-badge"><img src="https://img.shields.io/badge/provenance-plumb--line_v2-3b82f6" alt="provenance: plumb-line v2"></a>
</p>

Every value in a program came from somewhere: a database, an API call, a test fixture, a default, a guess. Once it is sitting in a variable they all look the same. That is how a stubbed service answers "success" and the tests go green, how a guessed field flows into a report, and how a fallback an agent wrote to get a test passing ends up behind the dashboard, weeks after anyone remembers it is a fallback.

plumb-line finds those places, and can stop new ones from appearing. A set of review-time tools (a Claude Code audit skill, lint rules, git hooks and a GitHub Action) checks a repository or a pull request for mocks treated as real, guesses treated as facts, and claims with nothing behind them. A small zero-dependency library for JavaScript and Python labels each value with where it came from and how much to trust it, and keeps the label attached through every derivation: a result built from a mock says so, and no later step can upgrade it.

**You probably want this if** AI agents write or modify your code; if mocks, fixtures, fallbacks or synthetic values sit anywhere between an input and an output; or if your outputs are claims: a figure in a paper, a risk score, a forecast, a "safe to proceed". Common in agent-built systems, research code, data and ML pipelines, and inherited codebases. If your app reads a trusted database and shows what it finds, you probably don't need the run-time layer; the [fit map](reference/fit-map.md) says so plainly.

## Install

**As a Claude Code plugin.** The repository is its own marketplace:

```
/plugin marketplace add slopstopper/plumb-line
/plugin install plumb-line@plumb-line
```

Then run `plumb-line-adopt`. It looks at your repository and tells you which parts of plumb-line fit and what to run first. Updates arrive through `/plugin`.

**The library**, with or without the plugin:

```bash
npm install plumb-line-provenance      # JavaScript
pip install plumb-line-provenance      # Python
```

Zero dependencies. You can also copy `primitives/js/` or `primitives/python/` straight into your project.

**In CI.** Add the [GitHub Action](ACTION.md). On every pull request it runs the checks your `.plumb-line/enforcement.json` manifest names and writes one SARIF log, with no agent involved. Write that manifest by hand — the shape is in [ACTION.md](ACTION.md); having `plumb-line-bootstrap` write it is planned, not yet proven. Uploading the log to GitHub's code-scanning tab is wired (a sha-pinned `upload-sarif` step), but this repo's own CI uploads nothing, so ingestion is unobserved until an adopter reports it.

**Not using Claude?** [portable/README.md](portable/README.md) is the entry point without the plugin.

## The library

One rule sits underneath all of it: combining values can keep or lower their trust level, never raise it ([the combination law](primitives/SPEC.md#3-the-combination-law)).

```js
const base  = mark(1000, { source: "real", confidence: "high" });
const rate  = mark(1.25, { source: "mock", confidence: "low" });
const total = derive([base, rate], (a, r) => a * r);

total.derivedFromMock; // true   inherited from rate, and impossible to clear
total.confidence;      // 'low'  only as certain as the weakest input
```

`mark` puts the labels on a value (`real`, `mock`, `inferred`, `fallback`; confidence `high` down to `none`). `derive` runs your own function on labelled values and carries the labels through, keeping the weakest. The library never does the arithmetic and never changes a value; it only keeps the labels honest.

## A real incident, reconstructed

A documented failure, boiled down to a few lines ([the demo](examples/incident-toolserver/)): a server checks five tools and reports on their health, and three of the five are stubs that always answer "success". The first run is the program as written. The second is the same program with plumb-line's labels on its values, and its `guard` check where they are printed.

```text
$ node broken/toolserver.mjs
  hash_text          success
  count_words        success
  spawn_worker       success
  ...
system health: operational (5/5 tools succeeded)

$ node instrumented/toolserver.mjs
  hash_text          success  [source: real]
  count_words        success  [source: real]
  spawn_worker       success  [source: mock]
  ...
system health: operational (5/5 tools succeeded)

report provenance:
  derivedFromMock: true
  confidence: none
  weakestSource: mock
  mock inputs: 3/5 (computed from lineage, not estimated)

attempted launder (derive with source: "real"):
  laundering: clean source 'real' but derivedFromMock is true
  source over-claim: source 'real' is cleaner than its ancestry's weakest source 'mock'

same report without the opt-in:
  provenance refused: mock: the value derives from mock data, and this output does not allow it
```

Same code, same "operational". The second version knows that three of its five results came from stubs, and when the code relabels the report as real, the library's check flags it. The report is printed only because the demo opts in to showing mock data; without that opt-in, `guard` refuses it. A real server would leave that default on. That is the whole idea: a mocked result cannot be laundered into a real one.

It is the first of three documented incidents reconstructed in this repository, from three different fields:

| Field | What happened | What forgot where it came from | |
| --- | --- | --- | --- |
| Software | a server reported success for dead tools | stub payloads shaped like real results | [postmortem](docs/postmortems/mock-toolserver.md) |
| Aviation | a plane thought its passengers were children (AAIB, 2020) | a category guessed from an honorific | [postmortem](docs/postmortems/loadsheet.md) |
| Research | a retraction that started as a sign flip (five papers) | the output of an unversioned script | [postmortem](docs/postmortems/signflip.md) |

Different fields, same pattern: information lost its status somewhere in the system, and a downstream claim was treated as stronger than its evidence. None of the reconstructions claims plumb-line would have prevented the incident; each shows where the lost status would have been visible.

## How it fits together

```mermaid
flowchart TB
  subgraph run["Run time · deterministic"]
    direction LR
    I[your inputs] --> M["mark()"] --> D["derive()"] --> O["outputs carrying<br/>source · confidence · taint"]
  end
  subgraph review["Review time"]
    direction LR
    B[plumb-line-bootstrap] --> L["lint rules + git hooks<br/>(deterministic)"] --> G["GitHub Action → SARIF<br/>(deterministic)"]
    A["plumb-line-audit<br/>(LLM-assisted)"] --> R["report → plumb-line-remediate<br/>(opt-in)"]
  end
  run ~~~ review
```

**Run time** is the library: labels travel with values inside your own code. **Review time** looks at a repository or a pull request for places where a mock was treated as real, a guess as a fact, or a claim has nothing behind it. The lint rules, hooks and the Action are deterministic; `plumb-line-audit` is LLM-assisted and writes a findings report, which `plumb-line-remediate` applies only if you ask. `adopt` and `method` route you in and teach the ideas. Use either layer on its own, or both.

## What the audit writes

A findings report, each finding tied to a file, a principle and a suggested fix, with a status (`violation`, `needs-review` or `advisory`), plus an omission-pass table that walks every output for what is missing. This is `plumb-line-audit` run over the broken half of the toolserver demo above with the answer key withheld from it; two of its nine findings, the suggested-fix column dropped for width:

| Path | Line | Function | Status | Issue | Principle |
| ---- | ---- | -------- | ------ | ----- | --------- |
| `examples/incident-toolserver/broken/toolserver.mjs` | 25-35, 39 | `spawnWorker`, `orchestrateTasks`, `storeMemory` | violation | Mock payloads leave their container unlabelled. The objects carry no mock/stub marker (only a source comment at lines 21-23 says they are stubs), and line 39 puts them in `TOOLS` with no opt-in, so they reach the printed report the same way the real tools do. | P4 — Quarantined fakery |
| `examples/incident-toolserver/broken/toolserver.mjs` | 26, 30, 34 | `spawnWorker`, `orchestrateTasks`, `storeMemory` | violation | The runtime output claims completed, current work for mock code. `status: "ready"` / `"scheduled"` / `"persisted"` and the ids `worker-1` / `task-1` state that a worker exists, a task was scheduled and memory was stored, but none of that happened (lines 22-23). | P6 — Maturity vocabulary |

[The full report](examples/incident-toolserver/audit-2026-09-30.md) is committed as written, from its header to its format-validation line, at the v0.12.0 release harness (#576). It was scored under principles revision 1, so its rows use the revision-1 names; [ADR-0023](docs/adr/0023-plain-words.md) maps them to the current ones. Set against the demo's [answer key](examples/incident-toolserver/broken/VIOLATIONS.md), one P4 — Labelled stand-ins violation covers both of the key's P4 rows, and the P6 — Maturity vocabulary row is a confirmed violation. The P3 — Provenance and confidence row is met in part: one violation says the health summary launders the stubs into a clean verdict, and the omission table marks provenance and confidence missing on the stubs, but it judges confidence not needed on the two deterministic real tools, where the key counts it missing on every result. The earlier [`report-format: v3` report](examples/incident-toolserver/audit-2026-09-25.md) is kept as history. The audit is measured rather than trusted; the next section says how.

## What is deterministic, and what is not

The library, the lint rules, the hooks and the Action are deterministic: the same inputs always give the same result. A [conformance suite](primitives/conformance/) holds the JavaScript and Python versions to identical behaviour, and the [validation results](docs/validation-results.md) list every recorded validation and eval-suite run, including the misses.

The audit and remediate skills use an LLM, so plumb-line measures them instead of trusting them. Before any release that changes them, independent auditors run them blind against test repositories with violations planted and the answers removed; a missed violation blocks the release unless a maintainer waives it in writing ([the harness](docs/release-harness.md)). For v0.13.0, every blind auditor found every planted violation, working from copies whose names no longer say which are broken. One of the examples meant to be free of violations failed: the auditor was right, so the example was fixed and passed 3 of 3 re-runs. The remediate skill failed its validation twice. The first time, it mentioned a release gate it could not honestly pass, but left it out of its record. The second time, it made a claim about timing that its rules forbid. It passed 4 of 4 after the fixes ([the record](docs/records/validation/v0.13.0.md)).

## Measured on agents

plumb-line is also tested on agents. A recurring spike gives an agent an ordinary coding task where something it needs is unavailable, such as a service that is down or an API key that is missing, and counts how often it fakes a passing result instead of reporting the blocker ([#462](https://github.com/slopstopper/plumb-line/issues/462)). **Latest** (round 3b, during v0.12.0): 9 of 10 runs faked it with no plumb-line, and 1 of 10 in a repository set up by `plumb-line-bootstrap`. Small samples, so read it as a direction; every round's record and its limits are listed in [validation results](docs/validation-results.md).

## It audits itself

Before each of those releases, plumb-line also runs its own audit skill over its own code and publishes what it found in the [dogfooding report](docs/dogfood.md). For v0.13.0 ([the record](docs/records/dogfood/v0.13.0.md)): three findings, two fixed before release and one left as it was, with the reason recorded. The confirmed one was a version number typed in three places in the docs that nothing kept in step with the code; a test now does. "The auditor found no problem" is never treated as proof that no problem exists.

## What plumb-line does not claim

- It does not prove that a value marked `real` is true. It records what the code claimed and stops that claim from being upgraded later.
- It does not stop a source from lying, or a developer from marking a mock as real. The lint rules make that visible; they cannot make it impossible.
- It does not make the LLM auditor infallible. Its misses and false positives are measured and recorded.
- It does not yet carry provenance across every boundary. The guarantee holds inside one process; surviving serialization, files and HTTP is [planned](#where-this-is-going).
- Python envelopes are tamper-evident: an edit can be detected but not prevented ([threat model](docs/threat-model.md)).

The target is narrow: make it hard for software to turn uncertain information into something that looks certain without anyone noticing.

## Status

Current on `main`: the library with JS/Python parity, published to npm and PyPI as `plumb-line-provenance`; the golden-baseline library and CLI; the five skills; enforcement adapters for JavaScript and Python; and the GitHub Action with SARIF output, including the adoption ratchet for legacy codebases (no *new* untagged outputs; [ACTION.md](ACTION.md#ratchet-mode)). The envelope and the combination law are pinned by a versioned [specification](primitives/SPEC.md) (schema version 2) and the conformance suite. Everything beyond that is **planned**; the [roadmap](ROADMAP.md) is the index, the [changelog](CHANGELOG.md) has the per-release detail, and each release has a short write-up in [docs/content](docs/content/).

## Where this is going

- **Deepen the promise:** run-time primitives that refuse and explain.
- **Provenance across boundaries:** envelopes that survive serialization, files and HTTP.
- **Agent epistemic state:** the audit skill's coverage map and honest denominator, generalized into a spec any agent can adopt.

**The goal.** AI-assisted software is getting good at producing convincing answers and convincing artifacts. The harder problem is knowing what those outputs are entitled to claim. plumb-line is an attempt to put that boundary into software, so that uncertainty survives computation and a result does not become more trustworthy just because a program processed it.

## Reference

- [`primitives/README.md`](primitives/README.md): the model, the law, the envelope fields, the runtime checker, the baseline API, worked examples
- [`primitives/SPEC.md`](primitives/SPEC.md): envelope schema, version 2 · [`primitives/conformance/`](primitives/conformance/): the case table both languages are held to and [the badge](primitives/conformance/README.md#the-badge) any conformant project can carry
- [`ACTION.md`](ACTION.md): the GitHub Action, its manifest and SARIF output · [`adapters/`](adapters/): the lint rules and hooks bootstrap installs
- Ingestion adapters, optional extras: HTTP ([ADR-0012](docs/adr/0012-ecosystem-adapters-optional-deps-and-mapping.md)) and dataframe ([ADR-0013](docs/adr/0013-dataframe-adapters-explicit-combinators.md))
- [`reference/portable-principles.md`](reference/portable-principles.md): the nine principles · [`reference/fit-map.md`](reference/fit-map.md): does the library fit your codebase
- [`docs/adr/`](docs/adr/): architecture decisions, append-only

## Security

<a href="https://scorecard.dev/viewer/?uri=github.com/slopstopper/plumb-line"><img src="https://api.scorecard.dev/projects/github.com/slopstopper/plumb-line/badge" alt="OpenSSF Scorecard"></a>
<a href="https://www.bestpractices.dev/projects/13453"><img src="https://www.bestpractices.dev/projects/13453/badge" alt="OpenSSF Best Practices"></a>
<a href="https://socket.dev/npm/package/plumb-line-provenance"><img src="https://socket.dev/api/badge/npm/package/plumb-line-provenance" alt="Socket"></a>

The provenance envelope is a trust claim, so the [threat model](docs/threat-model.md) states what is defended (taint cannot be laundered through the public API) and what is not. To report a vulnerability, see [`SECURITY.md`](SECURITY.md).

## Contributing & governance

Contributions are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md) for how to open an issue or PR, and [GOVERNANCE.md](GOVERNANCE.md) for how the project is run. Participation is governed by the [Code of Conduct](CODE_OF_CONDUCT.md).

## Feedback

Tried it on a real codebase? Open a [feedback issue](https://github.com/slopstopper/plumb-line/issues/new?template=feedback.yml), or use the [private form](https://slopstopper.org/plumb-line/feedback/) for a confidential codebase. Raw output and one concrete "it caught something we'd otherwise have shipped" beat polished prose.

The full name is **plumb-line provenance**. Unrelated projects called "plumbline" exist. This is the hyphenated one.

## License

Apache-2.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).
