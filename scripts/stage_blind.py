#!/usr/bin/env python3
"""stage_blind — stage fixture copies for blind validation, without saying
which are broken (#742).

    python3 scripts/stage_blind.py <work-dir> --key <file>

Each copy goes to <work-dir>/<random id>/<project>, where the project is
payments, pipeline or loyalty. The key file maps each id to its fixture and
variant: keep it where the auditor cannot read it, and open it to score.

A copy holds the fixture's files at HEAD (git archive: an untracked
node_modules is not the fixture), without VIOLATIONS.md and README.md and
without any line containing "violation". Every date is the same, since
only annotated files are rewritten and a newer date would mark them.

The default is the release harness's set: two copies of each broken variant and
one of each clean one. For Part 1b (remediate):

    ... --only js-payments-service --broken-runs 2 --clean-runs 0

It refuses a work directory whose path says broken, clean or violation, that is
not empty, or that sits in a checkout holding the answer keys.
"""
import argparse
import io
import json
import os
import re
import secrets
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
_PATH_TELL = re.compile(r"broken|clean|violation", re.I)
# "clean" and "broken" are ordinary words in code, so in a file they count only
# beside a word for the example, or as the folder of a named fixture.
_TEXT_TELL = re.compile(
    r"violation|\b(?:clean|broken)[ /_-]+(?:fixture|variant|example|twin|tree|copy)"
    r"|\b(?:" + "|".join(map(re.escape, PROJECTS)) + r")/(?:clean|broken)\b", re.I)


class Refused(Exception):
    pass


def strip(data):
    """The file without its answer annotations."""
    return b"".join(line for line in data.splitlines(keepends=True) if b"violation" not in line.lower())


def tells(text):
    """The lines that say which variant the text belongs to."""
    return [line.strip() for line in text.splitlines() if _TEXT_TELL.search(line)]


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def _copy(fixture, variant):
    """The staged files of one variant, as {relative path: (bytes, executable)}."""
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
            files[member.name] = (data, bool(member.mode & 0o100))
    if not files:
        raise Refused(f"no committed files for {fixture}/{variant}")
    return files


def _check(work, key):
    said = _PATH_TELL.search(str(work))
    if said:
        raise Refused(f"the work directory's path says {said.group(0)!r}, which the auditor would see: {work}")
    for up in (work, *work.parents):
        if (up / "examples" / "AUDIT-EXPECTATIONS.md").exists():
            raise Refused(f"the work directory is inside a checkout that holds the answer key: {up}")
    if work.exists() and (not work.is_dir() or any(work.iterdir())):
        raise Refused(f"the work directory is not empty: {work}")
    if key.is_relative_to(work):
        raise Refused("the key file is inside the work directory, where the auditor could read it")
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
    mapping = {}
    for fixture, variant, files in wanted:
        # Random, so neither the name nor the listing order carries the variant.
        name = secrets.token_hex(4)
        while name in mapping:
            name = secrets.token_hex(4)
        dest = work / name / PROJECTS[fixture]
        for rel, (data, executable) in files.items():
            path = dest / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            path.chmod(0o755 if executable else 0o644)
        mapping[name] = {"fixture": fixture, "variant": variant, "path": str(dest)}
    for path in work.rglob("*"):
        os.utime(path, (date, date))
    key.parent.mkdir(parents=True, exist_ok=True)
    # Sorted by id, so the file's order says nothing either.
    record = {"commit": _git("rev-parse", "HEAD").decode().strip(), "runs": dict(sorted(mapping.items()))}
    key.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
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
    print("Open the key file only to score. Do not give its path to an auditor.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
