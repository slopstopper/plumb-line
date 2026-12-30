"""test_stage_blind — a blind run's staged copy must not say which variant it is
(#742, #741).

The v0.12.0 auditors worked in folders named js-broken-1, py-clean and so on,
and every report printed the name. stage_blind.py stages under neutral names in
a random order and writes the mapping somewhere else.

Run from the repo root:  python3 -m pytest -q scripts/test_stage_blind.py
"""
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import stage_blind  # noqa: E402

SCRIPT = ROOT / "scripts" / "stage_blind.py"


@pytest.fixture
def room():
    # Not tmp_path: pytest names it after the test, and a name here may say
    # "clean" or "broken", which the script rightly refuses.
    with tempfile.TemporaryDirectory(prefix="room") as d:
        yield Path(d).resolve()


def _run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], cwd=ROOT,
                          capture_output=True, text=True)


def _stage(room, *extra):
    r = _run(room / "work", "--key", room / "key.json", *extra)
    assert r.returncode == 0, r.stdout + r.stderr
    return json.loads((room / "key.json").read_text()), r


def _committed(rel):
    out = subprocess.run(["git", "ls-tree", "-r", "-z", "--name-only", f"HEAD:{rel}"], cwd=ROOT,
                         capture_output=True, check=True).stdout
    return {p.decode() for p in out.split(b"\0") if p} - {"VIOLATIONS.md", "README.md"}


def test_the_default_is_the_release_harness_set(room):
    key, _ = _stage(room)
    counts = {}
    for run in key["runs"].values():
        k = (run["fixture"], run["variant"])
        counts[k] = counts.get(k, 0) + 1
    assert counts == {(f, v): n for f in stage_blind.PROJECTS for v, n in (("broken", 2), ("clean", 1))}
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    assert key["commit"] == head


def test_each_copy_is_the_committed_fixture_without_its_answer_key(room):
    key, _ = _stage(room)
    for run in key["runs"].values():
        dest = Path(run["path"])
        rel = f"examples/{run['fixture']}/{run['variant']}"
        staged = {str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file()}
        assert staged == _committed(rel) and staged
        for name in staged:
            want = subprocess.run(["git", "show", f"HEAD:{rel}/{name}"], cwd=ROOT,
                                  capture_output=True, check=True).stdout
            kept = b"".join(line for line in want.splitlines(keepends=True) if b"violation" not in line.lower())
            assert (dest / name).read_bytes() == kept, name


def test_nothing_outside_the_key_says_which_variant_a_copy_is(room):
    key, r = _stage(room)
    said = r.stdout + r.stderr + "\n".join(str(p) for p in (room / "work").rglob("*"))
    assert not re.search(r"broken|clean|violation", said, re.I)
    # The stripping rewrites only files that carried an annotation, so a newer
    # modification date would mark a broken copy.
    dates = {p.stat().st_mtime for p in (room / "work").rglob("*")}
    assert len(dates) == 1
    for name, run in key["runs"].items():
        assert Path(run["path"]) == room / "work" / name / stage_blind.PROJECTS[run["fixture"]]


def test_the_listing_order_does_not_give_the_variant_away(room):
    orders = set()
    for i in range(12):
        (room / str(i)).mkdir()
        key, _ = _stage(room / str(i), "--only", "python-data-pipeline")
        orders.add(tuple(key["runs"][n]["variant"] for n in sorted(key["runs"])))
    assert len(orders) > 1


def test_the_copies_are_written_in_a_random_order(room, monkeypatch):
    # Creation time, and on some file systems the raw listing, follow the order
    # of writing, which nothing can reset afterwards.
    orders = set()
    for i in range(12):
        written = []
        monkeypatch.setattr(stage_blind, "_write", lambda dest, files: written.append(str(dest)))
        key = room / f"{i}.json"
        stage_blind.stage(room / f"w{i}", key, ["python-data-pipeline"], {"broken": 2, "clean": 1})
        variant = {r["path"]: r["variant"] for r in json.loads(key.read_text())["runs"].values()}
        orders.add(tuple(variant[d] for d in written))
    assert len(orders) > 1


def test_only_and_the_run_counts_pick_what_is_staged(room):
    key, _ = _stage(room, "--only", "js-payments-service", "--broken-runs", "3", "--clean-runs", "0")
    assert [(r["fixture"], r["variant"]) for r in key["runs"].values()] == [("js-payments-service", "broken")] * 3


@pytest.mark.parametrize("dest, key, why", [
    ("py-clean/work", "key.json", "says"),
    ("Broken", "key.json", "says"),
    ("work", "work/key.json", "inside"),
    ("full", "key.json", "empty"),
    ("clone/work", "key.json", "answer key"),
    ("work", "old.json", "exists"),
    ("violation-runs", "key.json", "says"),
    ("link", "key.json", "says"),
    ("cleanruns", "key.json", "says"),
    ("file/work", "key.json", "cannot stage"),
    ("work", "link-key/key.json", "inside"),
    ("work", "clone/key.json", "answer key"),
    ("a/b", "a", "key file"),
    ("work", "old.json/key.json", "key file"),
])
def test_a_staging_that_would_leak_or_overwrite_is_refused(room, dest, key, why):
    (room / "full").mkdir()
    (room / "full" / "mine.txt").write_text("keep")
    (room / "old.json").write_text("keep")
    (room / "clone" / "examples").mkdir(parents=True)
    (room / "clone" / "examples" / "AUDIT-EXPECTATIONS.md").write_text("answers")
    (room / "clean").mkdir()
    (room / "link").symlink_to(room / "clean")
    (room / "file").write_text("keep")
    (room / "link-key").symlink_to(room / "work")
    before = sorted(room.rglob("*"))
    r = _run(room / dest, "--key", room / key)
    assert r.returncode != 0 and why in r.stderr, r.stdout + r.stderr
    assert sorted(room.rglob("*")) == before
    assert (room / "old.json").read_text() == "keep"


def test_a_failure_while_copying_leaves_neither_copies_nor_a_key(room, monkeypatch):
    real, calls = stage_blind._write, []

    def full_disk(dest, files):
        calls.append(dest)
        if len(calls) == 2:
            raise OSError("No space left on device")
        real(dest, files)
    monkeypatch.setattr(stage_blind, "_write", full_disk)
    with pytest.raises(stage_blind.Refused, match="No space left"):
        stage_blind.stage(room / "work", room / "key.json", ["test-honesty"], {"broken": 2, "clean": 1})
    assert not list(room.iterdir())


@pytest.mark.parametrize("already_there", [False, True])
def test_a_failed_staging_keeps_what_it_did_not_make(room, monkeypatch, already_there):
    # An empty work directory the user made, or a file that turned up in ours.
    work = room / "work"
    if already_there:
        work.mkdir()

    def fail(dest, files):
        if not already_there:
            (work / ".DS_Store").write_text("theirs")
        raise OSError("No space left on device")
    monkeypatch.setattr(stage_blind, "_write", fail)
    with pytest.raises(stage_blind.Refused, match="No space left"):
        stage_blind.stage(work, room / "key.json", ["test-honesty"], {"clean": 1})
    assert work.is_dir() and not (room / "key.json").exists()
    assert [p.name for p in work.iterdir()] == ([] if already_there else [".DS_Store"])


def test_staging_inside_this_repository_is_refused(room):
    dest = ROOT / "scratch-stage"
    assert not dest.exists()
    try:
        r = _run(dest, "--key", room / "key.json")
        assert r.returncode != 0 and not dest.exists()
    finally:
        shutil.rmtree(dest, ignore_errors=True)


@pytest.mark.parametrize("args", [("--broken-runs", "0", "--clean-runs", "0"), ("--broken-runs", "-1")])
def test_a_run_count_that_stages_nothing_or_makes_no_sense_is_refused(room, args):
    r = _run(room / "work", "--key", room / "key.json", *args)
    assert r.returncode != 0 and not list(room.iterdir()), r.stdout


@pytest.mark.parametrize("name, body, kind, why", [
    ("report.py", b"# mirrors the clean JS fixture\n", tarfile.REGTYPE, "says"),
    ("py_clean.py", b"x = 1\n", tarfile.REGTYPE, "says"),
    ("link", b"", tarfile.SYMTYPE, "regular file"),
])
def test_a_fixture_that_gives_itself_away_is_not_staged(room, monkeypatch, name, body, kind, why):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        info = tarfile.TarInfo(name)
        info.size, info.type = len(body), kind
        tar.addfile(info, io.BytesIO(body))
    monkeypatch.setattr(stage_blind, "_git", lambda *a: buf.getvalue())
    with pytest.raises(stage_blind.Refused, match=why):
        stage_blind.stage(room / "work", room / "key.json", ["test-honesty"], {"clean": 1})
    assert not list(room.iterdir())


@pytest.mark.parametrize("line, tell", [
    ("# mirrors the JS clean fixture (ui/checkout.js).", True),
    ("// the broken variant returns no lineage", True),
    ("see js-payments-service/clean for the honest one", True),
    ("// VIOLATION P2: upward import", True),
    ("# mirrors the clean JS fixture", True),
    ("see py-clean", True),
    ("js_broken = 1", True),
    ("fixture: clean", True),
    ("mirrors cleanFixture", True),
    ("isBroken = true", True),
    ("the total is rounded to two places", False),
])
def test_a_line_that_names_the_variant_is_a_tell(line, tell):
    assert bool(stage_blind.tells(line)) is tell
