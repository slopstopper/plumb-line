# Run plumb-line without Claude

The plumb-line method is markdown instructions over ordinary files. Nothing in
the audit itself requires Claude Code — the skills are packaged as a Claude
plugin, but their bodies are host-neutral: required reading, a method, a report
contract, and a stdlib checker script. This page is the entry point that does
not route through the plugin shell, for any capable coding agent (#303).

**Maturity, stated plainly:** the instructions below are host-neutral by
design (`current`). One model that isn't Claude has been *measured* on the
blind-validation protocol: Qwen4-35B-A3B, on 2026-12-30. It wrote every report
in the right format and passed 12 of 18 runs, which is three of the six
fixtures by the release rule
([results](../docs/validation-results.md#other-models)). So another agent can
follow the instructions, but none has yet passed the whole protocol. "Any
capable agent can execute this" is still a design claim.

## Run the audit

1. Read [`reference/portable-principles.md`](../reference/portable-principles.md)
   in full. It is the source of truth for the nine principles; the skills
   reference it and never restate it.
2. Follow [`skills/plumb-line-audit/SKILL.md`](../skills/plumb-line-audit/SKILL.md)
   from top to bottom, with the host substitutions below. Everything in it —
   the declared-architecture stop, the traversal plan, the presence and
   omission passes, the report format — is plain instruction over files.
3. Validate the report with
   [`scripts/check_report_format.py`](../scripts/check_report_format.py)
   (pure stdlib) before emitting it, per the skill's own earned-verdict rule.

### Host substitutions

| Where the skill says | A non-Claude host does |
| --- | --- |
| YAML frontmatter (`name:`, `description:`) | Ignore — it is the plugin shell's trigger metadata |
| "dispatch read-only subagents" | Use your host's parallel/read tooling, or read sequentially — the method does not depend on parallelism |
| "invoke `plumb-line-bootstrap`" (or any sibling skill) | Open that skill's `SKILL.md` and follow it the same way |
| "plugin root" | This repository's root (or the installed plugin's root — same files) |
| "the host's skill mechanism" | However your harness loads instructions; following the file is the mechanism |
| "superpowers `writing-plans`, or plan mode" (post-report offers) | Any planning workflow your host offers, or skip the offer — the audit is complete at the report |

The same pattern runs the other skills: `plumb-line-method` (pure teaching),
`plumb-line-adopt` (read-only routing; its output contract is
`routing-format: v1`), `plumb-line-remediate` (applies findings — needs file
editing), and `plumb-line-bootstrap` (installs enforcement — needs file
editing and shell access; its adapter mechanics are already agent-neutral
stdin/exit-code CLIs, see `adapters/adapter-contract.md`).

## Prove a host (the measured claim)

To show a given agent can actually execute the method — rather than assert
it — run the blind-validation protocol this repo scores Claude against:

1. Stage the fixtures with
   `python3 scripts/stage_blind.py <work-dir> --key <file>`. It copies the
   `examples/` fixtures, strips the answer keys and gives each copy a neutral
   name, so the path does not say whether there is anything to find. **The work
   directory must be outside the repository**, and the script refuses one that
   is not: a fixture staged inside leaves the agent one relative path away from
   `examples/`' answer keys, silently inflating a pass. Keep the key file where
   the agent cannot read it. A run that looked at another copy or the answer keys
   is void: [`AUDIT-EXPECTATIONS.md`](../examples/AUDIT-EXPECTATIONS.md) step 2
   has the rule and how to check it.
2. Give the agent only: the two required-reading files above, the staged
   copy, and the declaration for its project from `AUDIT-EXPECTATIONS.md`
   step 3, pasted as text. The `payments` and `pipeline` one is also in
   [`evals/audit-py-clean/prompt.md`](../evals/audit-py-clean/prompt.md), the
   same in all four cases; do not give the agent that file or its path, which
   names a variant. **Withhold
   [`examples/AUDIT-EXPECTATIONS.md`](../examples/AUDIT-EXPECTATIONS.md)
   from the agent** — it contains the expected findings; you read it only
   when scoring.
3. Score the result against the expectations tables, and the report's shape
   with `scripts/check_report_format.py`. Pass criteria are in the same file:
   all planted violations confirmed on `broken/`, zero confirmed violations
   on `clean/`, format clean.
4. Record the run — host, model, date, per-fixture results — in its own file
   under `docs/records/validation/`, with a row in `docs/validation-results.md`. A pass from a second vendor's agent is the
   claim "not just a Claude skill", made with lineage instead of marketing.

## The library needs no agent at all

The run-time half is two zero-dependency packages, installable without any of
the above: `plumb-line-provenance` on [npm](https://www.npmjs.com/package/plumb-line-provenance)
and [PyPI](https://pypi.org/project/plumb-line-provenance/). See
[`docs/api.md`](../docs/api.md) and [`primitives/SPEC.md`](../primitives/SPEC.md);
conformance for a third-party implementation is defined by
[`primitives/conformance/cases.json`](../primitives/conformance/cases.json).
