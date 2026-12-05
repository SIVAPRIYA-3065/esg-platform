import re, sys
import pandas as pd

path = sys.argv[1]
df = pd.read_csv(path, encoding="utf-8-sig", dtype=str).fillna("")

for i, r in df.iterrows():
    m, unit, source = r["metric"], r["unit"], "document_text" if r["unit"] else ""
    intensity = bool(re.search(r"intensity|per rupee|kg ?CO|per tonne", m, re.I))
    if re.search(r"kg ?CO", m, re.I):
        unit = "kgCO2/USD" if "USD" in m else "kgCO2/t output" if "tonne" in m else "kgCO2/INR" if "/H" in m else ""
        source = "rule"
    elif re.search(r"Scope [123]", m) and not intensity:
        unit, source = "tCO2e", "rule"
    elif not unit and not intensity:
        for pattern, u in [(r"\bGJ\b", "GJ"), (r"\bTJ\b", "TJ"), (r"\bKL\b", "kL"), (r"\bMT\b", "t")]:
            if re.search(pattern, m, re.I):
                unit, source = u, "rule"
                break
    df.loc[i, ["unit", "unit_source"]] = [unit, source]
    if r["value_raw"] == "-":
        status = "not_reported"
    elif r["value_raw"] == "BDL":
        status = "below_detection_limit"
    else:
        status = "ok" if unit and r["value"] else "needs_review"
    df.loc[i, "status"] = status
    value, std_unit = r["value"], unit
    if value and unit == "GJ":
        value, std_unit = str(round(float(value) / 1000, 3)), "TJ"
    df.loc[i, ["std_value", "std_unit"]] = [value, std_unit]

out = path.replace(".csv", "_clean.csv")
df.to_csv(out, index=False, encoding="utf-8-sig")
print(df["status"].value_counts())
print("Saved", out)
print(df[(df.status == "needs_review") & (df.financial_year == "2025-26")][["pdf_page", "metric"]].to_string(index=False))
