import json
from checker import review, callout_errors, CALLOUT

D = json.load(open("data/drawing_set.json"))
ISSUES = [f["issue"] for f in review(D)]

def test_callout_parsing():
    assert CALLOUT.findall("SEE 3/A-501 AND 12/S201") == [("3", "A-501"), ("12", "S201")]

def test_callout_to_missing_sheet_and_missing_detail():
    assert any("2/A-502 points to a sheet not in the set" in i for i in ISSUES)
    assert any("A-501 has no detail 5" in i for i in ISSUES)
    assert not any("3/A-501" in i for i in ISSUES)

def test_index_mismatch():
    assert "in the set but not in the sheet index" in ISSUES

def test_schedule_both_ways():
    assert "door tag 104 has no row in the door schedule" in ISSUES
    assert "door schedule row 203 is not used on any plan" in ISSUES and "window schedule row W3 is not used on any plan" in ISSUES

def test_spec_conflict_only_when_values_differ():
    assert any(i.startswith("corridor wall fire rating") for i in ISSUES)
    assert not any("ceiling height" in i for i in ISSUES)
