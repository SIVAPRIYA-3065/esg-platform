import sys
sys.path.insert(0, "backend")
from retrieval import Retriever

cases = [("direct and energy emissions per rupee earned", "0.103"),
         ("carbon per unit of product", "590.77"),
         ("green power used", "7,123.63"),
         ("conventional power used", "10,953.95")]
r = Retriever("ultratech")
for words, value in cases:
    hits = r.search(f"For 2025-26, please report the {words}.", 10)
    rank = next((i for i, c in enumerate(hits, 1) if value in c["text"]), None)
    print(f"{words:48} {value:10} found at rank: {rank}")
