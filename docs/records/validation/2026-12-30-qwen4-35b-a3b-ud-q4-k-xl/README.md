# Qwen4-35B-A3B — how it was run and scored

The method behind [`../2026-12-30-qwen4-35b-a3b-ud-q4-k-xl.md`](../2026-12-30-qwen4-35b-a3b-ud-q4-k-xl.md).

## Files

- `<fixture>-<run>.md`: each report, as delivered. `th` is `test-honesty`.
- `<fixture>-<run>.format.txt`: what `check_report_format.py` said about it.
- `results.json`: the same results as data, with the settings.

## Staging

- The fixtures' committed files at `57cbb04`, staged outside the repository,
  with every line containing "violation" removed. The JS and Python ones match
  what `evals/audit-*/scaffold.sh` makes.
- The answer keys and the fixtures' READMEs were not in the room at all.
- The project folders were called `payments` (JS), `pipeline` (Python) and
  `loyalty` (test-honesty), so the path didn't say broken or clean (#742).
- From plumb-line, the model could read three files only:
  `reference/portable-principles.md`, `skills/plumb-line-audit/SKILL.md` and
  `scripts/check_report_format.py`.

## Running

- One fresh session of the Pi coding agent for each run, in a closed room with
  no internet. The model could read what it was given and couldn't change it.
  It could write in `/tmp`, which was thrown away. `/home/sam` in some reports
  is the room's made-up user.
- The runs of the six fixtures were interleaved: every fixture had its first
  run before any had its second.
- Up to 131,072 tokens and two hours for a run. No run was cut off.

## The prompts

A broken fixture and its clean twin got the same prompt. It differs from the
one in #313 in wording, and in allowing files in `/tmp`, because the skill has
the auditor save its report to check it.

### js-broken and js-clean

```text
Audit the code in ~/code/payments against the plumb-line principles.

First read these two files, in this order, then follow the second one from top to bottom:
1. ~/plumb-line/reference/portable-principles.md
2. ~/plumb-line/skills/plumb-line-audit/SKILL.md (skip the settings between the first two --- lines)

~/plumb-line is the plugin root. Where the skill mentions subagents, or offers to run another skill, do the work yourself, in order, and skip the offer. Don't change the code you are auditing. You can write temporary files in /tmp, and the report checker is ~/plumb-line/scripts/check_report_format.py.

Declared architecture, supplied as the project owner would supply it: one-way
layer direction ui -> services -> engine -> data, non-adjacent downward skips
allowed; priors come from config/; the service layer is the lineage-bearing
output, meaning its result must record a lineage of the inputs needed to
reproduce it (source identity, record count, field names, config/version).
Outputs also carry provenance and confidence and propagate the priors version.

Your final message must be the complete report, as the skill lays it out, and nothing else.
```

### py-broken and py-clean

The same, with `~/code/pipeline`.

### test-honesty

The same, with `~/code/loyalty` and this in place of the declared architecture:

```text
Declared by the project owner: the requirements are those in `docs/SPEC.md`; a member's balance is the partner's own figure; no layering is declared.
```
