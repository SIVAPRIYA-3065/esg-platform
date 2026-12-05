import openpyxl, docx
from PIL import Image, ImageDraw, ImageFont

head = ["Metric", "Facility", "Value", "Unit", "Year"]
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Energy"
ws.append(["SYNTHETIC TEST DATA - Demo Cement Ltd (fictional)"])
ws.merge_cells("A1:E1")
ws.append(head)
ws.append(["Electricity", "Plant A", 12500, "MWh", "2025-26"])
ws.append(["Electricity", "Plant B", 8300, "MWh", "2025-26"])
ws.append(["Electricity", "Total", "=SUM(C3:C4)", "MWh", "2025-26"])
old = wb.create_sheet("Old_Draft")
old.append(head)
old.append(["Electricity", "Plant A", 12900, "MWh", "2025-26"])
old.sheet_state = "hidden"
wb.save("data/synthetic/synthetic_energy.xlsx")

d = docx.Document()
d.add_heading("SYNTHETIC TEST DATA - Demo Cement Ltd (fictional)", 1)
t = d.add_table(rows=1, cols=5)
for cell, value in zip(t.rows[0].cells, head):
    cell.text = value
for row in [["Electricity", "Plant A", "12.5", "GWh", "2025-26"], ["Electricity", "Plant B", "8900", "MWh", "2025-26"]]:
    for cell, value in zip(t.add_row().cells, row):
        cell.text = value
d.save("data/synthetic/synthetic_note.docx")

img = Image.new("RGB", (1240, 800), "white")
draw = ImageDraw.Draw(img)
font = ImageFont.load_default(size=40)
lines = ["SYNTHETIC TEST INVOICE", "Demo Cement Ltd (fictional)", "Facility: Plant A", "Year: 2025-26", "Diesel purchased: 4200 litres"]
for i, line in enumerate(lines):
    draw.text((80, 80 + i * 90), line, fill="black", font=font)
img.rotate(1, fillcolor="white").save("data/synthetic/synthetic_invoice.pdf")
print("Created 3 synthetic files")
