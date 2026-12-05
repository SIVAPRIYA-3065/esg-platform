import re
import joblib
import pandas as pd
from fastembed import TextEmbedding
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix

LABELS = ["E", "S", "G", "O"]
KEYWORDS = {
    "E": r"energy|water|emission|waste|biodiversity|fuel|renewable|recycl",
    "S": r"employee|worker|safety|training|human rights|community|customer|health",
    "G": r"board|director|policy|corruption|bribery|penalt|committee|governance",
}

df = pd.read_csv("data/ground_truth/chunks_to_label.csv", encoding="utf-8-sig")
df["label"] = df["label"].fillna("").astype(str).str.strip().str.upper()
df = df[df["label"].isin(LABELS)].reset_index(drop=True)
print(pd.crosstab(df["company"], df["label"]))

def keyword_label(text):
    scores = {k: len(re.findall(p, text.lower())) for k, p in KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "O"

model = TextEmbedding("BAAI/bge-small-en-v1.5")
X = list(model.embed(df["text"].tolist()))

def train(index):
    clf = LogisticRegression(max_iter=2000, class_weight="balanced")
    return clf.fit([X[i] for i in index], df.loc[index, "label"])

for train_co, test_co in [("ultratech", "ambuja"), ("ambuja", "ultratech")]:
    tr = df.index[df.company == train_co].tolist()
    te = df.index[df.company == test_co].tolist()
    predicted = train(tr).predict([X[i] for i in te])
    truth = df.loc[te, "label"]
    print(f"\n=== train {train_co}, test {test_co} ===")
    print(classification_report(truth, predicted, labels=LABELS, zero_division=0))
    print("Confusion matrix (E S G O):")
    print(confusion_matrix(truth, predicted, labels=LABELS))
    print("Keyword baseline:")
    baseline = [keyword_label(t) for t in df.loc[te, "text"]]
    print(classification_report(truth, baseline, labels=LABELS, zero_division=0))

joblib.dump(train(df.index.tolist()), "backend/esg_classifier.joblib")
print("Saved backend/esg_classifier.joblib using", len(df), "labelled chunks")
