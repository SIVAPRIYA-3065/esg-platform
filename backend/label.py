import pandas as pd

path = "data/ground_truth/chunks_to_label.csv"
df = pd.read_csv(path, encoding="utf-8-sig", dtype=str).fillna("")

for i in df.index[df["label"] == ""]:
    done = (df["label"] != "").sum()
    print(f"\n--- {done} of {len(df)} labelled ---\n{df.at[i, 'text']}")
    key = ""
    while key not in ("E", "S", "G", "O", "Q"):
        key = input("E / S / G / O  (Q to quit): ").strip().upper()
    if key == "Q":
        break
    df.at[i, "label"] = key
    df.to_csv(path, index=False, encoding="utf-8-sig")

print(df["label"].value_counts())
