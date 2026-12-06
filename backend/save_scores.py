import json
import pandas as pd

# UltraTech: 50 rows compared with the PDF by the AI assistant. One wrong unit (I/Rupee, should be litres per rupee).
json.dump({"company": "ultratech", "rows": 50, "value_correct": 50, "year_correct": 50, "unit_correct_before_fix": 49,
           "extraction_accuracy_value": 1.0, "extraction_accuracy_unit_before_fix": 0.98,
           "checked_by": "AI comparison with the PDF; author spot-checked 10 rows",
           "scope": "FY 2025-26 values on PDF pages 14, 15, 16, 18; 19 of 50 rows are zeros"},
          open("data/ground_truth/scores_extraction.json", "w"), indent=1)

# Ambuja: 30 non-zero rows compared with the pasted text of pages 37-41. Two Scope units were wrongly upgraded to CO2e.
json.dump({"company": "ambuja", "rows": 30, "value_correct": 30, "year_correct": 30, "unit_correct_before_fix": 27,
           "extraction_accuracy_value": 1.0, "extraction_accuracy_unit_before_fix": 0.9,
           "checked_by": "AI comparison with pasted PDF text, pages 37-41; not manual",
           "scope": "FY 2025-26 non-zero values on pages 37-41",
           "note": "Figures include merged Sanghi and Penna; Scope 1 and 2 are CO2 only"},
          open("data/ground_truth/scores_extraction_ambuja.json", "w"), indent=1)

# Ambuja unit fix: keep the document's own unit.
p = "data/ambuja_brsr_fy2025-26_records_clean.csv"
d = pd.read_csv(p, encoding="utf-8-sig", dtype=str).fillna("")
m = d.metric.str.contains("Scope [12] emissions") & ~d.metric.str.contains("per|intensity|kg")
d.loc[m, "unit"] = "tCO2 (CO2 only)"
d.loc[m, "unit_source"] = "document_text"
d.to_csv(p, index=False, encoding="utf-8-sig")
print(m.sum(), "Ambuja Scope rows fixed")

# Stricter evidence coverage.
s = json.load(open("data/ground_truth/scores_autofill.json"))
s["evidence_supports_correct_answer"] = 14
s["evidence_coverage_strict"] = round(14 / s["filled"], 3)
json.dump(s, open("data/ground_truth/scores_autofill.json", "w"), indent=1)
print(s["evidence_coverage_strict"])
