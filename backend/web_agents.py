import hashlib, json, os, re, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser
import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
from dotenv import load_dotenv

load_dotenv(".env", encoding="utf-8-sig")
AGENT = "ESGResearchBot/0.1 (student project)"
NAMES = {"ultratech": "UltraTech Cement", "ambuja": "Ambuja Cements", "shree": "Shree Cement"}

def llm_json(prompt):
    r = requests.post(os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions",
                      headers={"Authorization": "Bearer " + os.environ["LLM_API_KEY"]}, timeout=60,
                      json={"model": os.environ["LLM_MODEL"], "temperature": 0, "messages": [{"role": "user", "content": prompt}]})
    r.raise_for_status()
    data = r.json()
    text = data["choices"][0]["message"]["content"]
    return json.loads(re.search(r"\{.*\}", text, re.S).group(0)), data.get("usage", {}).get("total_tokens", 0)

def planner(s):
    company = os.getenv("ESG_COMPANY", "ultratech")
    objective = os.getenv("ESG_OBJECTIVE") or f"Report FY 2025-26 ESG performance of {NAMES.get(company, company)}"
    plan, tokens = llm_json("Plan this ESG task. Reply with JSON only: {\"needs_web\": true or false, \"topics\": [up to 3 short topics], \"reason\": \"\"}. "
                            "needs_web is true if public sources beyond the company's uploaded report would help.\nTask: " + objective)
    return {"objective": objective, "plan": plan, "_tokens": tokens}

def research(s):
    company = os.getenv("ESG_COMPANY", "ultratech")
    topics = s["plan"].get("topics", [])[:3] if s["plan"].get("needs_web") else []
    return {"queries": [f"{NAMES.get(company, company)} {t} 2025-26" for t in topics]}

def web_search(s):
    found, seen, errors = [], set(), []
    for query in s["queries"]:
        for attempt in (1, 2, 3):
            try:
                for hit in DDGS().text(query, max_results=3):
                    if hit["href"] not in seen:
                        seen.add(hit["href"])
                        found.append({"query": query, "url": hit["href"], "title": hit["title"]})
                break
            except Exception as e:
                errors.append({"query": query, "attempt": attempt, "error": str(e)[:150]})
                time.sleep(5 * attempt)
        time.sleep(2)
    folder = Path(f"data/runs/{s['run_id']}")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "search_errors.json").write_text(json.dumps(errors, indent=1))
    print("search results:", len(found), "| failed attempts:", len(errors))
    result = {"search_results": found}
    if s["queries"] and not found:
        result["_status"] = "no_results"
    return result

def allowed(url):
    root = "{0.scheme}://{0.netloc}".format(urlparse(url))
    try:
        r = requests.get(root + "/robots.txt", headers={"User-Agent": AGENT}, timeout=10)
    except requests.RequestException:
        return False
    if r.status_code in (401, 403) or r.status_code >= 500:
        return False
    rules = RobotFileParser()
    rules.parse(r.text.splitlines() if r.ok else [])
    return rules.can_fetch(AGENT, url)

def scrape(url, max_pages=3):
    pages = []
    while url and len(pages) < max_pages:
        if not allowed(url):
            pages.append({"url": url, "status": "blocked_by_robots"})
            break
        time.sleep(2)
        r = requests.get(url, headers={"User-Agent": AGENT}, timeout=20)
        record = {"url": url, "retrieved_at": datetime.now(timezone.utc).isoformat(), "evidence_type": "secondary"}
        if not r.ok or "text/html" not in r.headers.get("content-type", ""):
            pages.append(record | {"status": f"skipped ({r.status_code}, not readable HTML)"})
            break
        soup = BeautifulSoup(r.text, "html.parser")
        nxt = soup.find("a", rel="next")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = " ".join(soup.get_text(" ").split())
        pages.append(record | {"status": "ok" if len(text) > 200 else "empty (may need JavaScript)",
                               "text": text[:5000], "hash": hashlib.sha256(text.encode()).hexdigest()})
        url = urljoin(url, nxt["href"]) if nxt and nxt.get("href") else None
    return pages

def web_scraping(s):
    evidence, hashes = [], set()
    for hit in s["search_results"][:5]:
        try:
            pages = scrape(hit["url"])
        except Exception as e:
            pages = [{"url": hit["url"], "status": f"error: {str(e)[:100]}"}]
        for page in pages:
            if page.get("hash") and page["hash"] in hashes:
                page["status"] = "duplicate"
            hashes.add(page.get("hash"))
            evidence.append(page)
    out = Path(f"data/runs/{s['run_id']}/web_evidence.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(evidence, indent=1), encoding="utf-8")
    return {"web_evidence": str(out)}

if __name__ == "__main__":
    state = {"run_id": "webtest"}
    for step in (planner, research, web_search, web_scraping):
        state.update(step(state)); state.pop('_status', None)
        print(step.__name__, "done")
    print(json.dumps(state["plan"], indent=1))
    print(state["queries"])
    for page in json.loads(Path(state["web_evidence"]).read_text(encoding="utf-8")):
        print(page["status"], "|", page["url"])

