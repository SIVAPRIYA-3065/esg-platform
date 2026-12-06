import re, sys
from pathlib import Path
import numpy as np
import pymupdf
from fastembed import TextEmbedding
from rank_bm25 import BM25Okapi

def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())

class Retriever:
    def __init__(self, company, year="2025-26"):
        saved = Path("data/index") / f"{company}.pkl"
        if saved.exists():
            import pickle
            data = pickle.load(open(saved, "rb"))
            self.chunks, self.vectors = data["chunks"], data["vectors"]
            self.model = TextEmbedding("BAAI/bge-small-en-v1.5")
            self.bm25 = BM25Okapi([tokens(c["text"]) for c in self.chunks])
            return
        path = next(Path("data/raw", company).glob("*.pdf"))
        self.chunks = []
        for number, page in enumerate(pymupdf.open(path), start=1):
            r = page.rect
            boxes = [r]
            if r.width > r.height:
                boxes = [pymupdf.Rect(0, 0, r.width / 2, r.height), pymupdf.Rect(r.width / 2, 0, r.width, r.height)]
            for box in boxes:
                words = page.get_text("text", clip=box, sort=True).split()
                for i in range(0, len(words), 100):
                    piece = words[i:i + 140]
                    if len(piece) >= 20:
                        self.chunks.append(dict(company=company, year=year, file=path.name, pdf_page=number, text=" ".join(piece)))
        texts = [c["text"] for c in self.chunks]
        self.model = TextEmbedding("BAAI/bge-small-en-v1.5")
        v = np.array(list(self.model.embed(texts)))
        self.vectors = v / np.linalg.norm(v, axis=1, keepdims=True)
        self.bm25 = BM25Okapi([tokens(t) for t in texts])

    def search(self, question, k=5):
        glossary = __import__('json').loads(Path('backend/glossary.json').read_text())
        question = question + ' ' + ' '.join(v for key, v in glossary.items() if key in question.lower())
        q = np.array(list(self.model.query_embed(question))[0])
        semantic = self.vectors @ (q / np.linalg.norm(q))
        keyword = self.bm25.get_scores(tokens(question))
        score = np.zeros(len(self.chunks))
        for ranking in (semantic, keyword):
            for rank, i in enumerate(np.argsort(-ranking)):
                score[i] += 1 / (60 + rank)
        return [self.chunks[i] for i in np.argsort(-score)[:k]]

if __name__ == "__main__":
    retriever = Retriever(sys.argv[1])
    for question in ["What were the direct greenhouse gas emissions?",
                     "How much water did the company take in?",
                     "How many people died in work accidents?",
                     "What share of the board are women?"]:
        print("\nQ:", question)
        for c in retriever.search(question, 3):
            print("  page", c["pdf_page"], "|", c["text"][:90])

