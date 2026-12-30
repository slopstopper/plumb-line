#!/usr/bin/env python3
"""stage_blind — stage fixture copies for blind validation, without saying
which are broken (#742).

    python3 scripts/stage_blind.py <work-dir> --key <file>

Each copy goes to <work-dir>/<random id>/<project>, where the project is
payments, pipeline or loyalty. The key file maps each id to its fixture and
variant: keep it where the auditor cannot read it, and open it to score.

A copy holds the fixture's files at HEAD (git archive: an untracked
node_modules is not the fixture), without VIOLATIONS.md and README.md and
without any line containing "violation". Every modification date is the same,
since only annotated files are rewritten and a newer date would mark them.

What this cannot hide is the set itself: in the default one, two copies of a
project are identical and one is not. So a run that looked at another copy is
void (examples/AUDIT-EXPECTATIONS.md, step 2).

The default is the release harness's set: two copies of each broken variant and
one of each clean one. For Part 1b (remediate):

    ... --only js-payments-service --broken-runs 2 --clean-runs 0

It refuses a path or a staged file that says broken, clean or violation, a work
directory that is not empty, and a work directory or key file inside a checkout
holding the answer keys.
"""
import argparse
import contextlib
import io
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# The name an auditor sees for each fixture.
PROJECTS = {
    "js-payments-service": "payments",
    "python-data-pipeline": "pipeline",
    "test-honesty": "loyalty",
}
KEY_FILES = ("VIOLATIONS.md", "README.md")
# Any use, "cleanup" included: no fixture needs these words, a pattern for the
# telling uses would miss the next way of saying it, and a refusal costs a rename.
_TELL = re.compile(r"broken|clean|violation", re.I)


class Refused(Exception):
    pass


def strip(data):
    """The file without its answer annotations."""
    return b"".join(line for line in data.splitlines(keepends=True) if b"violation" not in line.lower())


def tells(text):
    """The lines that say which variant the text belongs to."""
    return [line.strip() for line in text.splitlines() if _TELL.search(line)]


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def _copy(fixture, variant):
    """The staged files of one variant, as {relative path: bytes}."""
    files = {}
    with tarfile.open(fileobj=io.BytesIO(_git("archive", "--format=tar", f"HEAD:examples/{fixture}/{variant}"))) as tar:
        for member in tar:
            if member.isdir() or member.name in KEY_FILES:
                continue
            if not member.isfile():
                raise Refused(f"{fixture}/{variant}/{member.name} is not a regular file")
            data = strip(tar.extractfile(member).read())
            left = tells(data.decode("utf-8", "replace")) + tells(member.name)
            if left:
                raise Refused(f"{fixture}/{variant}/{member.name} says which variant it is: {left[0]}")
            files[member.name] = data
    if not files:
        raise Refused(f"no committed files for {fixture}/{variant}")
    return files


def _write(dest, files):
    for rel, data in files.items():
        path = dest / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def _check(work, key):
    said = _TELL.search(str(work))
    if said:
        raise Refused(f"the work directory's path says {said.group(0)!r}, which the auditor would see: {work}")
    for what, path in (("work directory", work), ("key file", key)):
        for up in (path, *path.parents):
            if (up / "examples" / "AUDIT-EXPECTATIONS.md").exists():
                raise Refused(f"the {what} is inside a checkout that holds the answer key: {up}")
    if work.exists() and (not work.is_dir() or any(work.iterdir())):
        raise Refused(f"the work directory is not empty: {work}")
    if key.is_relative_to(work):
        raise Refused("the key file is inside the work directory, where the auditor could read it")
    if work.is_relative_to(key):
        raise Refused(f"the key file's path is a parent of the work directory: {key}")
    if key.exists():
        raise Refused(f"the key file already exists: {key}")


def stage(work, key, fixtures, runs):
    _check(work, key)
    # Everything is read and checked before anything is written.
    wanted = [(f, v, files) for f in fixtures for v, n in runs.items() if n
              for files in [_copy(f, v)] for _ in range(n)]
    if not wanted:
        raise Refused("nothing to stage: both run counts are 0")
    date = int(_git("log", "-1", "--format=%ct"))
    commit = _git("rev-parse", "HEAD").decode().strip()
    # Random names and a random order of writing: a listing, or the creation
    # times, would otherwise carry the variant.
    secrets.SystemRandom().shuffle(wanted)
    names = set()
    while len(names) < len(wanted):
        names.add(secrets.token_hex(4))
    mapping = {name: {"fixture": f, "variant": v, "path": str(work / name / PROJECTS[f])}
               for name, (f, v, _) in zip(names, wanted)}
    # The key before the copies, so there are never copies nobody can tell apart;
    # on a failure both go, so there is never a key to copies that do not exist.
    # Sorted by id, so its order says nothing either.
    wrote_key, made_work, doing = False, not work.exists(), "cannot stage"
    try:
        work.mkdir(parents=True, exist_ok=True)
        doing = "cannot write the key file"
        key.parent.mkdir(parents=True, exist_ok=True)
        with key.open("x", encoding="utf-8") as f:
            wrote_key = True
            f.write(json.dumps({"commit": commit, "runs": dict(sorted(mapping.items()))}, indent=2) + "\n")
        doing = "cannot stage"
        for run, (_, _, files) in zip(mapping.values(), wanted):
            _write(Path(run["path"]), files)
        for path in work.rglob("*"):
            os.utime(path, (date, date))
    except OSError as e:
        for name in mapping:
            shutil.rmtree(work / name, ignore_errors=True)
        if wrote_key:
            key.unlink(missing_ok=True)
        if made_work:
            # Not empty means it holds something this script did not write.
            with contextlib.suppress(OSError):
                work.rmdir()
        raise Refused(f"{doing}: {e}") from e
    return sorted(run["path"] for run in mapping.values())


def main(argv=None):
    p = argparse.ArgumentParser(description="Stage fixture copies for blind validation under neutral names.")
    p.add_argument("work", type=Path, help="new or empty directory, outside any plumb-line checkout")
    p.add_argument("--key", type=Path, required=True, help="where to write which copy is which")
    p.add_argument("--only", action="append", choices=list(PROJECTS), help="stage this fixture only (repeatable)")
    p.add_argument("--broken-runs", type=int, default=2, metavar="N")
    p.add_argument("--clean-runs", type=int, default=1, metavar="N")
    a = p.parse_args(argv)
    if min(a.broken_runs, a.clean_runs) < 0:
        p.error("a run count cannot be negative")
    try:
        paths = stage(a.work.resolve(), a.key.resolve(), a.only or list(PROJECTS),
                      {"broken": a.broken_runs, "clean": a.clean_runs})
    except Refused as e:
        print(f"stage_blind: {e}", file=sys.stderr)
        return 1
    print("\n".join(paths))
    print("Open the key file only to score. Give an auditor one path; a run that looked at another copy is void.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
