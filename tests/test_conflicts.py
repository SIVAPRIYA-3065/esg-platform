import sys
sys.path.insert(0, "backend")
from conflicts import resolve, load, calculate_after_decisions
from calc2 import conflict_records

CHECKS = [{"status": "conflict", "facility": "Plant B", "year": "2025-26", "values_mwh": [8300.0, 8900.0], "sources": ["a", "b"]}]

def test_calculation_waits_for_decision(tmp_path):
    base = str(tmp_path)
    (tmp_path / "r1").mkdir()
    (tmp_path / "r1" / "conflicts.json").write_text(__import__("json").dumps(conflict_records(CHECKS, "r1")))
    assert calculate_after_decisions(CHECKS, "r1", base)[0]["tco2"] is None
    resolve("r1", "r1-Plant_B-2025-26", "choose", 8300.0, "tester", "matches the meter", base)
    r = calculate_after_decisions(CHECKS, "r1", base)[0]
    assert r["tco2"] == 5602.5 and "tester" in r["note"]

def test_invalid_choice_rejected(tmp_path):
    base = str(tmp_path)
    (tmp_path / "r1").mkdir()
    (tmp_path / "r1" / "conflicts.json").write_text(__import__("json").dumps(conflict_records(CHECKS, "r1")))
    try:
        resolve("r1", "r1-Plant_B-2025-26", "choose", 1.0, "tester", "x", base)
        assert False
    except ValueError:
        pass
