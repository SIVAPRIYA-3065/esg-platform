import json, os, re, sys, time
import pandas as pd
import requests
from dotenv import load_dotenv
sys.path.insert(0, "backend")
from retrieval import Retriever

load_dotenv(".env", encoding="utf-8-sig")
BASE, KEY, MODEL = os.environ["LLM_BASE_URL"].rstrip("/"), os.environ["LLM_API_KEY"], os.getenv("LLM_MODEL", "")
HEADERS = {"Authorization": f"Bearer {KEY}"}

if "--models" in sys.argv:
    r = requests.get(BASE + "/models", headers=HEADERS, timeout=30)
    r.raise_for_status()
    print("\n".join(m["id"] for m in r.json()["data"]))
    sys.exit()

def ask(prompt):
    for attempt in range(1, 5):
        start = time.time()
        r = requests.post(BASE + "/chat/completions", headers=HEADERS, timeout=60,
                          json={"model": MODEL, "temperature": 0, "messages": [{"role": "user", "content": prompt}]})
        if r.status_code in (429, 500, 502, 503) and attempt < 4:
            time.sleep(15 * attempt)
            continue
        if not r.ok:
            raise RuntimeError(f"{r.status_code}: {r.text[:300]}")
        data = r.json()
        return data["choices"][0]["message"]["content"], data.get("usage", {}).get("total_tokens", 0), round((time.time() - start) * 1000), attempt

def squash(text):
    return re.sub(r"\s+", " ", str(text)).strip().lower()

def answer(question, chunks):
    evidence = "\n\n".join(f"[{i}] {c['text']}" for i, c in enumerate(chunks))
    prompt = ("Answer using ONLY the evidence. Use the financial year named in the question, otherwise 2025-26. Tables usually list 2025-26 first, then 2024-25. "
              "Reply with JSON only: {\"found\": true or false, \"answer\": \"\", \"unit\": \"\", \"source\": 0, \"quote\": \"\"}. "
              "quote must be copied exactly from that source and contain the answer. If the evidence does not state it, found is false.\n\n"
              f"Question: {question}\n\nEvidence:\n{evidence}")
    text, tokens, latency, attempts = ask(prompt)
    result = dict(question=question, status="missing", answer="", unit="", pdf_page="", quote="", tokens=tokens, latency_ms=latency, attempts=attempts)
    try:
        j = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
        if not j.get("found"):
            return result
        chunk = chunks[int(j["source"])]
        supported = squash(j["quote"]) in squash(chunk["text"]) and squash(j["answer"]) in squash(j["quote"])
        result.update(status="drafted" if supported else "needs_review", answer=j["answer"], unit=j.get("unit", ""),
                      pdf_page=chunk["pdf_page"], quote=j["quote"])
    except Exception as e:
        result.update(status="needs_review", quote=f"unreadable reply: {e}")
    return result

company, infile = sys.argv[1], sys.argv[2]
limit = int(sys.argv[3])
out = f"data/answers_{company}_300.csv"
rows = pd.read_csv(out, encoding="utf-8-sig").to_dict("records") if os.path.exists(out) else []
done = {r["question"] for r in rows}
todo = [q for q in pd.read_csv(infile)["question"] if q not in done][:limit]
retriever = Retriever(company)
for q in todo:
    try:
        rows.append(answer(q, retriever.search(q, 5)))
    except Exception as e:
        print("Stopped:", e)
        break
    pd.DataFrame(rows).to_csv(out, index=False, encoding="utf-8-sig")
    print(len(rows), rows[-1]["status"], rows[-1]["answer"], "|", q)
    time.sleep(2)
print(pd.DataFrame(rows)["status"].value_counts() if rows else "nothing answered")
print("tokens used:", sum(r["tokens"] for r in rows))


