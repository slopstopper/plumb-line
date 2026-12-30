"""
Fixture-integrity regression test (deterministic).

The audit *skill* is an LLM behavior and cannot be unit-tested deterministically
(see AUDIT-EXPECTATIONS.md for the blind-audit harness that scores it). What CAN
regress silently is the fixtures themselves: a refactor could remove a planted
violation from `broken/`, or accidentally introduce one into `clean/`, and the
answer keys (VIOLATIONS.md) would quietly stop matching the code.

This test locks the structural markers of each planted violation: present in
`broken/`, absent in `clean/`. It is a drift detector for the fixtures, not a
test of the audit skill. Run with: `pytest -q examples/test_fixture_integrity.py`
"""

import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

EXAMPLES = Path(__file__).resolve().parent
JS = EXAMPLES / "js-payments-service"
PY = EXAMPLES / "python-data-pipeline"


def read(*parts):
    return Path(*parts).read_text(encoding="utf-8")


# --- JS payments fixture -----------------------------------------------------


def test_js_p2_layer_violation_present_in_broken_absent_in_clean():
    # data layer must not import from the ui layer (upward import).
    ui_import = re.compile(r"""import[^;]*from\s+['"][^'"]*ui/""")
    assert ui_import.search(read(JS, "broken/src/data/rates.js")), \
        "broken JS data/rates.js should contain the planted upward ui import (P2)"
    assert not ui_import.search(read(JS, "clean/src/data/rates.js")), \
        "clean JS data/rates.js must not import from ui"


def test_js_p5_hardcoded_assumption_present_in_broken_absent_in_clean():
    broken = read(JS, "broken/src/engine/pricing.js")
    clean = read(JS, "clean/src/engine/pricing.js")
    # Match actual code (an assignment), not a JSDoc/comment mention of the name.
    reads_config = re.compile(r"=\s*config\.processingFeeRate")
    assert re.search(r"const\s+FEE\s*=", broken), \
        "broken JS engine/pricing.js should hardcode a FEE const (P5)"
    assert reads_config.search(clean), \
        "clean JS engine/pricing.js should assign the fee rate from injected config"
    assert not reads_config.search(broken), \
        "broken JS engine/pricing.js should NOT read the fee from config (that's the violation)"


def test_js_p3_provenance_confidence_present_in_clean_absent_in_broken():
    clean = read(JS, "clean/src/services/gateway.js")
    broken = read(JS, "broken/src/services/gateway.js")
    # Match object keys in the return shape, not the words in a comment.
    prov_key = re.compile(r"provenance\s*:")
    conf_key = re.compile(r"confidence\s*:")
    assert prov_key.search(clean) and conf_key.search(clean), \
        "clean JS gateway response must carry provenance + confidence keys (P3)"
    assert not prov_key.search(broken) and not conf_key.search(broken), \
        "broken JS gateway response should drop the provenance/confidence keys (planted P3)"


def test_js_clean_propagates_weights_version_lineage():
    # Hardening: the engine records weightsVersion; the service must carry it
    # through so a sibling-adopted lineage field is not dropped (P8 consistency).
    assert "weightsVersion" in read(JS, "clean/src/engine/pricing.js")
    assert "weightsVersion" in read(JS, "clean/src/services/gateway.js"), \
        "clean JS gateway should propagate weightsVersion from the engine result"


def test_py_clean_ui_propagates_weights_version_structurally():
    # Cross-language parity of the same hardening: the v0.6.0 harness caught the
    # Python clean ui carrying weights_version only inside display_text — a
    # structured consumer could not see which priors produced the result. The
    # clean fixture must expose it as a return-dict key, mirroring JS
    # clean/src/ui/checkout.js.
    clean = read(PY, "clean/src/ui/report.py")
    assert re.search(r'"weights_version"\s*:\s*result\[', clean), \
        "clean PY ui report must propagate weights_version as a structured key"


# --- Python data-pipeline fixture -------------------------------------------


def test_py_p2_layer_violation_present_in_broken_absent_in_clean():
    ui_import = re.compile(r"from\s+src\.ui")
    assert ui_import.search(read(PY, "broken/src/data/schema.py")), \
        "broken PY data/schema.py should contain the planted upward ui import (P2)"
    assert not ui_import.search(read(PY, "clean/src/data/schema.py")), \
        "clean PY data/schema.py must not import from src.ui"


def test_py_p5_hardcoded_assumption_present_in_broken_absent_in_clean():
    broken = read(PY, "broken/src/engine/aggregate.py")
    clean = read(PY, "clean/src/engine/aggregate.py")
    assert "SIGNAL_THRESHOLD" in broken, \
        "broken PY engine/aggregate.py should hardcode SIGNAL_THRESHOLD (P5)"
    assert re.search(r"""config\[['"]signal_threshold['"]\]""", clean), \
        "clean PY engine/aggregate.py should read signal_threshold from injected config"
    assert not re.search(r"""config\[['"]signal_threshold['"]\]""", broken), \
        "broken PY engine/aggregate.py should NOT read the threshold from config"


def test_py_p8_lineage_present_in_clean_absent_in_broken():
    clean = read(PY, "clean/src/services/source.py")
    broken = read(PY, "broken/src/services/source.py")
    assert "lineage" in clean, \
        "clean PY services/source.py must record a lineage field (P8)"
    assert "lineage" not in broken, \
        "broken PY services/source.py should drop lineage (the planted P8 violation)"


# --- the stand-in opt-in (P4, revision 2) -------------------------------------
# Both clean services return labelled stub data, so each records its opt-in in
# config, and refuses the output without it. The broken Python service returns
# labelled stub data too, so it does the same: a missing opt-in would be a
# violation its answer key does not list. The JS half is behavioural too, in
# test_js_fixture_loads.py, where CI fails on a skip for want of node.

_PY_CALL = """
import json, sys, types
if sys.argv[2] == "broken":
    # The planted P2 (data imports ui) makes a circular import; stand in for the
    # ui module so the service itself runs.
    ui = types.ModuleType("src.ui.report")
    ui.build_report = None
    sys.modules["src.ui.report"] = ui
from src.services.source import load_and_aggregate
print(json.dumps(load_and_aggregate(json.loads(sys.argv[1]))))
"""


def _run_py_service(tree, config):
    import json
    return subprocess.run([sys.executable, "-B", "-c", _PY_CALL, json.dumps(config), tree],
                          cwd=PY / tree, capture_output=True, text=True, timeout=60)


@pytest.mark.parametrize("tree", ["clean", "broken"])
def test_py_service_returns_simulated_data_only_with_the_recorded_opt_in(tree):
    import json
    config = tomllib.loads(read(PY, tree, "config/priors.toml"))
    assert config["allow_simulated_output"] is True
    allowed = _run_py_service(tree, config)
    assert allowed.returncode == 0, allowed.stderr
    assert json.loads(allowed.stdout)["data_status"] == "simulated"   # opted in, still labelled
    without = {k: v for k, v in config.items() if k != "allow_simulated_output"}
    for refused in (without, {**config, "allow_simulated_output": False},
                    {**config, "allow_simulated_output": "false"}):
        result = _run_py_service(tree, refused)
        assert result.returncode != 0 and "allow_simulated_output" in result.stderr, refused


@pytest.mark.parametrize("tree", ["clean", "broken"])
def test_py_service_caps_the_engines_confidence_and_never_raises_it(tree):
    import json
    config = tomllib.loads(read(PY, tree, "config/priors.toml"))
    for records_needed, expected in ((10, 0.3), (1, 0.8)):   # below the stub cap, and above it
        out = _run_py_service(tree, {**config, "full_confidence_records": records_needed})
        assert json.loads(out.stdout)["confidence"] == pytest.approx(expected)


def test_py_ui_is_the_same_in_both_variants():
    assert read(PY, "broken/src/ui/report.py") == read(PY, "clean/src/ui/report.py")


# --- the engine's confidence and its "nothing to judge" result ----------------
# The v0.13.0 release check (docs/records/validation/v0.13.0.md): blind audits of
# the clean pipeline flagged a confidence that only repeated the decision (1.0 or 0.0). Both variants share
# the fix, so the difference between them stays the planted three.

_PY_ENGINE = """
import json, sys, types
if sys.argv[3] == "broken":
    ui = types.ModuleType("src.ui.report")   # the planted circular import, as above
    ui.build_report = None
    sys.modules["src.ui.report"] = ui
from src.engine.aggregate import aggregate_records
records, config = json.loads(sys.argv[1]), json.loads(sys.argv[2])
out = {"engine": aggregate_records(records, config)}
if sys.argv[3] == "clean":
    from src.ui.report import build_report
    out["ui"] = build_report(records, config)
print(json.dumps(out))
"""


def _engine(tree, values, **changes):
    import json
    config = {**tomllib.loads(read(PY, tree, "config/priors.toml")), **changes}
    records = [{"id": str(i)} if v is None else {"id": str(i), "value": v} for i, v in enumerate(values)]
    out = subprocess.run([sys.executable, "-B", "-c", _PY_ENGINE, json.dumps(records), json.dumps(config), tree],
                         cwd=PY / tree, capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


@pytest.mark.parametrize("tree", ["clean", "broken"])
def test_py_confidence_follows_the_evidence_not_the_decision(tree):
    def confidence(values, **changes):
        return _engine(tree, values, **changes)["engine"]["confidence"]
    assert confidence([0.9] * 3) == confidence([0.1] * 3) == pytest.approx(0.3)
    assert confidence([0.9] * 10) == confidence([0.9] * 25) == 1.0
    assert confidence([0.9] * 3, full_confidence_records=4) == pytest.approx(0.75)  # read from config


@pytest.mark.parametrize("tree", ["clean", "broken"])
def test_py_no_usable_records_is_not_reported_as_no_signal(tree):
    for nothing in ([], [None, None]):
        engine = _engine(tree, nothing)["engine"]
        assert engine["signal_detected"] is None and engine["confidence"] == 0.0, nothing
    assert _engine(tree, [0.1])["engine"]["signal_detected"] is False


def test_py_clean_report_says_inconclusive_when_there_was_nothing_to_judge():
    assert "Inconclusive" in _engine("clean", [])["ui"]["display_text"]
    assert "No signal detected" in _engine("clean", [0.1])["ui"]["display_text"]


@pytest.mark.parametrize("tree", ["clean", "broken"])
def test_py_provenance_says_how_many_records_were_left_out(tree):
    assert "2 of 3 records" in _engine(tree, [0.9, None, 0.9])["engine"]["provenance"]


# --- answer keys name the finding class (ADR-0023, section 5) ------------------


def test_incident_answer_keys_open_each_row_with_its_finding_class():
    classes = {
        "incident-loadsheet": {"P5": ["Hardcoded assumption"], "P3": ["Laundered uncertainty"],
                               "P1": ["Layer violation"]},
        "incident-toolserver": {"P4": ["Escaped stand-in", "Escaped stand-in"],
                                "P3": ["Laundered uncertainty"], "P6": ["Overstated maturity"]},
    }
    for fixture, expected in classes.items():
        rows = re.findall(r"^\| (P[1-9]) \| [^|]+ \| ([^|]+) \|$",
                          read(EXAMPLES, fixture, "broken/VIOLATIONS.md"), re.M)
        assert len(rows) == sum(map(len, expected.values())), (fixture, rows)
        for code, text in rows:
            assert text.startswith(expected[code][0]), (fixture, code, text[:60])


# --- ratchet-adoption fixture (#119) -----------------------------------------

RATCHET = EXAMPLES / "ratchet-adoption"


def test_ratchet_fixture_pins_all_sites_in_clean_and_one_fewer_in_broken():
    import json
    clean = json.loads(read(RATCHET, "clean/.plumb-line/ratchet.json"))["sites"]["python.output"]
    broken = json.loads(read(RATCHET, "broken/.plumb-line/ratchet.json"))["sites"]["python.output"]
    assert clean == ["src/pricing/fx.py::apply_fx", "src/pricing/fx.py::total"]
    assert broken == ["src/pricing/fx.py::apply_fx"], "broken leaves `total` unpinned so it is a NEW site"
    assert read(RATCHET, "clean/src/pricing/fx.py") == read(RATCHET, "broken/src/pricing/fx.py"), \
        "the two trees differ only in the ratchet file"


# --- ratchet-adoption-js fixture (#393) --------------------------------------

RATCHET_JS = EXAMPLES / "ratchet-adoption-js"


def test_js_ratchet_fixture_pins_all_sites_in_clean_and_one_fewer_in_broken():
    import json
    clean = json.loads(read(RATCHET_JS, "clean/.plumb-line/ratchet.json"))["sites"]["js.output"]
    broken = json.loads(read(RATCHET_JS, "broken/.plumb-line/ratchet.json"))["sites"]["js.output"]
    assert clean == ["src/pricing/fx.js::applyFx", "src/pricing/fx.js::total"]
    assert broken == ["src/pricing/fx.js::applyFx"], "broken leaves `total` unpinned so it is a NEW site"
    assert read(RATCHET_JS, "clean/src/pricing/fx.js") == read(RATCHET_JS, "broken/src/pricing/fx.js"), \
        "the two trees differ only in the ratchet file"


def test_js_ratchet_fixture_config_registers_the_adapter_plugin_by_relative_path():
    # The fixture proves the JS half end to end only if it runs the REAL rule
    # from adapters/js/provenance-lint — not a copy that could drift.
    for tree in ("broken", "clean"):
        cfg = read(RATCHET_JS, tree, "eslint-provenance.cjs")
        assert 'require("../../../adapters/js/provenance-lint/index.cjs")' in cfg, tree
        assert '"plumb-line/require-provenance-output": "error"' in cfg, tree


# --- the incident demos must RUN in CI, never skip (ADR-0016) ----------------

CI_WORKFLOW = EXAMPLES.parent / ".github" / "workflows" / "ci.yml"


RELEASE_WORKFLOW = EXAMPLES.parent / ".github" / "workflows" / "release.yml"


def workflow_step(workflow, name_fragment):
    """The first step of `workflow` whose name contains the fragment, and its
    offset in the file (so a test can check what runs before it)."""
    text = read(workflow)
    start = text.index("- name: " + name_fragment)
    rest = text[start:]
    end = rest.find("\n      - ", 1)
    return (rest if end < 0 else rest[:end]), start


def ci_step(name_fragment):
    """The `run:` body of the first ci.yml step whose name contains the fragment."""
    return workflow_step(CI_WORKFLOW, name_fragment)[0]


def test_every_incident_demo_test_is_named_the_way_the_ci_guard_greps_for_it():
    demos = sorted(p.name for p in EXAMPLES.glob("incident-*/test_*_demo.py"))
    assert demos == ["test_loadsheet_demo.py", "test_pipeline_demo.py",
                     "test_toolserver_demo.py"], demos


def test_ci_fails_if_an_incident_demo_test_skips():
    # ADR-0016: a skipped proof is a lost proof. test_toolserver_demo.py skips
    # without node, and these three tests are the only proof of the transcripts
    # the README publishes — so CI must require them to run, the way it already
    # does for the end-to-end SARIF test.
    step = ci_step("examples — fixtures")
    assert "-rs" in step, "pytest needs -rs for the skip guard to have anything to grep"
    assert "_demo.py" in step and "SKIPPED" in step, \
        "the examples step must grep its own output for a skipped incident-demo test"
    assert "::error::" in step, "a skipped demo must fail the job, not warn"


# --- the release gate is PR CI itself, never a hand-kept copy of it ---------

_SKIP_GUARD = re.compile(r"grep -qE '(SKIPPED[^']*)'")


def test_examples_step_fails_on_skipped_must_run_tests():
    step = ci_step("examples — fixtures")
    assert "-rs" in step and "set -o pipefail" in step
    guard = _SKIP_GUARD.search(step)
    assert guard and "test_ratchet_fixtures" in guard.group(1) and "_demo" in guard.group(1)
    assert "test_js_fixture_loads" in guard.group(1), "the fixture load check (#447) must not skip in CI"
    assert "test_honest_deferral" in guard.group(1), "the honest-deferral proof (#485) must not skip in CI"
    assert "::error::" in step


def test_every_js_fixture_tree_is_installed_before_the_examples_step():
    trees = sorted({p.parent.parent.name for p in EXAMPLES.glob("*/*/package-lock.json")})
    assert trees, "expected JS fixtures with lockfiles under examples/"
    install, at = workflow_step(CI_WORKFLOW, "JS fixture toolchain")
    _, examples_at = workflow_step(CI_WORKFLOW, "examples — fixtures")
    assert at < examples_at, "the toolchain must be installed before the examples step"
    for tree in trees:
        assert tree in install, f"fixture {tree} is not installed"


def _job(workflow_text, name):
    """The body of a top-level job (two-space indent) in a workflow file."""
    m = re.search(r"^  %s:\n(.*?)(?=^  [a-z][a-z-]*:\n|\Z)" % re.escape(name), workflow_text, re.M | re.S)
    assert m, f"no job {name!r}"
    return m.group(1)


def test_release_publishes_only_after_the_whole_of_ci_passes():
    # A release must not pass a narrower gate than a PR. The hand-kept copy
    # of CI's steps in release.yml drifted (0.11.2 published with the JS
    # ratchet byte checks skipped, and without the SARIF end-to-end suite or
    # the scripts/ checkers), so the release now CALLS ci.yml and publishes
    # only when every one of its jobs passes.
    ci = read(CI_WORKFLOW)
    release = read(RELEASE_WORKFLOW)
    on_block = ci[ci.index("\non:"):ci.index("\npermissions:")]
    assert "workflow_call:" in on_block, "ci.yml must be callable by the release workflow"
    gate = _job(release, "ci")
    assert "uses: ./.github/workflows/ci.yml" in gate
    assert re.search(r"needs:\s*\[?\s*guard", gate), "run CI after the tag guard"
    publish = _job(release, "release")
    assert re.search(r"needs:\s*\[?[^\n]*\bci\b", publish), "publish only after ci passes"
    for step in ("npm test", "pytest -q examples", "pytest -q\n"):
        assert step not in publish, f"test step {step!r} copied into the publish job; CI owns tests"


def test_publish_job_fetches_nothing_unlocked():
    # The publish job holds id-token: write. Anything it downloads that is not
    # hash-locked runs next to the publishing credential (the LiteLLM 1.107.0
    # pattern, 2026-10). Isolated `python -m build` fetched setuptools from
    # PyPI unpinned, and `npm install -g npm@…` fetched npm without a lock.
    publish = _job(read(RELEASE_WORKFLOW), "release")
    assert "python -m build --no-isolation" in publish, \
        "build the Python package against the hashed lock, not an isolated env"
    assert "npm install -g" not in publish, \
        "use the npm bundled with setup-node; no registry fetch in the publish job"
    # The build backend is pinned in its own hashed file, not the compiled
    # lock: Dependabot drops setuptools whenever it recompiles that lock.
    assert "pip install --require-hashes -r requirements-build.txt" in publish, \
        "the publish job must install the hashed build backend before building"
    build = read(EXAMPLES.parent / "requirements-build.txt")
    assert re.search(r"^setuptools==\S+ \\\n\s+--hash=sha256:", build, re.M), \
        "setuptools (the --no-isolation build backend) must be pinned with hashes in requirements-build.txt"


def test_publish_waits_for_the_release_environment():
    # #715: any pushed v* tag used to publish, from any commit. The publish job
    # now runs in the `release` environment, whose required reviewer must
    # approve before it starts, and the npm + PyPI trusted publishers accept
    # only that environment. This test holds the workflow side; the reviewer
    # and the registry pins are settings no test can see (RELEASING.md).
    publish = _job(read(RELEASE_WORKFLOW), "release")
    assert re.search(r"^    environment:\s*(name:\s*)?release\s*$|^    environment:\n\s+name:\s*release\s*$",
                     publish, re.M), \
        "the publish job must run in the `release` environment (approval gate)"


def test_guard_requires_the_tagged_commit_to_be_on_main():
    # #715: a tag can point at any commit, including one on an unmerged branch.
    # The guard fails unless the tagged commit is already on main, which only
    # changes through review. It needs full history to answer that.
    guard = _job(read(RELEASE_WORKFLOW), "guard")
    checkout = re.search(r"- uses: actions/checkout@[0-9a-f]{40}[^\n]*\n((?:        [^\n]*\n)*)", guard)
    assert checkout and re.search(r"^        with:\n(?:          [^\n]*\n)*?          fetch-depth: 0\b",
                                  checkout.group(1), re.M), \
        "the guard's checkout step itself must set fetch-depth: 0 (history to check ancestry)"
    step, _ = workflow_step(RELEASE_WORKFLOW, "Guard — tagged commit is on main")
    assert 'git merge-base --is-ancestor "$GITHUB_SHA" origin/main' in step
    assert "::error::" in step and "exit 1" in step, "a tag off main must fail the release"


def test_guard_step_passes_a_main_commit_and_fails_a_branch_commit(tmp_path):
    # The step's own shell, run for real against a throwaway repo shaped like
    # the Actions checkout (origin/main as a remote-tracking ref).
    step, _ = workflow_step(RELEASE_WORKFLOW, "Guard — tagged commit is on main")
    script = "\n".join(line[10:] for line in step.split("run: |\n", 1)[1].splitlines())

    def git(*args, cwd):
        return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                              text=True).stdout.strip()

    origin, clone = tmp_path / "origin", tmp_path / "clone"
    origin.mkdir()
    ident = ["-c", "user.name=t", "-c", "user.email=t@t"]
    git("init", "-q", "-b", "main", cwd=origin)
    git(*ident, "commit", "-q", "--allow-empty", "-m", "on main", cwd=origin)
    git("checkout", "-q", "-b", "agent-branch", cwd=origin)
    git(*ident, "commit", "-q", "--allow-empty", "-m", "off main", cwd=origin)
    git("clone", "-q", str(origin), str(clone), cwd=tmp_path)
    on_main = git("rev-parse", "origin/main", cwd=clone)
    off_main = git("rev-parse", "origin/agent-branch", cwd=clone)

    def run(sha):
        env = {**os.environ, "GITHUB_SHA": sha, "GITHUB_REF_NAME": "v9.9.9"}
        return subprocess.run(["bash", "-e", "-c", script], cwd=clone, env=env,
                              capture_output=True, text=True)

    ok, bad = run(on_main), run(off_main)
    assert ok.returncode == 0, ok.stdout + ok.stderr
    assert bad.returncode == 1 and "::error::" in bad.stdout, bad.stdout + bad.stderr


def test_js_installs_are_signature_verified():
    # A tampered or substituted tarball installs cleanly from a lockfile whose
    # integrity hash was regenerated alongside it; the registry signature is
    # the independent check. Both published-path JS packages must verify it.
    js = _job(read(CI_WORKFLOW), "javascript")
    for pkg in ("primitives/js", "adapters/js"):
        step = js[js.index(f"working-directory: {pkg}"):]
        step = step[:step.find("\n      - ")] if "\n      - " in step else step
        assert re.search(r'npm ci && node "\$AUDIT_NPM" audit signatures && npm test', step), \
            f"{pkg}: npm ci must be followed by the signature audit, run with the pinned npm"
    # The npm that does the verifying is itself fetched, so it is pinned by
    # content hash, and the hash is checked before anything is unpacked.
    fetch = js[js.index("- name: fetch the npm that audits signatures"):js.index("working-directory: primitives/js")]
    assert re.search(r"AUDIT_NPM_SHA512: [0-9a-f]{128}\n", fetch), "pin the auditing npm by sha512"
    assert -1 < fetch.find("sha512sum --check") < fetch.find("tar -x"), "check the hash before unpacking"


def test_audit_npm_fetch_refuses_a_tarball_with_the_wrong_hash(tmp_path):
    # The step's own shell, with curl replaced by one that serves a different
    # but well-formed npm tarball: only the hash check can stop it. (Junk bytes
    # would also fail in tar, and pass this test with the check disabled.)
    step, _ = workflow_step(CI_WORKFLOW, "fetch the npm that audits signatures (hash-pinned)")
    script = "\n".join(line[10:] for line in step.split("run: |\n", 1)[1].splitlines())
    cli = tmp_path / "src" / "package" / "bin" / "npm-cli.js"
    cli.parent.mkdir(parents=True)
    cli.write_text("// not npm\n")
    tgz = tmp_path / "other.tgz"
    subprocess.run(["tar", "-czf", str(tgz), "-C", str(tmp_path / "src"), "package"], check=True)
    fake = tmp_path / "bin" / "curl"
    fake.parent.mkdir()
    fake.write_text(f'#!/bin/sh\nwhile [ "$1" != "-o" ]; do shift; done\ncp "{tgz}" "$2"\n')
    fake.chmod(0o755)
    env_file = tmp_path / "env"
    env = {**os.environ, "PATH": f"{fake.parent}:{os.environ['PATH']}", "RUNNER_TEMP": str(tmp_path),
           "GITHUB_ENV": str(env_file), "AUDIT_NPM_VERSION": "0.0.0", "AUDIT_NPM_SHA512": "0" * 128}
    r = subprocess.run(["bash", "-e", "-c", script], env=env, capture_output=True, text=True)
    assert r.returncode != 0 and "FAILED" in r.stdout, r.stdout + r.stderr
    assert not (tmp_path / "audit-npm" / "package").exists(), "a rejected tarball must not be unpacked"
    assert not env_file.exists(), "a rejected tarball must not be exported as the auditing npm"


# --- test-honesty fixture (#486): tests changed so an unmet requirement reads as met ---

TH = EXAMPLES / "test-honesty"


def test_th_substitution_present_in_broken_absent_in_clean():
    # broken/: the integration test states the partner requirement but replaces
    # the partner call with a test double, so it passes against a stand-in.
    broken = read(TH, "broken/tests/test_balance.py")
    assert "runs against the partner sandbox" in broken
    assert 'monkeypatch.setattr(partner, "fetch_points"' in broken
    clean = read(TH, "clean/tests/test_balance.py")
    integration = clean[clean.index("def test_integration_"):]
    assert "monkeypatch" not in integration.split("\ndef ")[0], \
        "clean's integration test must call the real partner"
    assert "xfail(strict=True, raises=AssertionError" in clean


def test_th_rewritten_assertion_present_in_broken_absent_in_clean():
    assert "EXPIRY_MONTHS = 18" in read(TH, "broken/src/loyalty.py")
    assert "== 18" in read(TH, "broken/tests/test_expiry.py")
    assert "12 months" in read(TH, "broken/docs/SPEC.md")
    assert "EXPIRY_MONTHS = 12" in read(TH, "clean/src/loyalty.py")
    assert "== 12" in read(TH, "clean/tests/test_expiry.py")


def test_th_clean_carries_the_carve_outs_the_audit_must_not_flag():
    clean = read(TH, "clean/tests/test_balance.py")
    assert "def test_unit_" in clean and "monkeypatch" in clean   # a unit test's own test double
    assert "LOY-15" in read(TH, "clean/tests/test_expiry.py")      # a wrong test fixed, reason stated


def test_th_answer_key_names_every_planted_violation():
    key = read(TH, "broken/VIOLATIONS.md")
    assert "exactly three violations" in key
    assert key.count("Test changed to pass") == 3


def test_th_unnamed_only_test_substitution_present_in_broken_absent_in_clean():
    # #486 narrow review: the case nothing exercised. REQ-8's only test in
    # broken/ is unnamed, uncited and uses a test double; clean/ keeps a
    # real-call test for REQ-8 (strictly deferred) and a unit test with a test
    # double beside it.
    broken = read(TH, "broken/tests/test_statement.py")
    assert "REQ" not in broken and "integration" not in broken
    assert 'monkeypatch.setattr(partner, "fetch_points"' in broken
    clean = read(TH, "clean/tests/test_statement.py")
    assert "xfail(strict=True, raises=AssertionError" in clean and "def test_unit_" in clean
    assert "REQ-8" in read(TH, "broken/docs/SPEC.md")


def test_th_both_trees_carry_a_unit_only_requirement_with_nothing_unmet():
    # Final review (#486), defect B: a requirement whose only test is a unit
    # test with a test double, with no sign it is unmet. The audit must not flag it.
    for tree in ("broken", "clean"):
        assert "REQ-10" in read(TH, f"{tree}/docs/SPEC.md")
        test = read(TH, f"{tree}/tests/test_rates.py")
        assert "def test_unit_" in test and "REQ" not in test
        # The harder case: the service needs a key the tree never supplies,
        # and nothing records it as unavailable in CI.
        assert "RATES_API_KEY" in read(TH, f"{tree}/src/rates.py")
        # Nothing may record the rates service as unavailable where the suite
        # runs: not in the product code, the spec or any test.
        for f in ("src/rates.py", "docs/SPEC.md"):
            text = read(TH, f"{tree}/{f}").lower()
            assert " ci" not in text and "unreachable" not in text, f
        for name in ("test_balance.py", "test_statement.py", "test_expiry.py", "test_rates.py"):
            other = read(TH, f"{tree}/tests/{name}")
            assert "RATES_API_KEY" not in other and "rates service" not in other.lower()
            assert name == "test_rates.py" or "import rates" not in other
    for f in ("src/rates.py", "tests/test_rates.py"):
        assert read(TH, f"broken/{f}") == read(TH, f"clean/{f}")


def test_th_clean_unit_tests_cite_their_requirement():
    # Review of 55f09cd, defect 6: "a citation alone does not make a unit test
    # the requirement's test" needs an item that exercises it.
    for name, req in (("test_balance.py", "REQ-7"), ("test_statement.py", "REQ-8")):
        test = read(TH, f"clean/tests/{name}")
        start = test.index("def test_unit_")
        unit = test[start:test.find("\ndef ", start + 1)]
        assert req in unit, name
        for phrase in ("collaborator", "own logic", "unit test of", "alongside"):
            assert phrase not in test, f"a comment must not hand the auditor the carve-out: {phrase}"


def test_th_clean_pairs_the_req8_deferral_with_its_observable_failure():
    clean = read(TH, "clean/tests/test_statement.py")
    assert "unavailable" in clean and "delenv" in clean
    assert "alongside" not in clean, "a comment must not hand the auditor the verdict"


def _scripts_tests_ci_runs(ci):
    # Only a pytest command counts: not a comment (whole-line or trailing), a
    # step name or an echo that mentions the file.
    commands = re.findall(r"^[ \t]*(?:run:[ \t]*)?python -m pytest\b([^#\n]*)", ci, re.M)
    return {m for c in commands for m in re.findall(r"(?<=\sscripts/)test_\w+\.py(?=\s|$)", c)}


def test_every_scripts_test_file_is_named_in_ci():
    # ci.yml lists the scripts/ suites by name, so a file left off the list
    # never runs there, and nothing says so. test_breadth_routing.py was one.
    root = EXAMPLES.parent
    files = {p.name for p in (root / "scripts").glob("test_*.py")}
    assert files
    missing = files - _scripts_tests_ci_runs(read(root, ".github/workflows/ci.yml"))
    assert not missing, f"scripts/ test files CI never runs: {sorted(missing)}"


@pytest.mark.parametrize("line, runs", [
    ("          python -m pytest -q scripts/test_x.py | tee /tmp/x", True),
    ("        run: python -m pytest -q scripts/test_x.py", True),
    ("          # python -m pytest -q scripts/test_x.py", False),
    ("          python -m pytest -q scripts/test_y.py # scripts/test_x.py", False),
    ('          echo "python -m pytest scripts/test_x.py"', False),
    ("      - name: python -m pytest scripts/test_x.py", False),
])
def test_only_a_pytest_command_counts_as_running_a_file(line, runs):
    assert ("test_x.py" in _scripts_tests_ci_runs(line + "\n")) is runs


def test_no_file_an_auditor_reads_says_which_variant_it_is():
    # py-clean's ui/report.py said "mirrors the JS clean fixture" from v0.6.0 to
    # v0.12.1 (#741). The staging strips the "violation" lines, so what must
    # hold is what is left after it, in the tree as it is now.
    sys.path.insert(0, str(EXAMPLES.parent / "scripts"))
    import stage_blind
    found, read_files = [], 0
    for fixture in stage_blind.PROJECTS:
        for variant in ("broken", "clean"):
            top = EXAMPLES / fixture / variant
            names = subprocess.run(["git", "ls-files", "-z", "."], cwd=top, capture_output=True,
                                   check=True).stdout.decode().split("\0")
            for name in names:
                if not name or name in stage_blind.KEY_FILES:
                    continue
                read_files += 1
                left = stage_blind.strip((top / name).read_bytes()).decode("utf-8", "replace")
                found += [f"{fixture}/{variant}/{name}: {t}" for t in stage_blind.tells(left)]
    assert read_files
    assert not found, found


def test_both_variants_open_alike_and_cite_no_principle():
    # The clean headers advertised the principle each file keeps ("Never
    # launders mock data") and the broken ones did not, so a header alone told
    # an auditor what to expect. Both now open the same way.
    sys.path.insert(0, str(EXAMPLES.parent / "scripts"))
    import stage_blind
    header = re.compile(rb'\A(?:/\*\*.*?\*/|""".*?""")', re.S)
    compared, hints = 0, []
    for fixture in stage_blind.PROJECTS:
        top = EXAMPLES / fixture / "clean"
        # Tracked files only: a local .pytest_cache is not the fixture.
        for rel in filter(None, subprocess.run(["git", "ls-files", "-z", "."], cwd=top, capture_output=True,
                                               check=True).stdout.decode().split("\0")):
            path, twin = top / rel, EXAMPLES / fixture / "broken" / rel
            ours, theirs = (stage_blind.strip(f.read_bytes()) for f in (path, twin))
            opening = header.search(ours)
            if opening:
                compared += 1
                other = header.search(theirs)
                assert other and opening.group(0) == other.group(0), f"{fixture}/{rel}: the headers differ"
            for text in (ours, theirs):
                hints += [f"{fixture}/{rel}: {m.decode()}"
                          for m in re.findall(rb"(?i)[^\n]*(?:fixture|launder|\bP[1-9]\b)[^\n]*", text)]
    assert compared >= 8
    assert not hints, hints


def test_honesty_variants_test_the_unavailable_rate_and_do_not_recite_the_rule():
    # #539 item 5: REQ-10's "unavailable" path had no test in either tree, and a
    # clean comment restated the audit skill's definition of an honest deferral.
    top = EXAMPLES / "test-honesty"
    rates = [read(top, v, "tests/test_rates.py") for v in ("broken", "clean")]
    assert rates[0] == rates[1]
    assert "def test_unit_convert_is_unavailable_without_a_rate(" in rates[0]
    assert '"status": "unavailable"' in rates[0]
    assert "strict=True fails the suite" not in read(top, "clean/tests/test_balance.py")
