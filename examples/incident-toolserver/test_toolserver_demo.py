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


def test_instrumented_run_shows_no_stub_without_its_opt_in(tmp_path):
    # P4 (#750): the opt-in is what lets the stubs' results out, in the tool
    # lines and in the report built on them, so taking it away must stop both.
    source = (HERE / "instrumented/toolserver.mjs").read_text(encoding="utf-8")
    assert source.count("{ noMock: false }") == 1
    source = source.replace("{ noMock: false }", "{}")
    index = (ROOT / "primitives/js/index.mjs").as_uri()
    source = source.replace("../../../primitives/js/index.mjs", index)
    script = tmp_path / "toolserver.mjs"
    script.write_text(source, encoding="utf-8")
    result = subprocess.run(["node", str(script)], capture_output=True, text=True, timeout=30)
    assert result.returncode != 0
    assert "provenance refused: mock:" in result.stderr
    assert "hash_text" in result.stdout, "a real result still gets out"
    assert "spawn_worker" not in result.stdout
    assert "system health" not in result.stdout


def test_instrumented_run_shows_the_refusal():
    out = run("instrumented/toolserver.mjs")
    shown = out.split("same report without the opt-in:")[1]
    assert "provenance refused: mock:" in shown and "allowed" not in shown.splitlines()[1]


def _gaps(published, out):
    """The first published run of lines the output does not hold, or None. The
    lines must follow each other as they do in the output, except at a "..."."""
    at = 0
    for part in "\n".join(published).split("..."):
        lines = [ln.rstrip() for ln in part.strip("\n").splitlines() if ln.strip() or part.strip()]
        while lines and not lines[-1]:
            lines.pop()
        if not lines:
            continue
        starts = [i for i in range(at, len(out) - len(lines) + 1) if out[i:i + len(lines)] == lines]
        if not starts:
            return lines
        at = starts[0] + len(lines)
    return None


@pytest.mark.parametrize("doc", ["README.md", "docs/postmortems/mock-toolserver.md"])
def test_published_transcripts_match_the_demo(doc):
    text = (ROOT / doc).read_text(encoding="utf-8")
    out = {v: [ln.rstrip() for ln in run(f"{v}/toolserver.mjs").splitlines()] for v in ("broken", "instrumented")}
    blocks = []
    for block in re.findall(r"^```\w*\n(.*?)^```$", text, re.M | re.S):
        named = re.split(r"^\$ node (\w+)/toolserver\.mjs\n", block, flags=re.M)
        if len(named) > 1:
            blocks += zip(named[1::2], named[2::2])
        elif "toolserver" not in block and re.search(r"spawn_worker|attempted launder|without the opt-in:", block):
            blocks.append(("instrumented" if "[source:" in block or "spawn_worker" not in block else "broken", block))
    assert {variant for variant, _ in blocks} == {"broken", "instrumented"}, doc
    for variant, block in blocks:
        assert _gaps(block.splitlines(), out[variant]) is None, (doc, variant)
    # Nothing the script prints last is missing from the page.
    last = [ln.rstrip() for ln in blocks[-1][1].splitlines() if ln.strip()][-1]
    assert last == out["instrumented"][-1], doc
