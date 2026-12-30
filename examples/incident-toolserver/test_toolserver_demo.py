"""
Integrity test for the incident-toolserver demo (deterministic).

The demo's claim is behavioral: the broken run looks clean while three of five
tools are stubs, and the instrumented run makes the same computation confess.
This test locks that behavior by running both scripts and asserting the output
markers — a drift detector for the demo, like test_fixture_integrity.py is for
the audit fixtures. Run with: `pytest -q examples/incident-toolserver/test_toolserver_demo.py`
"""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

pytestmark = pytest.mark.skipif(
    shutil.which("node") is None, reason="node is required to run the demo scripts"
)


def run(script):
    result = subprocess.run(
        ["node", str(HERE / script)],
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    return result.stdout


def test_broken_run_looks_clean_and_says_nothing_about_mocks():
    out = run("broken/toolserver.mjs")
    assert "operational (5/5 tools succeeded)" in out, \
        "broken report must aggregate the stub successes into a green summary"
    assert "mock" not in out.lower(), \
        "the broken run must carry no signal that anything is fake — that's the incident"


def test_instrumented_run_confesses_the_mock_fraction():
    out = run("instrumented/toolserver.mjs")
    assert "derivedFromMock: true" in out, \
        "the aggregated report must inherit taint from the stub tools"
    assert "3/5" in out, \
        "the mock fraction must be computed from lineage, not estimated"
    assert "weakestSource: mock" in out


def test_instrumented_run_flags_the_attempted_launder():
    out = run("instrumented/toolserver.mjs")
    assert "laundering:" in out, \
        "claiming the tainted report as 'real' must be flagged by auditMeta"


def test_instrumented_report_is_refused_without_its_opt_in(tmp_path):
    # P4 (#750): the opt-in is what lets the report out, so taking it away must
    # stop the health line, not only change a comment.
    source = (HERE / "instrumented/toolserver.mjs").read_text(encoding="utf-8")
    assert source.count("guard(report, { noMock: false })") == 1
    source = source.replace("guard(report, { noMock: false })", "guard(report)")
    index = (ROOT / "primitives/js/index.mjs").as_uri()
    source = source.replace("../../../primitives/js/index.mjs", index)
    script = tmp_path / "toolserver.mjs"
    script.write_text(source, encoding="utf-8")
    result = subprocess.run(["node", str(script)], capture_output=True, text=True, timeout=30)
    assert result.returncode != 0
    assert "provenance refused: mock:" in result.stderr
    assert "system health" not in result.stdout


def test_instrumented_run_shows_the_refusal():
    out = run("instrumented/toolserver.mjs")
    shown = out.split("same report without the opt-in:")[1]
    assert "provenance refused: mock:" in shown and "allowed" not in shown.splitlines()[1]


@pytest.mark.parametrize("doc", ["README.md", "docs/postmortems/mock-toolserver.md"])
def test_published_transcripts_match_the_instrumented_run(doc):
    text = (ROOT / doc).read_text(encoding="utf-8")
    out = [line.rstrip() for line in run("instrumented/toolserver.mjs").splitlines()]
    blocks = [b for b in re.findall(r"^```\w*\n(.*?)^```$", text, re.M | re.S)
              if "[source: mock]" in b or "attempted launder" in b or "without the opt-in:" in b]
    published = "".join(b.split("$ node instrumented/toolserver.mjs\n")[-1] for b in blocks)
    assert "same report without the opt-in:" in published, doc
    wrong = [ln for ln in published.splitlines() if ln.strip() not in ("", "...") and ln.rstrip() not in out]
    assert wrong == []
