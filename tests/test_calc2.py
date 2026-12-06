import sys
import pytest
sys.path.insert(0, "backend")
from calc2 import scope1_fuel, intensity, conflict_records

def test_diesel_scope1():
    r = scope1_fuel("diesel", 4200)
    assert r["status"] == "calculated"
    assert r["tco2"] == pytest.approx(10.59, abs=0.01)

def test_unknown_fuel_is_blocked():
    assert scope1_fuel("hydrogen", 100)["tco2"] is None

def test_intensity():
    assert intensity(5000, 10000)["kg_per_t"] == 500.0

def test_intensity_without_output_is_blocked():
    assert intensity(5000, 0)["status"] == "blocked"

def test_conflict_record_is_open():
    checks = [{"status": "conflict", "facility": "Plant B", "year": "2025-26", "values_mwh": [8300, 8900], "sources": ["a", "b"]},
              {"status": "consistent", "facility": "Plant A", "year": "2025-26", "values_mwh": [12500], "sources": ["c"]}]
    recs = conflict_records(checks, "r1")
    assert len(recs) == 1 and recs[0]["status"] == "open"
