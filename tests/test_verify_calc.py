import sys
import pandas as pd
sys.path.insert(0, "backend")
from verify_calc import check_electricity, scope2_location

def row(value, unit, note="", ref="x"):
    return dict(file="f", reference=ref, metric="Electricity", facility="Plant A", value=value, unit=unit, year="2025-26", note=note)

def run(*rows):
    return check_electricity(pd.DataFrame(rows))[0]

def test_unit_conversion_is_not_a_conflict():
    assert run(row(12500, "MWh"), row(12.5, "GWh"))["status"] == "consistent"

def test_conflict_blocks_calculation():
    result = run(row(8300, "MWh"), row(8900, "MWh"))
    assert result["status"] == "conflict"
    assert scope2_location(result)["tco2"] is None

def test_hidden_draft_is_warned():
    assert run(row(12500, "MWh"), row(12900, "MWh", "hidden sheet"))["warning"] == "draft differs"

def test_scope2_value():
    assert scope2_location(run(row(12500, "MWh")))["tco2"] == 8437.5
