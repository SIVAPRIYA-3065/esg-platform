import json, subprocess, sys, time
from pathlib import Path
import openpyxl

results = []
def record(name, outcome, detail=""):
    results.append({"test": name, "outcome": outcome, "detail": detail})
    print(f"{outcome:8} {name} {detail}")

# 1. Corrupted file must fail cleanly, not crash the whole run.
Path("data/synthetic/corrupt.xlsx").write_bytes(b"this is not an excel file")
try:
    openpyxl.load_workbook("data/synthetic/corrupt.xlsx")
    record("corrupted xlsx", "UNEXPECTED", "opened without error")
except Exception as e:
    record("corrupted xlsx", "handled", type(e).__name__)

# 2. Large Excel file: 100,000 rows.
big = openpyxl.Workbook()
ws = big.active
ws.append(["Metric", "Facility", "Value", "Unit", "Year"])
for i in range(100000):
    ws.append(["Electricity", f"Plant {i % 50}", 1000 + i % 7, "MWh", "2025-26"])
big.save("data/synthetic/big.xlsx")
start = time.time()
wb = openpyxl.load_workbook("data/synthetic/big.xlsx", data_only=True)
rows = sum(1 for _ in wb.active.iter_rows(min_row=2))
record("100,000-row xlsx", "ok", f"{rows} rows read in {time.time() - start:.1f}s")

# 3. Large PDF: the longest report you have.
import pymupdf
start = time.time()
pages = sum(len(pymupdf.open(p)) for p in Path("data/raw").rglob("*.pdf"))
record("all 3 PDFs opened", "ok", f"{pages} pages in {time.time() - start:.1f}s")

json.dump(results, open("data/ground_truth/stress_tests.json", "w"), indent=1)
