import sys
sys.path.insert(0, "backend")
from compliance import assess

def item(**changes):
    return dict(applicable=True, material=True, value=None, search_confirmed=True) | changes

def test_not_applicable():
    assert assess(item(applicable=False)) == "not_applicable"

def test_not_material():
    assert assess(item(material=False)) == "not_material"

def test_missing_is_not_non_compliance():
    assert assess(item()) == "missing_disclosure"

def test_search_miss_needs_check():
    assert assess(item(search_confirmed=False)) == "not_found_needs_check"

def test_limit_breach():
    assert assess(item(value=12, max_allowed=10)) == "potential_non_compliance"

def test_within_limit():
    assert assess(item(value=8, max_allowed=10)) == "disclosed"
