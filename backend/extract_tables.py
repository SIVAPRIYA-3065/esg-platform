import sys
from pathlib import Path
import pdfplumber

pdf_path = sys.argv[1]
pages = [int(p) for p in sys.argv[2:]]
out = []

with pdfplumber.open(pdf_path) as pdf:
    for number in pages:
        tables = pdf.pages[number - 1].extract_tables()
        out.append(f"\n===== PAGE {number}: {len(tables)} table(s) =====")
        for i, table in enumerate(tables, start=1):
            out.append(f"\n--- table {i} ---")
            for row in table:
                out.append(" | ".join((c or "").replace("\n", " ") for c in row))

Path("data/extracted_tables.txt").write_text("\n".join(out), encoding="utf-8")
print("Saved data/extracted_tables.txt")
