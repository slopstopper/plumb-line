# Architecture Decision Records

This directory records the **durable decisions** behind plumb-line — what was
chosen, why, and what it costs — so a future reader (or contributor) can
understand the shape of the project without reconstructing it from the code.

ADRs are the published record. The rougher working notes that produced them —
design specs and implementation plans under `docs/specs/` and `docs/plans/` —
are kept local and unpublished by design (see [ADR-0006](0006-build-docs-strategy.md)).

## Format

Each ADR uses a lightweight [MADR](https://adr.github.io/madr/)-style structure:
**Status · Context · Decision · Consequences**. An ADR captures a decision and
its trade-offs, not implementation detail — that is what lets it outlive any one
build.

A decision, once recorded, is not edited away. If a later decision overturns an
earlier one, the earlier ADR stays and is marked `Superseded by ADR-NNNN`; the
record is append-only.

An ADR may land as `Proposed` when it is drafted for the owner's review. It
becomes `Accepted` (or `Rejected`, and stays in the record) by editing its
Status line and this index row. That edit settles a pending decision and is
not a rewrite of an accepted one.

## Index

| ADR                                                     | Title                                                     | Status   |
| ------------------------------------------------------- | --------------------------------------------------------- | -------- |
| [0001](0001-domain-neutral-by-construction.md)          | Domain-neutral by construction                            | Accepted |
| [0002](0002-packaged-as-a-collection.md)                | Packaged as a skill collection, not one skill             | Accepted |
| [0003](0003-two-enforcement-adapters-at-v1.md)          | Two real enforcement adapters at v1 (JS + Python)         | Accepted |
| [0004](0004-enforcement-parameterized-no-defaults.md)   | Enforcement is parameterized and ships nothing by default | Accepted |
| [0005](0005-provenance-primitive-one-law-two-layers.md) | Provenance primitive: one law, two layers                 | Accepted |
| [0006](0006-build-docs-strategy.md)                     | Build docs stay private; decisions are published          | Accepted |
| [0007](0007-branch-guard-hardening.md)                  | Branch-guard allowlist hardening                          | Accepted |
| [0008](0008-zero-input-conformance-fix-no-wire-bump.md) | Self-contradiction fix is conformance, not a wire bump    | Accepted |
| [0009](0009-checker-totality-non-object-parity.md)      | Checker totality on non-object input, parity, no wire bump | Accepted |
| [0010](0010-wire-v2-schema-batch.md)                    | Wire v2 — batch the schema-breaking changes into one bump  | Accepted |
| [0011](0011-enforcement-rule-scoping.md)                | Output-tag enforcement is scoped to a declared surface     | Accepted |
| [0012](0012-ecosystem-adapters-optional-deps-and-mapping.md) | Ecosystem adapters — optional deps + source-vs-freshness mapping | Accepted |
| [0013](0013-dataframe-adapters-explicit-combinators.md)  | Dataframe adapters — explicit combinators, no proxying, Python-only | Accepted |
| [0014](0014-unreadable-signal-degrades.md)               | A signal an adapter can see but cannot read degrades confidence, never upgrades | Accepted |
| [0015](0015-baseline-library-first.md)                   | Baseline: library-first capture, explained updates, wire-form files, inspection-only CLI | Accepted |
| [0016](0016-action-manifest-and-sarif.md)                | The GitHub Action reads an explicit enforcement manifest and emits one SARIF log | Accepted |
| [0017](0017-provenance-ratchet.md)                       | The provenance ratchet is site-keyed, a mode of the output check, and written only by its CLI | Accepted |
| [0018](0018-plumb-lines-own-source-truth-and-layers.md)  | plumb-line's own source-truth layer and layer direction | Accepted |
| [0019](0019-constructors-refuse-off-ladder-values.md)    | Constructors refuse off-ladder values; handed envelopes stay tolerated | Accepted |
| [0020](0020-egress-guard.md)                             | The egress guard refuses at the output point, fails closed, and excludes mock by default | Accepted |
| [0021](0021-fixture-quarantine.md)                       | Test fixtures are quarantined opt-in per fixture, by a self-registering pytest plugin and a dependency-free vitest subpath | Accepted |
| [0022](0022-tiers-enforcement-labels-auditability.md)    | Keep the code honest in tiers: enforcement where it can, accurate labels, and auditability for the rest | Accepted |
| [0023](0023-plain-words.md)                              | Plain words: one meaning for "mock", revision-2 principle names, and "user" for the person (amended) | Accepted |
