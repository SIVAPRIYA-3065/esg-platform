import csv, re, sys
import pdfplumber

NUM = re.compile(r"^(\d[\d,]*(\.\d+)?|-|BDL|Nil)$")
pdf_path, pages = sys.argv[1], [int(p) for p in sys.argv[2:]]
rows = []

with pdfplumber.open(pdf_path) as pdf:
    for n in pages:
        page = pdf.pages[n - 1]
        mid = page.width / 2
        for side, box in (("left", (0, 0, mid, page.height)),
                          ("right", (mid, 0, page.width, page.height))):
            text = page.crop(box).extract_text() or ""
            for line_no, line in enumerate(text.splitlines(), start=1):
                parts = line.split()
                values = []
                while parts and NUM.match(parts[-1]) and len(values) < 2:
                    values.insert(0, parts.pop())
                if values and parts:
                    values += [""] * (2 - len(values))
                    rows.append([" ".join(parts), values[0], values[1], n, side, line_no, line])

with open("data/extracted_metrics.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["label", "value_1", "value_2", "pdf_page", "side", "line", "source_text"])
    w.writerows(rows)
print(len(rows), "rows saved to data/extracted_metrics.csv")
