#!/usr/bin/env python3
"""capture_report — save the message an agent delivered, unchanged, and run the
report-format checker on it (#585).

    python3 scripts/capture_report.py <transcript> <report.md>

The transcript is what Claude Code wrote, never retyped:
- the output of `claude -p --output-format stream-json --verbose`; or
- a saved session or subagent transcript (`.jsonl`).
Plain `--output-format json` is refused: it holds only the result, which cannot
show that a report was cut at the output limit.

The checker names a `— clean` stamp the text did not earn (#581), but only on
the text that was delivered. This takes that text from the transcript, so no
one saves it by hand. A subagent that Claude Code told to deliver by a
`SubagentHandback` call is read from that call, and refused without one.
Earlier messages do not count: after a closing "done", the "done" is what was
delivered, and it fails the check as no report.

Exit code: 0, saved and conforms; 1, saved, and the checker failed it or could
not run (its output says which); 2, nothing saved, and the reason is printed.
Exit 2 is not a format fail, and does not prove that nothing was delivered.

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
RESUME = "Output token limit hit."
CUT = "the final message goes on from one cut at the output limit, so it may hold only the end of the report"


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
    """(text, where it came from), or Refused when the transcript does not end in a delivered message."""
    turns = [e for e in events if e.get("type") in ("user", "assistant", "result")]
    # A subagent's own transcript marks every message as a helper's.
    if turns and all(_is_helper(e) for e in turns):
        if any(_handback_call(e) or _told_to_hand_back(e) for e in turns):
            return _from_handback(turns), "SubagentHandback call"
    else:
        turns = [e for e in turns if not _is_helper(e)]
    results = [i for i, e in enumerate(turns) if e["type"] == "result"]
    if not results:
        return _from_messages(turns), "last assistant message"
    result = turns[results[-1]]
    # A run of several turns starts each one with an init event.
    rest = events[next(i for i, e in enumerate(events) if e is result) + 1:]
    if results[-1] != len(turns) - 1 or any(e.get("subtype") == "init" for e in rest):
        raise Refused("the run went on after its last result, so it did not finish")
    _check_result(result)
    said = [e for e in turns if e["type"] != "result"]
    if not said:
        raise Refused("it holds only the result, which cannot show that a report was cut; use --output-format stream-json --verbose")
    # The messages say what was delivered; the result only confirms it.
    text = _from_messages(said, finished=True)
    if text != result.get("result"):
        raise Refused("the result differs from the agent's last message, so which was delivered is not known")
    return text, "last assistant message, same as the result event"


def _message(event):
    message = event.get("message")
    return message if isinstance(message, dict) else {}


def _blocks(event):
    content = _message(event).get("content")
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []


def _handback_call(event):
    if event["type"] != "assistant":
        return None
    return next((b for b in _blocks(event) if b.get("type") == "tool_use" and b.get("name") == "SubagentHandback"), None)


def _told_to_hand_back(event):
    """True for Claude Code's own instruction to deliver by the tool; a prompt that only names it is not one."""
    return bool(event.get("isMeta")) and any("SubagentHandback" in str(b.get("text", "")) for b in _blocks(event))


def _from_handback(turns):
    """Some subagents deliver by this tool call, and not by their last message."""
    calls = [i for i, e in enumerate(turns) if _handback_call(e)]
    if not calls:
        raise Refused("the subagent was told to deliver by SubagentHandback and never did")
    at = calls[-1]
    call = _handback_call(turns[at])
    rest = turns[at + 1:]
    if len(rest) != 1 or not _accepted(rest[0], call.get("id")):
        raise Refused("the transcript does not end with a SubagentHandback call that succeeded")
    if _continues_a_cut(turns[:_first_event(turns, at)]):
        raise Refused(CUT)
    given = call.get("input")
    return _text(given.get("message") if isinstance(given, dict) else None)


def _accepted(event, call_id):
    for b in _blocks(event):
        if b.get("type") == "tool_result" and b.get("tool_use_id") == call_id and not b.get("is_error"):
            content = b.get("content")
            if isinstance(content, list):
                content = "".join(str(c.get("text", "")) for c in content if isinstance(c, dict))
            try:
                reply = json.loads(content)
            except (TypeError, ValueError):
                return False
            return isinstance(reply, dict) and reply.get("success") is True
    return False


def _check_result(event):
    subtype = event.get("subtype")
    if event.get("is_error") or subtype != "success":
        raise Refused(f"the run ended in an error (subtype {subtype!r})")
    _check_stop(event.get("stop_reason"), finished=True)


def _check_stop(stop, finished):
    # stream-json leaves a message's stop_reason empty; its result says it finished.
    if stop not in FINISHED and not (finished and stop is None):
        raise Refused(f"the final message did not finish (stop_reason {stop!r})")


def _from_messages(turns, finished=False):
    if not any(e["type"] == "assistant" for e in turns):
        raise Refused("no final message: the transcript has no assistant message")
    last = turns[-1]
    if last["type"] != "assistant":
        raise Refused("a user turn or tool result comes after the last assistant message, so it does not end with a delivered one")
    message = _message(last)
    if last.get("isApiErrorMessage") or last.get("error") or message.get("model") == "<synthetic>":
        raise Refused("the last message was not written by the agent: Claude Code put it there, for example for an API error")
    _check_stop(message.get("stop_reason"), finished)
    first = _first_event(turns, len(turns) - 1)
    if _continues_a_cut(turns[:first]):
        raise Refused(CUT)
    parts = [b.get("text") for e in turns[first:] for b in _blocks(e) if b.get("type") == "text"]
    if len(parts) > 1:
        raise Refused(f"the final message has {len(parts)} text parts; how they were joined on delivery is not recorded")
    return _text(parts[0] if parts else None)


def _first_event(turns, last):
    """Where a message starts: it can be written over several events that share its id."""
    first = last
    while first and turns[first - 1]["type"] == "assistant" and _message(turns[first - 1]).get("id") == _message(turns[last]).get("id"):
        first -= 1
    return first


def _continues_a_cut(before):
    """True when Claude Code told the agent to resume after hitting the output limit."""
    for e in reversed(before):
        if e["type"] == "assistant":
            return _message(e).get("stop_reason") == "max_tokens"
        # stream-json does not say max_tokens, but it does hold the instruction.
        if any(str(b.get("text", "")).startswith(RESUME) for b in _blocks(e)):
            return True
        if not (e.get("isMeta") or e.get("isSynthetic")):
            return False
    return False


def _text(text):
    if not isinstance(text, str) or not text.strip():
        raise Refused("the final message has no text")
    return text


def capture(transcript, report):
    try:
        events = read_events(transcript.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, RecursionError) as e:
        raise Refused(f"cannot read the transcript: {e}") from e
    text, where = final_message(events)
    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError as e:
        raise Refused(f"the final message cannot be written as UTF-8: {e}") from e
    created = False
    try:
        with report.open("xb") as f:
            created = True
            f.write(data)
    except FileExistsError as e:
        raise Refused(f"the report file already exists: {report}") from e
    except OSError as e:
        if created:
            report.unlink(missing_ok=True)
        raise Refused(f"cannot write the report: {e}") from e
    return where, hashlib.sha256(data).hexdigest()


def main(argv=None):
    p = argparse.ArgumentParser(description="Save an agent's final message unchanged and check its report format.")
    p.add_argument("transcript", type=Path, help="Claude Code stream-json output or .jsonl transcript")
    p.add_argument("report", type=Path, help="new file for the delivered message")
    a = p.parse_args(argv)
    # The checker prints non-ASCII marks; a terminal that lacks them must not lose the verdict.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    try:
        where, digest = capture(a.transcript, a.report)
    except Refused as e:
        print(f"capture_report: nothing saved from {a.transcript}: {e}", file=sys.stderr)
        return 2
    print(f"captured {a.report} from {a.transcript} ({where}), sha256 {digest}")
    return check_report_format.main([str(a.report)])


if __name__ == "__main__":
    raise SystemExit(main())
