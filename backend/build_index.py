import pickle, sys
from pathlib import Path
sys.path.insert(0, "backend")
from retrieval import Retriever

Path("data/index").mkdir(parents=True, exist_ok=True)
for company in ["ultratech", "ambuja", "shree"]:
    r = Retriever(company)
    pickle.dump({"chunks": r.chunks, "vectors": r.vectors}, open(f"data/index/{company}.pkl", "wb"))
    print(company, len(r.chunks), "chunks saved")
