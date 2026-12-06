from pathlib import Path
p = Path("backend/retrieval.py")
c = p.read_text()
c = c.replace("    def __init__(self, company, year=\"2025-26\"):\n", """    def __init__(self, company, year="2025-26"):
        saved = Path("data/index") / f"{company}.pkl"
        if saved.exists():
            import pickle
            data = pickle.load(open(saved, "rb"))
            self.chunks, self.vectors = data["chunks"], data["vectors"]
            self.model = TextEmbedding("BAAI/bge-small-en-v1.5")
            self.bm25 = BM25Okapi([tokens(c["text"]) for c in self.chunks])
            return
""", 1)
p.write_text(c)
print("retriever patched")
