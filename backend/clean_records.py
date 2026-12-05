import csv, re

LABEL_RULES = [
    (r"Total energy consumed from renewable", "TJ"),
    (r"Energy intensity.*Purchasing Power", "MJ/USD"),
    (r"Energy intensity per rupee", "kJ/INR"),
    (r"Water intensity in terms of physical", "kL/t cementitious"),
    (r"Water intensity per rupee of turnover \(Water consumed", ""),
    (r"Scope 1 and Scope 2.*physical output", "kgCO2/t cementitious"),
    (r"Scope 1 and Scope 2.*USD", "kgCO2/USD"),
    (r"Scope (1 and Scope 2|3).*rupee", "kgCO2/INR"),
    (r"as a %", "%"),
    (r"^Total Complaints|Complaints on POSH upheld", "count"),
]

with open("data/metric_records.csv", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

for r in rows:
    r["unit_source"] = "document_text" if r["unit"] else ""
    if not r["unit"]:
        unit = next((u for p, u in LABEL_RULES if re.search(p, r["metric"], re.I)), "")
        if not unit and re.search(r"waste (recovered|disposed)", r["subsection"], re.I):
            unit = "t"
        if not unit and re.search(r"assess", r["question"], re.I):
            unit = "%"
        if unit:
            r["unit"], r["unit_source"] = unit, "rule"
    if r["value_raw"] == "-":
        r["status"] = "not_reported"
    elif r["value_raw"] == "BDL":
        r["status"] = "below_detection_limit"
    else:
        r["status"] = "ok" if r["unit"] and r["value"] else "needs_review"

with open("data/metric_records_clean.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)

for status in sorted({r["status"] for r in rows}):
    print(status, sum(r["status"] == status for r in rows))
for r in rows:
    if r["status"] == "needs_review":
        print("  REVIEW p" + r["pdf_page"], r["financial_year"], r["metric"][:70])
