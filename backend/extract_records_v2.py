import csv, re, sys
import pdfplumber

NUM = re.compile(r"^(\d[\d,]*(\.\d+)?|-|BDL|Nil)$")
HEADING = re.compile(r"^\d{1,2}\.\s+[A-Z]")
SUB = re.compile(r"(From (non-)?renewable sources|Water withdrawal by source|Water discharge by|Total Waste generated|waste recovered through|waste disposed by)", re.I)
UNITS = [(r"\(TJ\)", "TJ"), (r"kilolitres", "kL"), (r"metric tonnes of|CO2 equivalent", "tCO2e"),
         (r"metric tonnes", "t"), (r"\bTonnes\b", "t")]

def unit_of(text):
    for pattern, unit in UNITS:
        if re.search(pattern, text, re.I):
            return unit
    return ""

pdf_path, current, previous = sys.argv[1], sys.argv[2], sys.argv[3]
pages = [int(p) for p in sys.argv[4:]]
records, level, heading, sub = [], "", "", ""

with pdfplumber.open(pdf_path) as pdf:
    for n in pages:
        page = pdf.pages[n - 1]
        mid = page.width / 2
        for side, box in ([("left", (0, 0, mid, page.height)), ("right", (mid, 0, page.width, page.height))] if page.width > page.height else [("full", (0, 0, page.width, page.height))]):
            for line_no, line in enumerate((page.crop(box).extract_text() or "").splitlines(), start=1):
                if "Essential Indicators" in line: level = "Essential"
                if "Leadership Indicators" in line: level = "Leadership"
                parts, values = line.split(), []
                while parts and NUM.match(parts[-1]) and len(values) < 2:
                    values.insert(0, parts.pop())
                label = " ".join(parts)
                if HEADING.match(line): heading, sub = line, ""
                if SUB.search(line): sub = line
                if not values or not re.search("[A-Za-z]{3}", label):
                    continue
                if re.search("intensity|per rupee", label, re.I):
                    found = re.search(r"\((TJ/[^)]*|kJ/[^)]*|MJ/[^)]*|[Il]/[^)]*|kg/[^)]*|tonnes/[^)]*)\)", label)
                    unit = found.group(1) if found else ""
                else:
                    unit = unit_of(label) or unit_of(sub) or unit_of(heading)
                for year, value in zip((current, previous), values):
                    number = value.replace(",", "") if value[0].isdigit() else ""
                    records.append({
                        "metric": label, "value_raw": value, "value": number, "unit": unit,
                        "financial_year": year, "level": level, "question": heading, "subsection": sub,
                        "pdf_page": n, "side": side, "line": line_no,
                        "status": "ok" if unit and number else "needs_review", "source_text": line})

with open("data/" + __import__("pathlib").Path(pdf_path).stem + "_records.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=records[0].keys())
    w.writeheader()
    w.writerows(records)
print(len(records), "records;", sum(r["status"] == "needs_review" for r in records), "need review")

