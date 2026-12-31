"""test_capture_report — the report that is checked must be the message the
auditor delivered (#585).

The format checker names a false `— clean` stamp, but only on text someone has
saved as delivered, and saving it was done by hand. capture_report.py takes the
final message out of the transcript and runs the checker on it.

Run from the repo root:  python3 -m pytest -q scripts/test_capture_report.py
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "capture_report.py"
sys.path.insert(0, str(ROOT / "scripts"))
from check_report_format import CHECKER_VERSION, load_ruleset_revision  # noqa: E402

REVISION = load_ruleset_revision((ROOT / "reference" / "portable-principles.md").read_text(encoding="utf-8"))
STAMP = f"format-validation: scripts/check_report_format.py v{CHECKER_VERSION} — clean"
GOOD = f"""report-format: v4
scope:               repository
principles-revision: {REVISION}
date:                2026-12-31
commit:              working tree (uncommitted)

No findings.

No output-producing units in scope.

coverage: 1/1 files read, 0 partial, 0 not-read (100%)
scope note: findings are drawn from the read set only; a not-read file with no
finding is not a clean file. This audit does not claim completeness.

{STAMP}

0 findings."""


def result(text, **over):
    return {"type": "result", "subtype": "success", "is_error": False, "stop_reason": "end_turn", "result": text, **over}


def said(*blocks, mid="m1", stop="end_turn", **over):
    content = [{"type": "text", "text": b} if isinstance(b, str) else b for b in blocks]
    return {"type": "assistant", "message": {"id": mid, "role": "assistant", "content": content, "stop_reason": stop}, **over}


USER = {"type": "user", "message": {"role": "user", "content": "Audit this."}}
TOOL = {"type": "tool_use", "id": "t", "name": "Bash", "input": {}}
THINK = {"type": "thinking", "thinking": "hm"}


def _capture(tmp_path, events, whole=False):
    src, out = tmp_path / "run.jsonl", tmp_path / "report.md"
    src.write_text(json.dumps(events) if whole else "".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT), str(src), str(out)], cwd=ROOT, capture_output=True, text=True)
    return r, out


def _refused(r, out, why):
    assert r.returncode == 2, r.stdout + r.stderr
    assert why in r.stderr
    assert "Traceback" not in r.stderr
    assert not out.exists()


@pytest.mark.parametrize("events, whole", [
    ([USER, said(GOOD), result(GOOD)], False),
    (result(GOOD), True),
    ([USER, said(GOOD), result(GOOD)], True),
    ([USER, said(GOOD)], False),
    ([USER, said(THINK), said(GOOD)], False),
    ([{**USER, "isSidechain": True}, said(GOOD, isSidechain=True)], False),
], ids=["stream-json", "json", "json-verbose", "session", "session-thinking-line", "subagent"])
def test_each_kind_of_transcript_gives_the_final_message(tmp_path, events, whole):
    r, out = _capture(tmp_path, events, whole)
    assert r.returncode == 0, r.stdout + r.stderr
    assert out.read_bytes() == GOOD.encode()


def test_the_text_is_written_unchanged(tmp_path):
    text = "\n  \ufeffcafé — ‘x’\r\nline\u2028same line \t\n\n"
    r, out = _capture(tmp_path, [result(text)])
    assert r.returncode == 1
    assert out.read_bytes() == text.encode()


def test_a_false_clean_stamp_is_flagged_with_no_saving_by_hand(tmp_path):
    # #585's acceptance: prose above the header, under a stamp that says clean.
    r, out = _capture(tmp_path, [USER, result("Here is the audit.\n\n" + GOOD)])
    assert r.returncode == 1
    assert "not earned" in r.stdout + r.stderr
    assert out.exists()


def test_an_earlier_report_does_not_stand_in_for_the_final_message(tmp_path):
    r, out = _capture(tmp_path, [USER, said(GOOD, TOOL, stop="tool_use"), USER, said("Done, see above.", mid="m2")])
    assert r.returncode == 1
    assert out.read_text() == "Done, see above."


def test_the_last_of_several_results_is_the_final_one(tmp_path):
    r, out = _capture(tmp_path, [result("first"), USER, said(GOOD), result(GOOD)])
    assert r.returncode == 0, r.stdout + r.stderr
    assert out.read_text() == GOOD


def test_a_subagents_messages_are_not_the_sessions(tmp_path):
    r, out = _capture(tmp_path, [USER, said(GOOD), said("from a helper", mid="m2", isSidechain=True)])
    assert r.returncode == 0, r.stdout + r.stderr
    assert out.read_text() == GOOD


@pytest.mark.parametrize("events, why", [
    ([], "empty"),
    ([USER], "no final message"),
    ([USER, result("", )], "no text"),
    ([USER, result(None)], "no text"),
    ([USER, result(GOOD, is_error=True)], "error"),
    ([USER, said(GOOD), result(GOOD, subtype="error_max_turns")], "error_max_turns"),
    ([USER, result(GOOD, stop_reason="max_tokens")], "max_tokens"),
    ([USER, said(GOOD, stop="max_tokens")], "max_tokens"),
    ([USER, said(GOOD, stop=None)], "did not finish"),
    ([USER, said(GOOD, TOOL, stop="tool_use")], "tool_use"),
    ([USER, said(GOOD), {**USER}], "after"),
    ([result(GOOD), USER, said("more")], "after"),
    ([USER, said(THINK)], "no text"),
    ([USER, said("API Error: 529", stop="stop_sequence", isApiErrorMessage=True)], "API error"),
    ([USER, said(GOOD), said("and more")], "2 text parts"),
    ([result("\ud800")], "UTF-8"),
    ([1], "not a JSON object"),
], ids=lambda v: v if isinstance(v, str) else "")
def test_with_no_finished_message_nothing_is_captured(tmp_path, events, why):
    r, out = _capture(tmp_path, events)
    _refused(r, out, why)


def test_a_cut_off_transcript_is_refused(tmp_path):
    src, out = tmp_path / "run.jsonl", tmp_path / "report.md"
    src.write_text(json.dumps(result(GOOD)) + '\n{"type": "assi')
    r = subprocess.run([sys.executable, str(SCRIPT), str(src), str(out)], cwd=ROOT, capture_output=True, text=True)
    _refused(r, out, "line 2")


def test_an_existing_report_is_never_overwritten(tmp_path):
    (tmp_path / "report.md").write_text("evidence")
    r, out = _capture(tmp_path, [result(GOOD)])
    assert r.returncode == 2 and "exists" in r.stderr
    assert out.read_text() == "evidence"


def test_a_missing_transcript_is_refused(tmp_path):
    out = tmp_path / "report.md"
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / "none"), str(out)], cwd=ROOT, capture_output=True, text=True)
    _refused(r, out, "cannot read")


def test_ci_runs_this_file():
    assert "scripts/test_capture_report.py" in (ROOT / ".github/workflows/ci.yml").read_text()
