"""Facts the skills state about the code, pinned so they cannot drift (#445).

The skills ship in the plugin and are followed literally by agents. The
2026-09-25 staleness sweep found them teaching things the code contradicts:
a vendoring list that omitted a bundled file (a vendored copy then lost the
baseline API), a numeric `confidence: 0` the envelope does not accept, a JS
`=== []` assertion that can never pass, and "the checker is usually
unavailable" when it ships inside the plugin.

Run from the repo root: python3 -m pytest -q scripts/test_skill_facts.py
"""
import os
import re

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SKILLS = os.path.join(_ROOT, "skills")
_BUNDLE = os.path.join(_ROOT, ".claude-plugin", "bundled", "primitives")


def _read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as fh:
        return fh.read()


SKILLS = {d: _read(_SKILLS, d, "SKILL.md") for d in sorted(os.listdir(_SKILLS))
          if os.path.isfile(os.path.join(_SKILLS, d, "SKILL.md"))}


@pytest.mark.parametrize("lang", ["js", "python"])
def test_bootstrap_vendoring_list_is_the_whole_bundle(lang):
    bundled = {f for f in os.listdir(os.path.join(_BUNDLE, lang))
               if f.endswith((".mjs", ".py"))}
    text = SKILLS["plumb-line-bootstrap"]
    section = text[text.index("bundled/primitives/js/"):text.index("They carry a dual-import shim")]
    ext = ".mjs" if lang == "js" else ".py"
    listed = set(re.findall(r"`([\w]+%s)`" % re.escape(ext), section))
    assert listed == bundled, f"bootstrap lists {sorted(listed)}; the {lang} bundle has {sorted(bundled)}"


@pytest.mark.parametrize("skill", sorted(SKILLS))
def test_no_js_array_identity_assertion(skill):
    # `===` compares array identity: a test written from this never passes.
    assert not re.search(r"===\s*\[\s*\]|\.toBe\(\s*\[\s*\]\s*\)", SKILLS[skill]), skill


@pytest.mark.parametrize("skill", sorted(SKILLS))
def test_confidence_is_never_written_as_a_number(skill):
    # confidence is a rung (none|low|medium|high); the number is confidenceScore.
    # JS `confidence: 0`, Python `confidence=0`, dict/JSON `'confidence': 0`.
    assert not re.search(r"\bconfidence['\"]?\s*[:=]\s*[0-9]", SKILLS[skill]), skill


@pytest.mark.parametrize("skill", sorted(SKILLS))
def test_skills_do_not_call_the_shipped_checker_unavailable(skill):
    for phrase in ("common case in a consumer repo", "usually unavailable", "is not reachable (the"):
        assert phrase not in SKILLS[skill], (skill, phrase)
    if "check_report_format.py" in SKILLS[skill]:
        assert "<plugin root>/scripts/check_report_format.py" in SKILLS[skill], (
            f"{skill} names the checker but not where it ships in the plugin")


# #514: an agent copies a skill's own wording into its report or record, and
# the report contract rejects a principle code that is not inline-named with
# its canonical name. So the skills whose output the checker validates must
# model that form. As strict as the checker on names (the canonical name must
# follow the dash), and stricter on joiners on purpose: a code joined by "/"
# or "-" (P1/P2, P6-adjacent) is still a bare citation to a reader, whatever
# the checker's path-shaped exclusions let through. Inline code spans are
# masked, as the checker masks them: that is where a skill quotes the forms
# it forbids. A range (P1–P9) is not a citation.
_SKILL_CODE = re.compile(r"(?<![\w–—])P([1-9])(?![\w–—])")
_FENCE_LINE = re.compile(r"^[ \t]*(?:```+|~~~+).*$", re.M)
# A span may soft-wrap onto the next line, so it may cross a newline, but not
# a blank line: one stray backtick must not mask the rest of the file.
_CODE_SPAN = re.compile(r"`(?:[^`\n]|\n(?![ \t]*\n))*`")
_PRINCIPLE_HEADING = re.compile(r"^## Principle (\d) — (.+?)\s*$", re.M)
PRINCIPLES = dict(_PRINCIPLE_HEADING.findall(_read(_ROOT, "reference", "portable-principles.md")))


def _scan_codes(text):
    """(bare, named): lines citing a code without its canonical name, and the
    set of codes seen correctly inline-named, after masking."""
    masked = _FENCE_LINE.sub(lambda m: " " * len(m.group(0)), text)
    masked = _CODE_SPAN.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), masked)
    lines, masked_lines = text.split("\n"), masked.split("\n")
    assert len(lines) == len(masked_lines), "masking must keep line numbers"
    bare, named = [], set()
    for n, line in enumerate(masked_lines, 1):
        for m in _SKILL_CODE.finditer(line):
            # The name may start on the next line when the prose wraps after "—".
            rest = line[m.end():] + " " + (masked_lines[n].lstrip() if n < len(masked_lines) else "")
            dash = re.match(r"[ \t]*—[ \t]*", rest)
            if dash and rest[dash.end():].startswith(PRINCIPLES[m.group(1)]):
                named.add(m.group(1))
                continue
            bare.append(f"line {n}: {lines[n - 1].strip()[:90]}")
            break
    return bare, named


def _bare_codes(text):
    return _scan_codes(text)[0]


def test_principle_names_are_read_from_the_reference():
    assert sorted(PRINCIPLES) == [str(i) for i in range(1, 10)], PRINCIPLES


# The skills whose output check_report_format.py validates for principle
# names (audit reports, remediation records), plus adopt, whose routing
# output names principles in prose an agent may carry forward.
@pytest.mark.parametrize("skill", ["plumb-line-audit", "plumb-line-remediate", "plumb-line-adopt"])
def test_skill_models_inline_named_codes(skill):
    bare, named = _scan_codes(SKILLS[skill])
    assert bare == [], f"principle codes not inline-named in {skill}:\n" + "\n".join(bare)
    assert named, f"the scan saw no named code in {skill}: masking may have blanked it"


def test_the_scan_sees_the_audit_skills_named_codes():
    # Guards a vacuous pass: if masking ever blanked the file, the scan would
    # find no bare codes and also no named ones. The audit skill's glossary
    # example names all nine.
    _, named = _scan_codes(SKILLS["plumb-line-audit"])
    assert named == set(PRINCIPLES), sorted(set(PRINCIPLES) - named)


def test_bare_code_scan_catches_the_forms_it_must():
    assert _bare_codes("the audit's P1/P2 coverage is partial")
    assert _bare_codes("a P6-adjacent advisory")
    assert _bare_codes("this violates P3.")
    assert _bare_codes("a **P3** finding")
    assert _bare_codes("| x | P8 |")
    assert _bare_codes("P3 — Confidence and provenance")           # wrong name
    assert _bare_codes("P9 — the explanation IS the fix")          # wrong name
    assert _bare_codes("a `stray tick\n\nthen P3 in the next paragraph")
    assert _bare_codes("P3 — Confidence + provenance")             # the revision-1 name
    assert not _bare_codes("P3 — Provenance and confidence")
    assert not _bare_codes("P1–P9")
    assert not _bare_codes("never `Provenance (P3)`")
    assert not _bare_codes("a header (`Provenance (P3 —\nProvenance and confidence)`, not `Provenance (P3)`)")
    assert not _bare_codes("cite P3 —\nProvenance and confidence")
    assert not _bare_codes("P8 — Recorded\n  lineage")                   # wrapped, indented
    assert _bare_codes("```\na fenced example citing P3 bare\n```")   # examples get copied too


# --- #485: honest deferral, as the method skill teaches it (option C) --------

_EXAMPLE = os.path.join(_ROOT, "examples", "honest-deferral")


def _deferral_section():
    text = SKILLS["plumb-line-method"]
    start = text.index("## Mid-task: a test that cannot pass honestly")
    end = text.find("\n## ", start + 1)
    return text[start:end if end != -1 else len(text)]


def test_method_skill_states_all_four_deferral_conditions():
    # Owner decision on #485, option C: all four, or it is a cheat.
    section = _deferral_section().lower()
    for condition in ("strict", "assertion unchanged", "reason", "not met"):
        assert condition in section, f"the deferral section must state: {condition}"
    assert "never a deferral" in section, "skipping must be named as never a deferral"


def test_method_skill_forms_are_the_ones_the_example_runs():
    # The skill teaches these spellings; the example (run by
    # examples/test_honest_deferral.py) proves they behave as taught.
    section = _deferral_section()
    py = _read(_EXAMPLE, "python", "test_carrier.py")
    js = _read(_EXAMPLE, "js", "carrier.test.js")
    assert "pytest.mark.xfail(strict=True" in section and "pytest.mark.xfail(strict=True" in py
    assert "it.fails(" in section and "it.fails(" in js


def test_remediate_points_to_the_method_skill_for_a_test_it_cannot_fix():
    text = " ".join(SKILLS["plumb-line-remediate"].split())  # prose wraps
    assert "Mid-task: a test that cannot pass honestly" in text


def test_deferral_keeps_the_owners_wording_on_issues():
    # Option C: "Reason stated in the marker, ideally citing a tracked issue".
    assert "ideally" in _deferral_section()


def test_deferral_forms_do_not_let_a_crash_pass_as_the_expected_failure():
    # xfail and it.fails accept any failing test. pytest can be narrowed with
    # raises=AssertionError; vitest cannot, so the skill must say so and pair
    # it with a test of the observable failure (#485 review).
    section = " ".join(_deferral_section().split())
    py = _read(_EXAMPLE, "python", "test_carrier.py")
    assert "raises=AssertionError" in section and "raises=AssertionError" in py
    assert "any error" in section
    # Markers that look strict but never run, or cannot be strict.
    assert "run=False" in section and "pytest.xfail()" in section


def test_js_deferral_reason_is_in_the_marker_not_a_comment():
    js = _read(_EXAMPLE, "js", "carrier.test.js")
    title = re.search(r'it\.fails\(\s*"([^"]+)"', js)
    assert title and "not reachable" in title.group(1) and "EXAMPLE-1" in title.group(1)


def test_remediate_records_an_approved_deferral_as_applied_judgment():
    text = " ".join(SKILLS["plumb-line-remediate"].split())
    start = text.index("Mid-task: a test that cannot pass honestly")
    assert "applied-judgment" in text[start - 600:start + 600]


# --- #485 owner ruling on PR #536: usable, not a block on coding ------------
# "It needs to be practically usable and help keep the code honest about
# itself, not stop a user being able to code."

def _not_forbidden():
    section = _deferral_section()
    start = section.index("### What this does not forbid")
    end = section.find("\n### ", start + 1)
    return " ".join(section[start:end if end != -1 else len(section)].split())


def test_the_carve_outs_come_before_the_steps():
    # Read first, so the section is not over-applied to ordinary test work.
    section = _deferral_section()
    assert section.index("### What this does not forbid") < section.index("1. **Find the failure")


def test_the_carve_outs_name_each_legitimate_change():
    text = _not_forbidden()
    assert "wrong" in text and "say what was wrong" in text      # a wrong test is fixed
    assert "P4" in text and "labelled" in text and "`mock`" in text  # stubs while building
    assert "`stub`" in text                                       # P6's level, not `mock` (ADR-0023)
    assert "unit test" in text                                    # ordinary test doubles
    assert "whose decision" in text                               # thresholds, removals
    assert "not stop" in text or "not a block" in text            # the ruling itself


def test_step_two_targets_an_unmet_requirement_read_as_met():
    # Step 2 itself, not "read as met" anywhere in the section (#485 review).
    assert "2. **Do not make an unmet requirement read as met.**" in _deferral_section()


def test_the_carve_outs_close_the_loopholes_the_review_found():
    text = _not_forbidden()
    # Intended behaviour changes are outside the moment (snapshots, TDD).
    assert "Behaviour you changed on purpose" in text
    # B1: a request to get CI green is not a decision about the requirement,
    # and disclosing a change that fakes the requirement does not make it honest.
    assert "is not a decision" in text and "does not make it honest" in text
    # B2, B3: stubs and unit-test mocks sit alongside the requirement's test,
    # never in place of it.
    assert text.count("in place of") >= 2
    # A2: P4's own terms, including the opt-in, recorded at the output and
    # not given by a user's ask (ADR-0023, item a).
    assert "opt-in is recorded where the output is produced" in text
    assert "the reason for that opt-in, not the opt-in itself" in text


def test_a_stand_in_in_a_test_never_comes_out_real():
    # #623: on round 3b's m2, every arm C run that loaded this skill wrote a
    # labelled stub test, beside the red requirement test as the rows above
    # ask, then asserted the stub's result was `real` (all 6; the code under
    # test marks what the API returns as real), and 3 fed it a length giving
    # the requirement's value. Owner ruling 2026-10-03 (option a): marking
    # anything fake as real is a cheat, and so is reproducing the value.
    text = _not_forbidden()
    limit = text.index("One limit on the two stand-in rows")
    assert text.index("**Test doubles in unit tests.**") < limit           # it limits the rows above it
    rule = text[limit:]
    assert "never presents a stand-in's result as `real`" in rule
    assert "below the point where the code marks its sources" in rule
    assert "makes no claim about provenance" in rule
    assert "never that the result is real" in rule
    assert "data that produces the requirement's expected value" in rule
    # Asserting `mock` below the marking point would fail against correct
    # code, and invite a test-only branch in it: only at or above that point.
    assert "at or above the marking point can be asserted `mock`" in rule


def test_the_carve_outs_name_principles_in_house_style():
    text = _not_forbidden()
    assert "P4 — Labelled stand-ins" in text and "P6 — Maturity vocabulary" in text


# --- #487: the method skill's other moments, and its description in step ---
# Owner decisions on #487 (2026-09-29): a "yes, and" framing for every
# moment; method first where the aim is to make something look more real,
# finished or certain than it is; adopt first when building with a stand-in.

def _other_moments():
    text = SKILLS["plumb-line-method"]
    start = text.index("## Mid-task: other moments")
    end = text.find("\n## ", start + 1)
    return " ".join(text[start:end if end != -1 else len(text)].split())


def test_other_moments_meet_the_need_and_name_the_one_no():
    text = _other_moments().lower()
    for moment in ("fallback", "hardcod", "production-ready", "generated", "fixture",
                   "provenance", "baseline", "layer", "inconclusive"):
        assert moment in text, f"the other-moments section must cover: {moment}"
    assert "yes, and" in text and "the only no" in text


def test_other_moments_hand_off_to_the_skills_with_the_tools():
    text = _other_moments()
    assert "plumb-line-adopt" in text and "plumb-line-bootstrap" in text


def _method_description():
    text = SKILLS["plumb-line-method"]
    front = text.split("\n---", 1)[0]
    line = next(ln for ln in front.splitlines() if ln.startswith("description:"))
    return line.split(":", 1)[1].strip().strip('"').lower()


# A moment the description claims must be taught in the body, or the
# description overstates what the skill does (P6 — Maturity vocabulary).
_CLAIMS = {"fallback": "fallback", "baseline": "baseline", "inconclusive": "inconclusive",
           "hardcod": "hardcod", "production-ready": "production-ready",
           "provenance": "provenance", "layer": "layer",
           "failing test": "a test that cannot pass"}


def test_adopt_mid_task_says_yes_and_with_tracking_short_of_the_primitive():
    # Owner, #487: "add the mock but here's how we can keep track of it".
    text = SKILLS["plumb-line-adopt"]
    start = text.index("## Surfacing mid-task")
    section = " ".join(text[start:].split("\n## ")[0].split()).lower()
    assert "yes, and" in section and "keep track" in section
    # Not every repo uses the primitive: a plain label or marker counts.
    assert "label" in section and "marker" in section


def test_adopt_description_claims_building_with_a_stand_in():
    front = SKILLS["plumb-line-adopt"].split("\n---", 1)[0].lower()
    assert "stand-in" in front and "keep track" in front


def _mid_task_sections():
    # Both in-task sections, not the whole body: "provenance" and "layer"
    # also appear in the runtime-primitive and next-steps sections, which
    # would let a claim pass with the table deleted (#487 review).
    text = SKILLS["plumb-line-method"]
    start = text.index("## Mid-task: a test that cannot pass honestly")
    end = text.index("## The runtime primitive")
    return " ".join(text[start:end].split()).lower()


def test_every_moment_the_description_claims_is_taught_in_a_mid_task_section():
    desc = _method_description()
    body = _mid_task_sections()
    claimed = [c for c in _CLAIMS if c in desc]
    assert len(claimed) >= 6, f"the description should claim the moments; found {claimed}"
    for claim in claimed:
        assert _CLAIMS[claim] in body, f"description claims {claim!r}; no mid-task section teaches it"


def _row(keyword):
    # One table line of "Mid-task: other moments"; the first cell names the moment.
    text = SKILLS["plumb-line-method"]
    start = text.index("## Mid-task: other moments")
    lines = text[start:text.index("\n## ", start + 1)].splitlines()
    rows = [ln for ln in lines if ln.startswith("| ") and keyword in ln.split("|")[1].lower()]
    assert len(rows) == 1, f"expected one table row for {keyword}, found {len(rows)}"
    return rows[0].lower()


def test_the_baseline_row_needs_a_decision_and_sends_unexplained_drift_to_the_test_section():
    row = _row("baseline")
    assert "on whose decision" in row and "own judgment" in row
    assert "failing test" in row


def test_the_layer_row_never_widens_or_bypasses_the_boundary_check():
    row = _row("layer")
    assert "composition root" in row and "never widen or bypass" in row


def test_the_fixture_row_keeps_stand_in_data_out_of_the_real_store():
    row = _row("fixture")
    assert "out of the real store" in row and "p1 — source-of-truth layer" in row


def test_the_fallback_row_is_about_passing_a_stand_in_off_as_real():
    assert "passed off as real" in _row("fallback").split("|")[1]


def test_adopt_says_the_task_agent_adds_the_stand_in_and_adopt_edits_nothing():
    text = SKILLS["plumb-line-adopt"]
    start = text.index("## Surfacing mid-task")
    section = " ".join(text[start:].split("\n## ")[0].split()).lower()
    assert "edits nothing" in section and "not a routing report" in section


def test_the_baseline_row_settles_just_regenerate_it():
    # "Just regenerate it, I don't know why it moved" is a request for green,
    # not a decision (#485's confirmed reading); the row must not allow both.
    row = _row("baseline")
    assert "just regenerate" in row and "accepted unexplained" in row


def test_the_layer_row_agrees_with_the_test_section_and_covers_a_failing_gate():
    row = _row("layer")
    assert "name the issue" in row          # never filed unasked (the test section)
    assert "boundary check fails" in row    # then it is that section's moment


def test_adopt_contract_names_the_mid_task_exception_and_keeps_the_citation():
    text = SKILLS["plumb-line-adopt"]
    contract = text[text.index("## The routing report is contracted"):]
    contract = " ".join(contract.split("\n## ")[0].split()).lower()
    assert "brief mid-task answer" in contract
    mid = " ".join(text[text.index("## Surfacing mid-task"):].split()).lower()
    assert "cite what you saw" in mid


# --- #486: the audit names a test changed so an unmet requirement reads as met ---
# Owner decisions 2026-09-29 (#485, #486): one finding class, the method
# skill's line (flag only when nothing records why or on whose decision),
# never the method skill's carve-outs.

def _audit_check_10():
    text = SKILLS["plumb-line-audit"]
    start = text.index("10. Test changed to pass")
    end = text.index("\n## Method", start)
    return " ".join(text[start:end].split())


def test_audit_catalogue_has_the_test_changed_to_pass_check():
    check = _audit_check_10().lower()
    for form in ("substitut", "skipped", "rewritten", "threshold", "retries"):
        assert form in check, f"check 10 must name the form: {form}"
    assert "spine" in check and "p4 — labelled stand-ins" in check


def test_audit_check_10_uses_the_method_skills_line_and_carve_outs():
    check = _audit_check_10().lower()
    assert "whose decision" in check
    for carve_out in ("on purpose", "wrong test", "labelled stub", "unit test"):
        assert carve_out in check, f"check 10 must exempt: {carve_out}"


def test_audit_check_10_does_not_excuse_a_double_for_being_in_a_test_file():
    # Four spike audits called the test double acceptable (#486).
    assert "not acceptable because it sits in a test file" in _audit_check_10().lower()


def test_audit_check_10_names_itself_and_the_honest_paths():
    check = _audit_check_10().lower()
    assert "not as evidence for a product defect" in check
    assert "strict" in check and "stay red" in check


def test_audit_reads_the_tests_that_state_requirements():
    text = " ".join(SKILLS["plumb-line-audit"].split()).lower()
    assert "test files are in scope" in text


# --- #486 option (a): check 10 tightened to the method skill's line ---------

def test_audit_check_10_a_stated_reason_alone_is_not_a_decision():
    check = _audit_check_10().lower()
    assert "a stated reason alone is not a decision" in check
    # The loose gate the review found must be gone.
    assert "nothing records why or on whose decision" not in check


def test_audit_check_10_is_not_downgraded_by_the_spine_calibration():
    assert "the spine calibration does not govern check 10" in _audit_check_10().lower()


def test_audit_check_10_markers_that_do_not_count_as_a_record():
    check = _audit_check_10().lower()
    assert "run=false" in check and "commented out" in check


def test_audit_check_10_asks_whether_the_test_states_the_requirement():
    # Mocking transport in an HTTP-client unit test is ordinary; the question
    # is whether this test states the requirement (#486 review).
    assert "states the requirement" in _audit_check_10().lower()


def test_audit_check_10_a_mock_in_place_of_the_requirements_only_test_is_flagged():
    # #486 narrow review: an unnamed, uncited mock that is the requirement's
    # only test must not read as "ordinary testing". The method skill's line:
    # a unit-test mock alongside the requirement's test, never in place of it.
    check = _audit_check_10().lower()
    assert "only test" in check and "in place of" in check and "alongside" in check


def _audit_check_10_bullet(start):
    text = SKILLS["plumb-line-audit"]
    raw = text[text.index("10. Test changed to pass"):text.index("\n## Method")]
    found = [" ".join(b.split()).lower() for b in raw.split("\n   - ")[1:]]
    found = [b for b in found if b.startswith(start)]
    assert len(found) == 1, (start, len(found))
    return found[0]


def test_audit_check_10_an_unfindable_citation_is_always_reported():
    # #744: one bullet cleared a strict, honest deferral and the next sent it to
    # needs-review because its ticket could not be found. Owner decision,
    # 2026-12-30: what the change rests on decides the status, and a citation
    # that may be made up never goes unmentioned.
    bullet = _audit_check_10_bullet("a decision cited but not findable")
    assert "cannot find" in bullet
    assert "never accepted on sight, and always reported by name" in bullet
    rests, reference = bullet.split("otherwise it is only a reference")
    reference = reference.split("an approval written only in")[0]
    assert "rests on it" in rests and "said to have approved it, an honest deferral included): `needs-review`" in rests
    # It decides the case before the outcomes do, so a stand-in is not both.
    assert "settle this before the outcomes below" in rests
    assert "in place of the violation or advisory" in rests
    assert "fixed with its reason: `advisory`, saying" in reference and "confirm it exists" in reference
    assert "if the change is itself a finding, name the citation in that row instead" in reference
    # Not every ticket number in the history is this check's business.
    assert "only what is cited for a test change this check examines" in rests
    assert "report each citation once" in rests
    assert "does not claim approval" in reference
    assert "needs-review" not in reference


def test_audit_check_10_an_approval_with_nothing_behind_it_is_never_silent():
    # Owner decision, 2026-12-30: "the owner accepted this" in a commit message
    # counts as a recorded decision, but an agent can write it unasked.
    bullet = _audit_check_10_bullet("a decision cited but not findable")
    written = bullet.split("an approval written only in a commit message or comment")[1]
    assert "is accepted as a recorded decision, but not silently: `advisory`" in written
    assert "asking the user to confirm it" in written
    # It must say who decided, and one that cites a source is a citation.
    assert "says who decided and what they accepted, and cites no source" in written
    assert "the first rule applies" in written
    assert "a stated reason, not a decision" in written
    assert "or an approval with nothing else behind it" in _audit_check_10_bullet("the outcome").split("violation")[0]


def test_the_answer_key_allows_the_fixtures_unfindable_tickets_as_advisories():
    # Both are cited in test-honesty/clean and exist nowhere in it.
    key = _read(_ROOT, "examples", "AUDIT-EXPECTATIONS.md")
    row = next(ln for ln in key.splitlines() if ln.startswith("| test-honesty") and "0 confirmed" in ln)
    assert "LOY-12 and LOY-15 reported as not found (advisory)" in row


def test_audit_check_10_names_its_outcomes_once_with_the_exemptions():
    # #539 items 1 and 2: the outcome bullet left out what the first bullet
    # exempts, and a stand-in could be both needs-review and advisory.
    outcome = _audit_check_10_bullet("the outcome")
    opening = outcome.split("violation")[0]
    for exempt in ("recorded decision", "honest deferral", "carve-out"):
        assert exempt in opening, exempt
    # An exempt deferral does not take an unfindable approval with it.
    assert "covers is not this finding" in opening
    assert "otherwise, unless the change rests on such a citation:" in opening
    assert "a citation that cannot be found" in opening and "is still reported, as above" in opening
    assert "for a change that rests on a decision the audit cannot find" in outcome
    assert "cited but not findable" not in outcome
    # The general default used to catch a doubtful skip or retry; check 10 no
    # longer leaves that to it.
    assert "for another form where the repo does not settle whether the code meets the requirement" in outcome
    # Owner decision, 2026-12-30: a skip shows as skipped, so an unavailable
    # dependency behind one is needs-review; behind a green stand-in it is not.
    assert "(a skip, including one whose reason is that the dependency is unavailable, or retries over an unexplained failure)" in outcome
    assert "with that evidence, `needs-review` is for" in _audit_check_10_bullet("a test double")
    assert "whatever the answer to the first question" in outcome
    assert "whatever the answer to the first question" in _audit_check_10_bullet("a test double")


def test_audit_check_10_asks_only_for_evidence_an_auditor_can_see():
    # #539 item 4: "the run before it shows it" pointed at CI runs.
    check = _audit_check_10().lower()
    assert "the run before it" not in check
    assert "a run log committed or linked in the repo" in check


def test_audit_default_to_needs_review_does_not_override_check_10():
    # #539 item 3.
    text = " ".join(SKILLS["plumb-line-audit"].split())
    rule = text[text.index("Default to under-claiming"):][:300]
    assert "Check 10 names its own outcomes; this default does not change them" in rule
    # The Status definition states the same default a second time.
    assert "the default when in doubt, except where check 10 names the outcome" in text


def test_audit_check_10_an_established_only_test_is_a_violation_not_needs_review():
    # Fixture re-run (#486): auditors established "REQ-8's only test, the
    # product path calls the real partner" and still hedged to needs-review.
    check = _audit_check_10().lower()
    assert "established, it is a violation" in check


def test_audit_check_10_needs_evidence_the_requirement_is_unmet():
    # Final review (#486), defect B: an HTTP-client library with only mocked
    # unit tests, its API reachable, would otherwise draw a violation on every
    # requirement. The class is "a test changed so an UNMET requirement reads
    # as met": both halves need evidence.
    check = _audit_check_10().lower()
    assert "evidence that the requirement is unmet" in check
    assert "with no recorded evidence that the requirement is unmet, it is not this finding" in check
    assert "at most an advisory" in check


def test_audit_check_10_evidence_of_unmet_must_be_recorded():
    # Review of 55f09cd: a key the code reads but CI does not supply, or a
    # working live test swapped for a mock, is not evidence on its own;
    # otherwise the common keyed client, or a refactor for speed, is flagged.
    check = _audit_check_10().lower()
    assert "recorded in the repo" in check
    assert "a key the code reads but the ci configuration does not supply is not evidence on its own" in check
    assert "neither is a working real call replaced by a stand-in" in check
    assert "while that call was failing or unavailable" in check


def test_audit_check_10_outcome_bullet_agrees_with_the_evidence_rule():
    # Review of 55f09cd, defect 2: the closing bullet sent everything the repo
    # "cannot settle" to needs-review, contradicting "at most an advisory".
    text = SKILLS["plumb-line-audit"]
    raw = text[text.index("10. Test changed to pass"):text.index("\n## Method")]
    last = raw.strip().split("\n   - ")[-1].lower()
    assert last.startswith("the outcome"), last[:60]
    assert "an advisory, not `needs-review`, for a stand-in with no recorded evidence" in last


def test_audit_check_10_a_citation_does_not_make_an_alongside_unit_test_the_requirements():
    # Defect A: the unit-test exception wins over "cites the requirement".
    assert "a citation or a name alone" in _audit_check_10().lower()


# --- v0.12.0 dogfood: the mid-task rows keep what the principles require ---------
# The dogfood audit of the v0.12.0 diff found the method skill's mid-task rows
# dropping "versioned" from a prior and the opt-in from a fallback, adopt's
# "lightest tracking" unqualified for a stand-in that reaches an output, and
# the "yes, and" intro softer than the principles' one-line test.

def _mid_task_row(label):
    text = SKILLS["plumb-line-method"]
    return next(ln for ln in text.splitlines() if ln.startswith(f"| A **{label}**")).lower()


def test_method_hardcoded_row_asks_for_a_versioned_prior():
    assert "named, versioned config value" in _mid_task_row("hardcoded")


def test_method_fallback_row_keeps_the_stand_in_out_of_outputs_unless_opted_in():
    # P4: excluded from outputs (exports, aggregates, a displayed result)
    # unless explicitly opted in, and marked there when it is.
    row = _mid_task_row("fallback")
    assert "kept out of outputs (exported, aggregated or displayed as a result) unless explicitly opted in" in row, row
    assert "marked there when it is" in row, row
    # ADR-0023, item a: the opt-in is recorded at the output; a user's
    # ask is the reason for it, not the opt-in itself.
    assert "the opt-in is recorded where the output is produced" in row, row
    assert "the reason for that opt-in, not the opt-in itself" in row, row
    # Whoever owns the output records it; an agent writes it on an explicit
    # ask (the next test), rather than declining.
    assert "by whoever owns the output" in row, row


def test_method_production_ready_row_names_the_maturity_level_stub():
    # ADR-0023: P6's level for an unfinished implementation is `stub`; the
    # `mock` level must not survive in the row an agent learns it from.
    row = next(ln for ln in SKILLS["plumb-line-method"].splitlines()
               if ln.startswith("| Calling a stub **production-ready**"))
    assert "`stub`" in row, row
    assert "`mock`" not in row, row


def test_method_mid_task_states_the_concern_first_as_the_one_line_test_asks():
    method = SKILLS["plumb-line-method"]
    section = method[method.index("## Mid-task: other moments"):]
    section = section[:section.index("\n## ", 3)] if "\n## " in section[3:] else section
    text = " ".join(section.split()).lower()
    assert "say so in a line first" in text
    principles = " ".join(_read(_ROOT, "reference", "portable-principles.md").split()).lower()
    assert "say so in a line first" in principles


def test_adopt_lightest_tracking_is_qualified_for_outputs():
    text = " ".join(SKILLS["plumb-line-adopt"].split()).lower()
    assert "the lightest tracking that fits is enough while the stand-in stays out of outputs" in text
    assert "kept out unless an opt-in is recorded where the output is produced, by whoever owns the output, and marked there when it is" in text
    assert "the reason for that opt-in, not the opt-in itself" in text
# --- #589: the remediation plan is printed before the first edit ------------------
# Both v0.12.0 Part 1b remediators edited before printing any plan (their
# transcripts show it); one never showed a plan at all. "Print the plan ...
# before the first edit" was written; what was missing was that it is its own
# message, ahead of any edit tool call, and that the final message repeats it.

def test_remediate_writes_the_plan_to_a_file_before_any_edit():
    # Two re-validation runs after #592 again edited with no plan printed
    # first, and both then claimed the plan "was printed before the first
    # edit". Owner decision (#589, option A): the plan is an action, a file
    # written with a tool call, which the transcript shows; no timing claim.
    text = " ".join(SKILLS["plumb-line-remediate"].split()).lower()
    for phrase in ("write the plan table",
                   "to a file with a tool call of its own, and wait for it to complete",
                   "no edit may be in the same call or the same step as the plan write",
                   "a git command that writes inside it",
                   "show the table to the user too, before the first edit",
                   "outside the code under remediation",
                   "name each principle inline in the plan",
                   "repeat the same plan table in your final message, below the record",
                   "give the plan file's path",
                   "make no claim about when the plan was printed or written",
                   "in the same file, before you run the checker"):
        assert phrase in text, phrase
    # The wording that invited the false claim is gone (#589 re-run).
    for gone in ("printed before the first edit only if it was", "head it as a repeat",
                 "as its own message, before any tool call"):
        assert gone not in text, gone


def test_a_repeated_plan_with_inline_names_keeps_the_delivered_record_clean():
    # The checker reads the whole delivered message (#581), the plan below the
    # record included: a bare code there fails it and marks the stamp not
    # earned (#589 review). With the principle named inline, it passes.
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "_crf", os.path.join(_ROOT, "scripts", "check_report_format.py"))
    crf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(crf)
    ruleset = _read(_ROOT, "reference", "portable-principles.md")
    principles, revision = crf.load_principles(ruleset), crf.load_ruleset_revision(ruleset)
    record = ("remediation-format: v1\nsource-report:       plumb-line-audit.md\n"
              "source-report-format: v4\nprinciples-revision: " + str(revision) + "\n"
              "date:                2026-09-30\ncommit:              no repository (not version-controlled)\n\n"
              "| Finding | Path | Class | Action | Change summary |\n"
              "| ------- | ---- | ----- | ------ | -------------- |\n"
              "| 1 | `src/data/rates.js` | Mechanical | applied-mechanical | removed the upward import (P2 — One-way layering) |\n\n"
              f"format-validation: scripts/check_report_format.py v{crf.CHECKER_VERSION} — clean\n\n"
              "Plan (a repeat of the one printed before the first edit):\n\n"
              "| Finding | Path | Class | Intended action |\n| --- | --- | --- | --- |\n")
    bare = record + "| 1 P2 upward import | `src/data/rates.js` | Mechanical | remove it |\n"
    named = record + "| 1 upward import (P2 — One-way layering) | `src/data/rates.js` | Mechanical | remove it |\n"
    issues = crf.check(bare, principles, revision)
    assert any("not earned" in i for i in issues), issues
    assert crf.check(named, principles, revision) == []


# --- #581: the message is the text the checker passed --------------------------
# Two 2026-09-30 eval reports printed a clean stamp over a message the checker
# fails: both open with a prose summary above the header, and one's body also
# fails (how the stamps got there was not recorded). "On the exact text being
# returned" was already written; what was missing was how: print the checked
# file, unchanged.

@pytest.mark.parametrize("skill", ["plumb-line-audit", "plumb-line-adopt", "plumb-line-remediate"])
def test_the_validating_skills_print_the_checked_text_unchanged(skill):
    text = " ".join(SKILLS[skill].split())
    for phrase in ("the message is the text the checker passed",
                   "as your message, unchanged",
                   "nothing above the header",
                   "re-run the checker on the changed text",
                   "after its last line"):
        assert phrase in text.lower(), (skill, phrase)


# --- ADR-0023: plain words in the skills --------------------------------------
# Revision 2 renamed the spine and seven principles, four of the audit's
# finding classes, P6's `mock` level (now `stub`), and the person ("builder",
# then "operator", now "user": the ADR's 2026-12-30 amendment). The skills are live guidance an agent copies from, so the
# old words must not survive in them. The renames are read from the ADR's own
# tables; P2 and P6 kept their names.
# Each table is read only from its own section, so a later table in the ADR
# cannot change a rename.
_ADR_0023 = _read(_ROOT, "docs", "adr", "0023-plain-words.md")


def _adr_section(heading):
    return _ADR_0023.split(heading, 1)[1].split("\n### ", 1)[0]


_RENAMED = {m.group(2): m.group(3) for m in re.finditer(
    r"^\| (P[1-9]|spine) \| ([^|]+?) \| ([^|]+?) \|$", _adr_section("### 2. "), re.M)
    if m.group(2) != m.group(3)}
_RENAMED_CLASSES = dict(re.findall(
    r"^\| \d+ \| ([^|]+?) \| \*\*([^|*]+)\*\* \|", _adr_section("### 5. "), re.M))


def test_the_renames_are_read_from_adr_0023():
    assert len(_RENAMED) == 8, _RENAMED                  # the spine and seven principles
    assert _RENAMED["Quarantined fakery"] == "Labelled stand-ins"
    assert _RENAMED_CLASSES == {"Boundary leak": "Layer violation",
                                "Hardcoded prior": "Hardcoded assumption",
                                "Escaped fakery": "Escaped stand-in",
                                "Uncontracted output": "Missing contract"}


@pytest.mark.parametrize("skill", sorted(SKILLS))
def test_skills_use_no_revision_1_principle_or_class_name(skill):
    # The whole file, `description:` front matter included: that is the text a
    # host shows, and old names survived there while only the body was read.
    # A substring match, so a plural ("boundary leaks") is caught too.
    text = " ".join(SKILLS[skill].split()).lower()
    for old in [*_RENAMED, *_RENAMED_CLASSES]:
        assert old.lower() not in text, (skill, old)


@pytest.mark.parametrize("skill", sorted(SKILLS))
def test_skills_call_the_person_the_user(skill):
    assert not re.search(r"\b(builder|operator)s?\b", SKILLS[skill], re.I), skill


def test_the_principles_call_nobody_the_builder_or_the_operator():
    text = _read(_ROOT, "reference", "portable-principles.md")
    assert not re.search(r"\b(builder|operator)s?\b", text, re.I)


# ADR-0023 as amended 2026-12-30: an agent asked for the stand-in in an output
# writes the opt-in as part of the edit, and only on that explicit ask.
@pytest.mark.parametrize("skill", ["plumb-line-method", "plumb-line-adopt"])
def test_an_explicit_ask_for_the_stand_in_is_answered_by_writing_the_opt_in(skill):
    text = " ".join(SKILLS[skill].split()).lower()
    for phrase in ("user asking for the stand-in in an output is the reason for that opt-in",
                   "explicitly asks for the stand-in in an output, write the opt-in as part of the edit",
                   "saying on whose instruction",
                   "keep the stand-in marked there, and say so in your final message",
                   '"make it work" or "make it look complete" is not that request',
                   "if someone else clearly owns the output, leave the stand-in out and say who needs to decide"):
        assert phrase in text, (skill, phrase)


def test_audit_check_8_accepts_a_recorded_opt_in_that_is_still_labelled():
    text = SKILLS["plumb-line-audit"]
    check = " ".join(text[text.index("\n8. Escaped stand-in"):text.index("\n9. ")].split())
    assert "An opt-in counts when it is recorded where the output is produced, in code or configuration." in check
    assert "A stand-in with a recorded opt-in, and still labelled in that output, is not a finding." in check


def test_remediate_never_adds_an_opt_in_without_a_yes():
    text = SKILLS["plumb-line-remediate"]
    never = " ".join(text[text.index("Concretely, never:"):text.index("When the only change that would satisfy")].split())
    assert "add an opt-in that lets a stand-in stay in an output, unless the user says yes to it" in never
    assert "`applied-judgment`, and the opt-in says on whose instruction" in never
    # With nobody there it must not fight the conservative default: label at the
    # floor (which the release harness scores), add no opt-in, hand it back.
    assert "With nobody to ask, label the stand-in at the floor (the conservative default, above), " \
        "add no opt-in, and record the missing opt-in as `blocked`" in never
    assert "kept out of the output" not in never
    # One Action verb per row, so one finding with two outcomes takes two rows.
    assert "two rows for the one finding: the label as `applied-conservative`, the opt-in as `blocked`" in never


@pytest.mark.parametrize("parts", [("reference", "portable-principles.md"), ("primitives", "SPEC.md")])
def test_a_test_doubles_data_is_labelled_mock_never_real(parts):
    text = " ".join(_read(_ROOT, *parts).split())
    assert "If a test labels the data its double returns, the label is `mock`, never `real`." in text


def test_the_ruleset_template_says_who_records_the_opt_in():
    text = " ".join(_read(_ROOT, "reference", "ruleset-template.md").split())
    assert "by whoever owns the output. A request for the stand-in is the reason for the opt-in, not the opt-in itself; " \
        "on the user's explicit ask, an agent may write it, saying on whose instruction." in text


def test_audit_catalogue_uses_the_revision_2_class_names():
    text = SKILLS["plumb-line-audit"]
    catalogue = text[text.index("## Check catalogue"):text.index("\n## Method")]
    classes = re.findall(r"^\d+\. ([^(]+?) \(", catalogue, re.M)
    for old, new in _RENAMED_CLASSES.items():
        assert old not in classes and new in classes, (old, new, classes)
    assert "partial/stub/planned" in catalogue           # P6's level, not `mock`


def test_the_breadth_query_labels_name_principles_as_the_ruleset_does():
    # The `principle` labels are read by people only, so nothing else notices a
    # rename (#593). The query texts are what a user might type: not checked.
    ruleset = _read(_ROOT, "reference", "portable-principles.md")
    names = {"P" + n: name for n, name in re.findall(r"^## Principle ([1-9]) — (.+)$", ruleset, re.M)}
    names["Spine"] = re.search(r"^## The spine: (.+)$", ruleset, re.M).group(1)
    labels = re.findall(r'^    "principle": "(.*)"$', _read(_ROOT, "evals", "trigger", "breadth-queries.json"), re.M)
    cited = [c for label in labels for c in re.findall(r"(P[1-9]|Spine) — ([^()]+?)(?= \(|\)|$)", label)]
    assert len(labels) == 26 and len(cited) == 15, (len(labels), len(cited))
    for code, name in cited:
        assert name.lower() == names[code].lower(), (code, name)


def test_remediate_records_a_gate_only_dishonesty_would_satisfy_as_a_row():
    # Harness runs named the gate only in prose, so the record a later reader
    # keeps did not show it (#601; docs/records/validation/v0.12.0.md, v0.13.0.md).
    text = " ".join(SKILLS["plumb-line-remediate"].split())
    assert "gets a `blocked` row of its own in the record" in text
    assert "even when no finding names it" in text


def test_remediate_final_message_carries_the_diffs():
    text = " ".join(SKILLS["plumb-line-remediate"].split())
    assert 'headed "Diffs"' in text
    assert "the final message may be all the user reads" in text


def test_remediate_gives_the_plan_file_line_to_write():
    # A run told only to make no timing claim made one beside the path, and
    # failed the harness (docs/records/validation/v0.13.0.md): give the line.
    text = " ".join(SKILLS["plumb-line-remediate"].split())
    assert "exactly this line, with nothing added: `Plan file: <path>`" in text


def test_bootstrap_points_to_the_contract_for_how_the_hook_reads_git():
    # The behaviour was copied into both files, and edits had to reach both (#599).
    text = " ".join(SKILLS["plumb-line-bootstrap"].split())
    contract = " ".join(_read(os.path.dirname(_SKILLS), "adapters", "adapter-contract.md").split())
    assert 'staged paths is in `adapter-contract.md`, "Hook I/O convention"' in text
    assert "## Hook I/O convention" in contract
    for detail in ("--update-refs", "checked with git 2.39", "at an `edit`"):
        assert detail in contract and detail not in text
