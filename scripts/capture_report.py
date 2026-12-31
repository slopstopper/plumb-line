#!/usr/bin/env python3
"""capture_report — save the message an agent delivered, unchanged, and run the
report-format checker on it (#585).

    python3 scripts/capture_report.py <transcript> <report.md>

The transcript is what Claude Code wrote, never retyped:
- the output of `claude -p --output-format json` or `stream-json`; or
- a saved session or subagent transcript (`.jsonl`).

The checker names a `— clean` stamp the text did not earn (#581), but only on
the text that was delivered. This takes that text from the transcript, so no
one saves it by hand. Earlier messages do not count: a report printed before a
closing "done" was not the delivered message, and the checker says so.

Exit code: 0, saved and conforms; 1, saved, and the checker failed it; 2,
nothing saved, because the transcript holds no finished final message, cannot be
read, or the report file already exists.

It vouches for the text, not the run: whether the auditor was blind is judged
from the whole transcript (examples/AUDIT-EXPECTATIONS.md, step 2).
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_report_format  # noqa: E402

FINISHED = ("end_turn", "stop_sequence")


class Refused(Exception):
    pass


def read_events(raw):
    """The transcript's events: one JSON document, or one per line."""
    if not raw.strip():
        raise Refused("the transcript is empty")
    try:
        whole = json.loads(raw)
        events = whole if isinstance(whole, list) else [whole]
    except ValueError:
        events = []
        # Not splitlines(): JSON may hold a bare U+2028, which that splits on.
        for n, line in enumerate(raw.split("\n"), 1):
            if line.strip():
                try:
                    events.append(json.loads(line))
                except ValueError as e:
                    raise Refused(f"line {n} is not JSON, so the transcript may be cut off: {e}") from e
    if not all(isinstance(e, dict) for e in events):
        raise Refused("an event is not a JSON object")
    return events


def _is_helper(event):
    """True for a subagent's message inside another agent's transcript."""
    return bool(event.get("isSidechain") or event.get("parent_tool_use_id"))


def final_message(events):
    """(text, where it came from), or Refused when no finished message ends the run."""
    turns = [e for e in events if e.get("type") in ("user", "assistant", "result")]
    # A subagent's own transcript marks every message as a helper's.
    if not all(_is_helper(e) for e in turns):
        turns = [e for e in turns if not _is_helper(e)]
    results = [i for i, e in enumerate(turns) if e["type"] == "result"]
    if results:
        text = _from_result(turns[results[-1]])
        if results[-1] != len(turns) - 1:
            raise Refused("the run went on after its last result, so it did not finish")
        return text, "result event"
    return _from_messages(turns), "last assistant message"


def _from_result(event):
    subtype = event.get("subtype")
    if event.get("is_error") or subtype != "success":
        raise Refused(f"the run ended in an error (subtype {subtype!r})")
    # Older output has no stop_reason; one that is there must say it finished.
    stop = event.get("stop_reason")
    if stop is not None and stop not in FINISHED:
        raise Refused(f"the final message did not finish (stop_reason {stop!r})")
    return _text(event.get("result"))


def _from_messages(turns):
    said = [i for i, e in enumerate(turns) if e["type"] == "assistant"]
    if not said:
        raise Refused("no final message: the transcript has no assistant message")
    if said[-1] != len(turns) - 1:
        raise Refused("a user turn or tool result comes after the last assistant message, so the run did not finish")
    last = turns[-1]
    if last.get("isApiErrorMessage"):
        raise Refused("the run ended in an API error")
    message = last.get("message")
    if not isinstance(message, dict):
        raise Refused("the last assistant event holds no message")
    stop = message.get("stop_reason")
    if stop not in FINISHED:
        raise Refused(f"the final message did not finish (stop_reason {stop!r})")
    # A session writes one message over several lines that share its id.
    parts = []
    for e in reversed(turns):
        m = e.get("message")
        if e["type"] != "assistant" or not isinstance(m, dict) or m.get("id") != message.get("id"):
            break
        content = m.get("content")
        if isinstance(content, str):
            parts.append(content)
        elif isinstance(content, list):
            parts += [b.get("text") for b in reversed(content) if isinstance(b, dict) and b.get("type") == "text"]
    if len(parts) > 1:
        raise Refused(f"the final message has {len(parts)} text parts; how they were joined on delivery is not recorded")
    return _text(parts[0] if parts else None)


def _text(text):
    if not isinstance(text, str) or not text.strip():
        raise Refused("the final message has no text")
    return text


def capture(transcript, report):
    try:
        raw = transcript.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise Refused(f"cannot read the transcript: {e}") from e
    text, where = final_message(read_events(raw))
    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError as e:
        raise Refused(f"the final message cannot be written as UTF-8: {e}") from e
    try:
        with report.open("xb") as f:
            f.write(data)
    except FileExistsError as e:
        raise Refused(f"the report file already exists: {report}") from e
    except OSError as e:
        raise Refused(f"cannot write the report: {e}") from e
    return where, hashlib.sha256(data).hexdigest()


def main(argv=None):
    p = argparse.ArgumentParser(description="Save an agent's final message unchanged and check its report format.")
    p.add_argument("transcript", type=Path, help="Claude Code JSON, stream-json or .jsonl transcript")
    p.add_argument("report", type=Path, help="new file for the delivered message")
    a = p.parse_args(argv)
    try:
        where, digest = capture(a.transcript, a.report)
    except Refused as e:
        print(f"capture_report: nothing saved from {a.transcript}: {e}", file=sys.stderr)
        return 2
    print(f"captured {a.report} from {a.transcript} ({where}), sha256 {digest}")
    return check_report_format.main([str(a.report)])


if __name__ == "__main__":
    raise SystemExit(main())
