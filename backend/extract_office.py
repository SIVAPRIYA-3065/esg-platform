import io, os, re
import openpyxl, docx, pymupdf, pytesseract
import pandas as pd
from openpyxl.utils.cell import range_boundaries
from PIL import Image

exe = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.exists(exe):
    pytesseract.pytesseract.tesseract_cmd = exe
records = []

def add(file, ref, metric, facility, value, unit, year, note="", conf=1.0):
    records.append(dict(file=file, reference=ref, metric=metric, facility=facility, value=value, unit=unit, year=year, confidence=conf, note=note))

def excel(path):
    formulas = openpyxl.load_workbook(path)
    cached = openpyxl.load_workbook(path, data_only=True)
    for ws in formulas:
        header = None
        for row in ws.iter_rows():
            texts = [str(c.value or "").strip().lower() for c in row]
            if "value" in texts and "unit" in texts:
                header = texts
                continue
            if not header:
                continue
            cell = dict(zip(header, row))
            value, notes = cell["value"].value, []
            if ws.sheet_state != "visible":
                notes.append("hidden sheet")
            if str(value).startswith("="):
                notes.append("formula " + value)
                result = cached[ws.title][cell["value"].coordinate].value
                m = re.fullmatch(r"=SUM\((\w+:\w+)\)", value)
                if result is None and m:
                    c1, r1, c2, r2 = range_boundaries(m.group(1))
                    result = sum(ws.cell(r, c).value for r in range(r1, r2 + 1) for c in range(c1, c2 + 1))
                value = result
            add(path, ws.title + "!" + cell["value"].coordinate, cell["metric"].value, cell["facility"].value, value, cell["unit"].value, cell["year"].value, "; ".join(notes))

def word(path):
    for t, table in enumerate(docx.Document(path).tables, 1):
        header = [c.text.strip().lower() for c in table.rows[0].cells]
        for n, row in enumerate(table.rows[1:], 2):
            r = dict(zip(header, [c.text.strip() for c in row.cells]))
            add(path, f"table {t} row {n}", r["metric"], r["facility"], float(r["value"].replace(",", "")), r["unit"], r["year"])

def scanned(path):
    for number, page in enumerate(pymupdf.open(path), 1):
        img = Image.open(io.BytesIO(page.get_pixmap(dpi=300).tobytes("png")))
        text = pytesseract.image_to_string(img)
        data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        scores = [float(c) for c in data["conf"] if float(c) >= 0]
        conf = round(sum(scores) / len(scores) / 100, 2) if scores else 0
        hit = re.search(r"(Diesel) purchased:\s*([\d,]+)\s*(litres)", text, re.I)
        facility = re.search(r"Facility:\s*(.+)", text)
        year = re.search(r"Year:\s*([\d-]+)", text)
        if hit:
            add(path, f"page {number}", hit[1], facility[1].strip() if facility else "", float(hit[2].replace(",", "")), hit[3], year[1] if year else "", "OCR", conf)
        else:
            print("OCR found no match. Text was:\n", text)

excel("data/synthetic/synthetic_energy.xlsx")
word("data/synthetic/synthetic_note.docx")
scanned("data/synthetic/synthetic_invoice.pdf")
out = pd.DataFrame(records)
out.to_csv("data/office_records.csv", index=False, encoding="utf-8-sig")
print(out.drop(columns="file").to_string(index=False))
