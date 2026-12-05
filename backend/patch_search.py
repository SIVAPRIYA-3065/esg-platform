import re
from pathlib import Path
p = Path("backend/web_agents.py")
c = p.read_text()
new = '''def web_search(s):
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

'''
c = re.sub(r"def web_search\(s\):.*?(?=def allowed)", lambda m: new, c, flags=re.S)
c = c.replace("state.update(step(state))", "state.update(step(state)); state.pop('_status', None)")
p.write_text(c)

a = Path("backend/agents.py")
t = a.read_text()
t = t.replace('"ok", attempt, start, tokens=used', 'result.pop("_status", "ok"), attempt, start, tokens=used')
a.write_text(t)
print("patched")
