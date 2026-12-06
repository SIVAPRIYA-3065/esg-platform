import json, re
import pandas as pd

EXPECTED = [88884246, 88884246, 2040172, 2040172, 12831001.90, 12831001.90, 0.103, 0.103, 590.77, 590.77,
            7123.63, 7123.63, 6039, 6039, 13162.63, 13162.63, 10953.95, 10953.95, 364243, 364243]

def number(text):
    m = re.search(r"\d[\d,]*(\.\d+)?", str(text))
    return float(m.group(0).replace(",", "")) if m else None

df = pd.read_csv("data/answers_ultratech_baseline20.csv", encoding="utf-8-sig", dtype=str).fillna("")
assert len(df) == len(EXPECTED), "expected 20 rows"
correct = filled = supported = 0
for (_, r), want in zip(df.iterrows(), EXPECTED):
    got = number(r["answer"]) if r["status"] == "drafted" else None
    ok = got is not None and abs(got - want) < 1e-6
    correct += ok
    if r["status"] in ("drafted", "needs_review"):
        filled += 1
        supported += bool(r["quote"]) and bool(r["pdf_page"])
    print("OK " if ok else "BAD", r["status"], "|", r["answer"][:30], "| want", want)

n = len(df)
result = {"questions": n, "autofill_correct": correct, "autofill_accuracy": round(correct / n, 3),
          "filled": filled, "filled_with_quote_and_page": supported,
          "evidence_coverage": round(supported / filled, 3) if filled else None,
          "note": "baseline run before glossary change; expected values read by AI from the PDF; "
                  "tuned on UltraTech; first 20 of the 300 questions only"}
json.dump(result, open("data/ground_truth/scores_autofill.json", "w"), indent=1)
print(json.dumps(result, indent=1))
