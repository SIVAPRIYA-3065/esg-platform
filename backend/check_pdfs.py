from pathlib import Path
import pymupdf

KEYWORDS = ["scope 1", "energy consumption", "water withdrawal", "waste generated"]

for path in Path("data/raw").rglob("*.pdf"):
    doc = pymupdf.open(path)
    scanned = []
    hits = {k: [] for k in KEYWORDS}
    for number, page in enumerate(doc, start=1):
        text = page.get_text().lower()
        if len(text.strip()) < 50:
            scanned.append(number)
        for k in KEYWORDS:
            if k in text:
                hits[k].append(number)
    print(f"\n{path} | pages: {len(doc)}")
    print("  possibly scanned or blank pages:", scanned or "none")
    for k, pages in hits.items():
        print(f"  {k}: {pages}")
