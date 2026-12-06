import pandas as pd
df = pd.read_csv("data/metric_records_clean.csv", encoding="utf-8-sig", dtype=str).fillna("")
df = df[(df.status == "ok") & (df.financial_year == "2025-26")]
s = df.sample(min(50, len(df)), random_state=7)[["metric", "value_raw", "unit", "financial_year", "pdf_page", "side"]].copy()
s["correct_value"] = ""
s["correct_unit"] = ""
s["correct_year"] = ""
s.to_csv("data/ground_truth/extraction_sample.csv", index=False, encoding="utf-8-sig")
print(len(s), "rows saved")
