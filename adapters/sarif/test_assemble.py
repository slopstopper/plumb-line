# adapters/sarif/test_assemble.py
"""Tests for adapters/sarif/assemble.py — the SARIF assembler (#118).

Run from the repo root:  python3 -m pytest -q adapters/sarif
"""
import importlib.util
import json
import os
import re

import pytest

from adapters.sarif import assemble as A

_FX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")


def _fx(name):
    with open(os.path.join(_FX, name), encoding="utf-8") as fh:
        return fh.read()


def test_rules_catalogue_is_the_spec_list():
    assert sorted(A.RULES) == sorted(["PL/boundary", "PL/PB1", "PL/PB2", "PL/PB3", "PL/PB4",
                                      "PL/untagged-output", "PL/baseline-invalid",
                                      "PL/tool-missing", "PL/unparsed",
                                      "PL/ratchet-invalid", "PL/ratchet-stale"])
    for rid, r in A.RULES.items():
        assert set(r) == {"name", "shortDescription", "helpUri", "level"}, rid
        assert r["level"] in ("error", "warning", "note")
    assert A.RULES["PL/unparsed"]["level"] == "warning"
    assert A.RULES["PL/ratchet-stale"]["level"] == "note"
    assert A.RULES["PL/ratchet-invalid"]["level"] == "error"


def test_result_carries_site_default_none():
    assert A.result("PL/boundary", "m")["site"] is None
    assert A.result("PL/untagged-output", "m", site="f")["site"] == "f"


def test_parse_provenance_lint_carries_symbol_as_site():
    r = A.parse_provenance_lint(_fx("provenance-lint.json"), root="/repo")
    assert r[1]["ruleId"] == "PL/untagged-output" and r[1]["site"] == "rate"
    assert r[0]["site"] is None  # PB1 has no site


def test_parse_provenance_lint_untagged_without_symbol_is_unparsed():
    text = json.dumps([{"filename": "/repo/a.py", "line": 2, "rule": "REQ-OUTPUT", "message": "m"}])
    r = A.parse_provenance_lint(text, root="/repo")
    assert r[0]["ruleId"] == "PL/unparsed" and "symbol" in r[0]["message"] and r[0]["file"] == "a.py"


def test_parse_eslint_extracts_site_from_the_message_suffix():
    r = A.parse_eslint(_fx("eslint-provenance.json"), root="/repo")
    out = [x for x in r if x["ruleId"] == "PL/untagged-output"]
    assert out and out[0]["site"] == "applyFx"
    assert [x["site"] for x in r if x["ruleId"] == "PL/PB1"] == [None]


def test_parse_eslint_untagged_without_site_suffix_is_unparsed():
    text = json.dumps([{"filePath": "/repo/a.mjs", "messages": [
        {"ruleId": "plumb-line/require-provenance-output", "severity": 2,
         "message": "Untagged output: old template with no marker", "line": 1, "column": 1}]}])
    r = A.parse_eslint(text, root="/repo")
    assert r[0]["ruleId"] == "PL/unparsed" and "site" in r[0]["message"] and r[0]["line"] == 1


def test_build_summary_counts_notes_separately_from_findings():
    results = [A.result("PL/untagged-output", "m", file="a.py", site="f"),
               dict(A.result("PL/untagged-output", "known (ratchet): m", file="b.py", site="g"), level="note"),
               A.result("PL/ratchet-stale", "stale")]
    for r in results:
        r["capability"] = "python.output"
    rt = {"file": ".plumb-line/ratchet.json", "state": "ran", "known": 1, "new": 1, "stale": 1, "unmeasured": []}
    s = A.build_summary({"python.output": ("ran", "json", None)}, results, "findings", "/o.sarif", ratchet=rt)
    assert s["findings"] == 1 and s["notes"] == 2
    assert s["ratchet"] == rt
    text = A.summary_text(s)
    assert "; ratchet: 1 known, 1 new, 1 stale" in text.splitlines()[0]
    assert "unmeasured" not in text.splitlines()[0]
    assert "ratchet file: .plumb-line/ratchet.json (ran)" in text


def test_summary_without_ratchet_has_no_ratchet_clause():
    s = A.build_summary({}, [], "findings", "/o.sarif")
    assert s["ratchet"] is None and s["notes"] == 0
    assert "ratchet" not in A.summary_text(s)


def test_head_line_says_invalid_rather_than_three_zeros():
    # An invalid ratchet measured nothing; "0 known, 0 new, 0 stale" reads
    # as "ratcheted and clean" — the one shape this summary must never take.
    s = A.build_summary({"ratchet": ("errored", "json", "not found")}, [], "findings", "/o.sarif",
                        ratchet={"file": ".plumb-line/ratchet.json", "state": "invalid",
                                 "known": 0, "new": 0, "stale": 0, "unmeasured": ["python.output"]})
    head = A.summary_text(s).splitlines()[0]
    assert "; ratchet: invalid (checks ran unratcheted)" in head and "0 known" not in head


def test_head_line_counts_unmeasured_output_capabilities():
    s = A.build_summary({"python.output": ("tool-missing", None, "python3 on PATH")}, [], "findings", "/o.sarif",
                        ratchet={"file": ".plumb-line/ratchet.json", "state": "ran",
                                 "known": 0, "new": 0, "stale": 0, "unmeasured": ["python.output"]})
    assert "; ratchet: 0 known, 0 new, 0 stale, 1 unmeasured" in A.summary_text(s).splitlines()[0]


def test_parse_eslint_boundary_maps_rule_and_location():
    r = A.parse_eslint(_fx("eslint-boundary.json"), root="/repo")
    assert r == [{"ruleId": "PL/boundary", "level": "error",
                  "message": 'Unexpected path "../ui/checkout.js" imported in restricted zone.',
                  "file": "src/data/rates.js", "line": 8, "column": 38, "tool": "eslint", "parser": "json",
                  "whole": False, "site": None}]


def test_parse_eslint_provenance_maps_pb_and_output():
    r = A.parse_eslint(_fx("eslint-provenance.json"), root="/repo")
    assert [x["ruleId"] for x in r] == ["PL/PB1", "PL/untagged-output"]
    assert r[0]["file"] == "src/data/load.mjs" and r[0]["line"] == 2


def test_parse_eslint_unknown_rule_is_unparsed():
    text = json.dumps([{"filePath": "/repo/a.js", "messages": [{"ruleId": "no-unused-vars", "severity": 2,
                                                                  "message": "x", "line": 1, "column": 1}]}])
    r = A.parse_eslint(text, root="/repo")
    assert r[0]["ruleId"] == "PL/unparsed" and "no-unused-vars" in r[0]["message"] and r[0]["level"] == "warning"


def test_parse_provenance_lint_maps_rules_and_parse_errors():
    r = A.parse_provenance_lint(_fx("provenance-lint.json"), root="/repo")
    assert [x["ruleId"] for x in r] == ["PL/PB1", "PL/untagged-output", "PL/unparsed"]
    assert r[0]["file"] == "src/data/load.py" and r[0]["line"] == 2 and r[0]["column"] is None
    assert r[2]["line"] is None  # line 0 from a syntax error is "unknown", not line 0


def test_parse_baseline_one_result_per_invalid_file():
    r = A.parse_baseline(_fx("baseline-validate.json"), root="/repo")
    assert [(x["ruleId"], x["file"]) for x in r] == [
        ("PL/baseline-invalid", ".plumb-line/baselines/broken.json"),
        ("PL/baseline-invalid", ".plumb-line/baselines/other-name.json")]
    assert "does not match the filename" in r[1]["message"]


def test_parse_import_linter_strips_ansi_and_maps_module_to_file(tmp_path):
    (tmp_path / "src" / "data").mkdir(parents=True)
    (tmp_path / "src" / "data" / "schema.py").write_text("", encoding="utf-8")
    r = A.parse_import_linter(_fx("import-linter-broken.txt"), root=str(tmp_path), root_package="src")
    assert r == [{"ruleId": "PL/boundary", "level": "error",
                  "message": "src.data.schema -> src.ui.report: src.data is not allowed to import src.ui",
                  "file": "src/data/schema.py", "line": 7, "column": None,
                  "tool": "import-linter", "parser": "text", "whole": False, "site": None}]


def test_import_linter_tested_version_matches_the_ci_pin():
    """Drift gate (#376): the version the text parser is pinned to — the one
    the install hint names — must be the version CI actually tests against
    (requirements-test.in, hashed into requirements-test.txt). Bump both or
    neither."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    with open(os.path.join(root, "requirements-test.in"), encoding="utf-8") as fh:
        pins = [ln.strip() for ln in fh if ln.startswith("import-linter==")]
    assert pins == [f"import-linter=={A.IMPORT_LINTER_TESTED}"]


def test_action_md_names_the_tested_import_linter_version():
    """The install hints and the prose in ACTION.md are typed by hand, so a bump
    left them a version behind (found by the v0.13.0 release check)."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    with open(os.path.join(root, "ACTION.md"), encoding="utf-8") as fh:
        text = " ".join(fh.read().split())
    named = re.findall(r"import-linter(?:==| version \(`)(\d[\d.]*\d)", text)
    assert named == [A.IMPORT_LINTER_TESTED] * 3


def test_parse_import_linter_kept_report_is_empty():
    assert A.parse_import_linter(_fx("import-linter-kept.txt"), root="/repo", root_package="src") == []


def test_parse_import_linter_unmappable_module_keeps_the_module_name(tmp_path):
    r = A.parse_import_linter(_fx("import-linter-broken.txt"), root=str(tmp_path), root_package="src")
    assert r[0]["file"] is None and "src.data.schema" in r[0]["message"] and r[0]["line"] == 7


def test_parse_import_linter_garbled_is_unparsed():
    r = A.parse_import_linter(_fx("garbled.txt"), root="/repo", root_package="src")
    assert r == [A.unparsed("this line is not any format the assembler knows", "import-linter", whole=True)]
    assert r[0]["ruleId"] == "PL/unparsed"


_ROOT = os.path.join(os.path.dirname(_FX), "..", "..")


def _spec_pb_table():
    """SPEC §6's PB rows as {id: (name, pattern)}, the pattern as plain text:
    the one table the SARIF catalogue and both lints are checked against
    (#552). The rows must follow the table's own header and separator, and
    no fence, comment or <pre> may be left open above the header, so a table
    GitHub would not render as one fails."""
    with open(os.path.join(_ROOT, "primitives", "SPEC.md"), encoding="utf-8") as fh:
        text = fh.read()
    section = text[text.index("## 6. Static enforcement"):text.index("## 7. Conformance")]
    lines = section.splitlines()
    head = next(i for i, line in enumerate(lines) if line.startswith("| ID ") and "| Name " in line)
    # A GFM delimiter cell: hyphens, with an optional colon at either end.
    assert re.fullmatch(r"\|(\s*:?-+:?\s*\|){4}", lines[head + 1].strip()), lines[head + 1]
    above = "\n".join(lines[:head])
    fences = [line for line in lines[:head] if re.match(r"\s*(```|~~~)", line)]
    assert len(fences) % 2 == 0, "an unclosed code fence above the PB table"
    assert above.count("<!--") == above.count("-->"), "an unclosed comment above the PB table"
    assert above.count("<pre") == above.count("</pre>"), "an unclosed <pre> above the PB table"
    ids, rows = [], {}
    for line in lines[head + 2:]:
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        assert len(cells) == 4 and re.fullmatch(r"PB\d+", cells[0]), line
        ids.append(cells[0])
        rows[cells[0]] = (cells[1].strip("`"), cells[2].replace("`", "").replace("**", ""))
    assert len(ids) == len(set(ids)), f"duplicate PB ids in SPEC §6: {ids}"
    return rows


def _lint_titles():
    """Each lint's message title per PB id: the words between the id and the
    first colon ("PB2 manual taint clear: ...")."""
    spec = importlib.util.spec_from_file_location(
        "provenance_lint_552", os.path.join(_ROOT, "adapters", "python", "provenance_lint.py"))
    lint = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lint)
    py = {pb: re.match(rf"{pb} ([^:]+):", msg).group(1) for pb, msg in lint.MESSAGES.items()}
    with open(os.path.join(_ROOT, "adapters", "js", "provenance-lint", "no-provenance-bypass.cjs"),
              encoding="utf-8") as fh:
        cjs = fh.read()
    # Only the rule's messages block, and each id once: a stale "pbN:" string
    # elsewhere in the file (a comment, a legacy table) must not stand in.
    block = re.search(r"\n\s*messages: \{\n(.*?)\n\s*\},", cjs, re.S).group(1)
    found = re.findall(r'\bpb(\d+): "PB\1 ([^:]+):', block)
    assert len(found) == len({n for n, _ in found}), f"a PB message defined twice: {found}"
    js = {f"PB{n}": title for n, title in found}
    return {"python": py, "js": js}


def test_pb_rules_are_named_and_described_as_spec_section_6_says():
    # #552: PB2 was published as HandBuiltLineage and PB3 as
    # DeriveOverrideClearsTaint, each describing another rule, so a code
    # scanning viewer showed a finding under a false label.
    table = _spec_pb_table()
    assert sorted(table) == ["PB1", "PB2", "PB3", "PB4"], table
    assert sorted(r for r in A.RULES if r.startswith("PL/PB")) == [f"PL/{pb}" for pb in sorted(table)]
    for pb, (name, pattern) in table.items():
        rule = A.RULES[f"PL/{pb}"]
        assert rule["name"] == name, pb
        assert rule["shortDescription"] == f"{pb}: {pattern}.", pb


def test_both_lints_title_their_messages_with_the_spec_name():
    # The other half of #552: a finding reads the same in the lint's own
    # output and in the SARIF viewer. The name in words, spaces and hyphens
    # dropped, is the SPEC name: "re-mark of an unwrapped value" is
    # RemarkOfAnUnwrappedValue.
    table = _spec_pb_table()
    for lang, titles in _lint_titles().items():
        assert sorted(titles) == sorted(table), lang
        for pb, title in titles.items():
            assert re.sub(r"[\s-]", "", title).lower() == table[pb][0].lower(), (lang, pb, title)


def test_pb_help_uris_point_at_the_spec_section_that_holds_the_pb_table():
    # primitives/SPEC.md §6 "Static enforcement (review-time)" carries PB1–PB4;
    # §5 is the audit, and "#5-the-checker" never existed as a heading.
    for rid in ("PL/PB1", "PL/PB2", "PL/PB3", "PL/PB4"):
        assert A.RULES[rid]["helpUri"].endswith("primitives/SPEC.md#6-static-enforcement-review-time"), rid


def test_build_sarif_shape_and_catalogue():
    """Structural, not schema — no SARIF schema validator is a dependency;
    this pins the fields the spec (§5) and code scanning read."""
    results = A.parse_eslint(_fx("eslint-boundary.json"), root="/repo") + [A.tool_missing("python.boundary", "pip install import-linter")]
    log = A.build_sarif(results, version="0.11.0")
    assert log["version"] == "2.1.0" and log["$schema"] == "https://json.schemastore.org/sarif-2.1.0.json"
    run = log["runs"][0]
    drv = run["tool"]["driver"]
    assert drv["name"] == "plumb-line" and drv["version"] == "0.11.0"
    assert sorted(r["id"] for r in drv["rules"]) == sorted(A.RULES)
    res = run["results"]
    assert res[0]["ruleId"] == "PL/boundary" and res[0]["level"] == "error"
    loc = res[0]["locations"][0]["physicalLocation"]
    assert loc["artifactLocation"] == {"uri": "src/data/rates.js", "uriBaseId": "%SRCROOT%"}
    assert loc["region"] == {"startLine": 8, "startColumn": 38}
    assert res[0]["properties"] == {"tool": "eslint", "parser": "json"}
    assert "locations" not in res[1]  # a tool-missing result has no location
    assert res[0]["ruleIndex"] == [r["id"] for r in drv["rules"]].index("PL/boundary")


def test_build_sarif_carries_the_site_in_properties():
    # The site is what the ratchet keys on; dropping it at the SARIF
    # boundary makes an alert unmatchable against the ratchet file.
    with_site = A.result("PL/untagged-output", "m", file="a.py", site="f")
    without = A.result("PL/boundary", "m", file="a.py", tool="eslint")
    res = A.build_sarif([with_site, without], version="x")["runs"][0]["results"]
    assert res[0]["properties"] == {"tool": "action", "parser": "json", "site": "f"}
    assert res[1]["properties"] == {"tool": "eslint", "parser": "json"}


def test_build_sarif_region_omits_missing_line_and_column():
    r = A.parse_provenance_lint(_fx("provenance-lint.json"), root="/repo")
    log = A.build_sarif(r, version="x")
    loc = log["runs"][0]["results"][0]["locations"][0]["physicalLocation"]
    assert loc["region"] == {"startLine": 2}
    assert "region" not in log["runs"][0]["results"][2]["locations"][0]["physicalLocation"]


def test_build_summary_counts_by_state_and_kind():
    states = {"js.boundary": ("ran", "json", None),
              "python.boundary": ("tool-missing", None, "pip install import-linter"),
              "baselines": ("errored", None, "exit 3: boom")}
    results = A.parse_import_linter(_fx("garbled.txt"), root="/repo", root_package="src") + \
        [A.tool_missing("python.boundary", "pip install import-linter")]
    s = A.build_summary(states, results, fail_on="findings", sarif_path="/tmp/x.sarif")
    assert s["summary-format"] == "v2" and s["fail_on"] == "findings" and s["sarif"] == "/tmp/x.sarif"
    assert s["capabilities"]["js.boundary"] == {"state": "ran", "results": 0, "parser": "json", "note": None}
    assert s["capabilities"]["python.boundary"]["note"] == "pip install import-linter"
    assert s["findings"] == 2 and s["unparsed"] == 1 and s["unlocated"] == 2


def test_summary_text_states_the_denominators():
    states = {"js.boundary": ("ran", "json", None),
              "python.boundary": ("tool-missing", None, "x"), "baselines": ("errored", None, "y")}
    s = A.build_summary(states, [], fail_on="none", sarif_path="/tmp/x.sarif")
    text = A.summary_text(s)
    assert "1 check ran, 1 tool missing, 1 errored; 0 findings" in text
    # An omitted capability never enters the states at all (adapter-contract
    # §6), so the head line carries no "not enforced here" slot (#377).
    assert "not enforced" not in text
    assert "fail-on: none" in text


# ---------- fix round 1 (task review): import-linter multi-line / structural headings ----------

def test_parse_import_linter_joins_multiple_line_numbers():
    text = ("Contracts: 0 kept, 1 broken.\n"
            "\n"
            "Broken contracts\n"
            "----------------\n"
            "\n"
            "src.data is not allowed to import src.ui:\n"
            "\n"
            "- src.data.schema -> src.ui.report (l.7, l.12)\n")
    r = A.parse_import_linter(text, root="/repo", root_package="src")
    assert [x["ruleId"] for x in r] == ["PL/boundary", "PL/boundary"]
    assert [x["line"] for x in r] == [7, 12]
    assert r[0]["message"] == r[1]["message"] == "src.data.schema -> src.ui.report: src.data is not allowed to import src.ui"


def test_parse_import_linter_unknown_line_is_none():
    text = ("Contracts: 0 kept, 1 broken.\n"
            "\n"
            "Broken contracts\n"
            "----------------\n"
            "\n"
            "src.data is not allowed to import src.ui:\n"
            "\n"
            "- src.data.schema -> src.ui.report (l.?)\n")
    r = A.parse_import_linter(text, root="/repo", root_package="src")
    assert len(r) == 1
    assert r[0]["ruleId"] == "PL/boundary" and r[0]["line"] is None


def test_parse_import_linter_two_violations_under_one_header():
    text = ("Contracts: 0 kept, 1 broken.\n"
            "\n"
            "Broken contracts\n"
            "----------------\n"
            "\n"
            "src.data is not allowed to import src.ui:\n"
            "\n"
            "- src.data.schema -> src.ui.report (l.7)\n"
            "- src.data.other -> src.ui.report (l.12)\n")
    r = A.parse_import_linter(text, root="/repo", root_package="src")
    assert [x["ruleId"] for x in r] == ["PL/boundary", "PL/boundary"]
    assert [x["line"] for x in r] == [7, 12]
    assert r[0]["message"] == "src.data.schema -> src.ui.report: src.data is not allowed to import src.ui"
    assert r[1]["message"] == "src.data.other -> src.ui.report: src.data is not allowed to import src.ui"


def test_parse_import_linter_arbitrary_contract_name_not_unparsed():
    text = ("Contracts: 0 kept, 1 broken.\n"
            "\n"
            "Broken contracts\n"
            "----------------\n"
            "\n"
            "My layers\n"
            "---------\n"
            "\n"
            "src.data is not allowed to import src.ui:\n"
            "\n"
            "- src.data.schema -> src.ui.report (l.7)\n")
    r = A.parse_import_linter(text, root="/repo", root_package="src")
    assert [x["ruleId"] for x in r] == ["PL/boundary"]
    assert not any("My layers" in x["message"] for x in r)


def test_parse_import_linter_broken_count_with_no_violations_is_unparsed():
    text = ("Contracts: 0 kept, 1 broken.\n"
            "\n"
            "Broken contracts\n"
            "----------------\n")
    r = A.parse_import_linter(text, root="/repo", root_package="src")
    assert r == [A.unparsed("Contracts: 1 broken reported but no violation line was recognised", "import-linter")]


# ---------- fix round 1: JSON parsers must be total (never [] or raise on bad shape) ----------

def test_parse_eslint_non_list_json_is_unparsed():
    r = A.parse_eslint("{}", root="/repo")
    assert len(r) == 1 and r[0]["ruleId"] == "PL/unparsed"


def test_parse_provenance_lint_non_list_json_is_unparsed():
    r = A.parse_provenance_lint("null", root="/repo")
    assert len(r) == 1 and r[0]["ruleId"] == "PL/unparsed"


def test_parse_baseline_non_dict_json_is_unparsed():
    r = A.parse_baseline("[]", root="/repo")
    assert len(r) == 1 and r[0]["ruleId"] == "PL/unparsed"


def test_parse_eslint_non_dict_entry_is_unparsed_not_raise():
    r = A.parse_eslint(json.dumps(["x"]), root="/repo")
    assert len(r) == 1 and r[0]["ruleId"] == "PL/unparsed"


def test_parse_eslint_null_messages_is_unparsed_not_raise():
    r = A.parse_eslint(json.dumps([{"messages": None}]), root="/repo")
    assert len(r) == 1 and r[0]["ruleId"] == "PL/unparsed"


def test_parse_provenance_lint_non_dict_entry_is_unparsed_not_raise():
    r = A.parse_provenance_lint(json.dumps([1]), root="/repo")
    assert len(r) == 1 and r[0]["ruleId"] == "PL/unparsed"


def test_parse_baseline_entry_missing_file_is_unparsed_not_raise():
    r = A.parse_baseline(json.dumps({"dir": "/repo/x", "files": [{"issues": ["boom"]}]}), root="/repo")
    assert len(r) == 1 and r[0]["ruleId"] == "PL/unparsed"


def test_parse_baseline_non_string_issues_is_unparsed_not_raise():
    r = A.parse_baseline(json.dumps({"dir": "/repo/x", "files": [{"file": "x.json", "issues": [123]}]}), root="/repo")
    assert len(r) == 1 and r[0]["ruleId"] == "PL/unparsed"


# ---------- final review M7: JS and Python land the same violation on the same PL/ id ----------

@pytest.mark.parametrize("rule, expected", [
    ("PB1", "PL/PB1"), ("PB2", "PL/PB2"), ("PB3", "PL/PB3"), ("PB4", "PL/PB4"),
    ("REQ-OUTPUT", "PL/untagged-output"),
])
def test_js_and_python_parity_per_rule(rule, expected):
    # The ESLint rule ids: no-provenance-bypass carries PB<n> as the message's
    # first token (parse_eslint reads it from there); require-provenance-output
    # is REQ-OUTPUT's counterpart. provenance_lint.py names the rule directly.
    if rule == "REQ-OUTPUT":
        js_msg = {"ruleId": "plumb-line/require-provenance-output",
                  "message": "returns a raw computation [site: f]", "line": 3, "column": 1}
        py_entry = {"filename": "src/x.py", "line": 3, "rule": rule, "message": "m", "symbol": "f"}
    else:
        js_msg = {"ruleId": "plumb-line/no-provenance-bypass", "message": f"{rule} something laundered", "line": 3, "column": 1}
        py_entry = {"filename": "src/x.py", "line": 3, "rule": rule, "message": "m"}
    js = A.parse_eslint(json.dumps([{"filePath": "/repo/src/x.mjs", "messages": [js_msg]}]), root="/repo")
    py = A.parse_provenance_lint(json.dumps([py_entry]), root="/repo")
    assert [r["ruleId"] for r in js] == [expected] == [r["ruleId"] for r in py]
    assert js[0]["level"] == py[0]["level"] == "error"


# ---------- final review I1/M1: %SRCROOT% is the workspace, or absent ----------

def test_build_sarif_original_uri_base_ids_is_the_workspace_or_omitted(tmp_path):
    import pathlib
    results = A.parse_eslint(_fx("eslint-boundary.json"), root="/repo")
    with_root = A.build_sarif(results, version="x", src_root=str(tmp_path))["runs"][0]
    assert with_root["originalUriBaseIds"] == {"%SRCROOT%": {"uri": pathlib.Path(tmp_path).as_uri() + "/"}}
    # No workspace known: say nothing rather than assert file:/// (wrong for every viewer but GitHub).
    assert "originalUriBaseIds" not in A.build_sarif(results, version="x")["runs"][0]


# ---------- fix round 1: minors (singular "finding") ----------

def test_summary_text_singularises_one_finding():
    states = {"js.boundary": ("ran", "json", None)}
    s = A.build_summary(states, [A.tool_missing("python.boundary", "x")], fail_on="none", sarif_path="/tmp/x.sarif")
    text = A.summary_text(s)
    assert "1 finding (" in text
    assert "1 findings" not in text
