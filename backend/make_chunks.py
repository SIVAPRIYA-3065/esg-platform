import csv, random
from pathlib import Path
import pymupdf

rows, seen = [], set()
for company in ["ultratech", "ambuja"]:
    path = next(Path("data/raw", company).glob("*.pdf"))
    for number, page in enumerate(pymupdf.open(path), start=1):
        r = page.rect
        if r.width > r.height:
            boxes = [pymupdf.Rect(0, 0, r.width / 2, r.height), pymupdf.Rect(r.width / 2, 0, r.width, r.height)]
        else:
            boxes = [r]
        for box in boxes:
            words = page.get_text("text", clip=box, sort=True).split()
            for i in range(0, len(words), 80):
                text = " ".join(words[i:i + 80])
                if len(words[i:i + 80]) >= 25 and text not in seen:
                    seen.add(text)
                    rows.append({"company": company, "pdf_page": number, "label": "", "text": text})

random.seed(42)
sample = []
for company in ["ultratech", "ambuja"]:
    pool = [x for x in rows if x["company"] == company]
    print(company, len(pool), "chunks available")
    sample += random.sample(pool, min(200, len(pool)))
random.shuffle(sample)

out = Path("data/ground_truth/chunks_to_label.csv")
if out.exists():
    raise SystemExit("File already exists; not overwriting your labels.")
with out.open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["company", "pdf_page", "label", "text"])
    w.writeheader()
    w.writerows(sample)
print(len(sample), "chunks saved to", out)
