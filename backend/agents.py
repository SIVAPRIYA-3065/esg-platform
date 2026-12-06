import os
import json, subprocess, sys, time, uuid
from pathlib import Path
from typing import TypedDict
import pandas as pd
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

sys.path.insert(0, "backend")
from verify_calc import check_electricity, scope2_location
from conflicts import calculate_after_decisions
from calc2 import conflict_records, scope1_fuel
from more_agents import rag, compliance, report_generation
from web_agents import planner as plan_agent, research, web_search, web_scraping
from web_agents import planner as plan_agent, research, web_search, web_scraping

class State(TypedDict, total=False):
    run_id: str
    records: str
    checks: list
    calculations: list
    answers: str
    findings: list
    report: str
    objective: str
    plan: dict
    queries: list
    search_results: list
    web_evidence: str
    objective: str
    plan: dict
    queries: list
    search_results: list
    web_evidence: str

FAIL = set()

def planner(s):
    return {}

def extraction(s):
    subprocess.run([sys.executable, "backend/extract_office.py"], check=True, capture_output=True)
    return {"records": "data/office_records.csv"}

def mapping(s):
    if os.getenv('LIGHT_MODE'):
        return {}
    import joblib
    from fastembed import TextEmbedding
    df = pd.read_csv(s["records"], encoding="utf-8-sig")
    texts = [f"{m} consumption {u}" for m, u in zip(df.metric, df.unit)]
    vectors = list(TextEmbedding("BAAI/bge-small-en-v1.5").embed(texts))
    df["esg_label"] = joblib.load("backend/esg_classifier.joblib").predict(vectors)
    out = f"data/runs/{s['run_id']}/mapped.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    return {"records": out}

def verification(s):
    checks = check_electricity(pd.read_csv(s["records"], encoding="utf-8-sig"))
    folder = Path(f"data/runs/{s['run_id']}")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "checks.json").write_text(json.dumps(checks))
    if not (folder / "conflicts.json").exists():
        (folder / "conflicts.json").write_text(json.dumps(conflict_records(checks, s["run_id"])))
    return {"checks": checks}

def calculation(s):
    out = calculate_after_decisions(s["checks"], s["run_id"])
    office = pd.read_csv("data/office_records.csv", encoding="utf-8-sig")
    for _, r in office[office.metric == "Diesel"].iterrows():
        res = scope1_fuel("diesel", float(r["value"]))
        res["facility"] = f"{r['facility']} (Scope 1 diesel)"
        out.append(res)
    return {"calculations": out}

# name: (function or None, inputs, outputs, tools)
REGISTRY = {
    "planner": (plan_agent, ["run_id"], ["objective", "plan"], ["llm"]),
    "research": (research, ["plan"], ["queries"], ["query_builder"]),
    "web_search": (web_search, ["queries"], ["search_results"], ["ddgs"]),
    "web_scraping": (web_scraping, ["search_results"], ["web_evidence"], ["robots_txt", "rate_limit", "pagination"]),
    "document_extraction": (extraction, ["run_id"], ["records"], ["openpyxl", "python-docx", "tesseract"]),
    "esg_mapping": (mapping, ["records"], ["records"], ["bge-small", "logistic_regression"]),
    "rag": (rag, ["run_id"], ["answers"], ["hybrid_retrieval", "llm"]),
    "verification": (verification, ["records"], ["checks"], ["unit_conversion"]),
    "calculation": (calculation, ["checks"], ["calculations"], ["cea_factor"]),
    "compliance": (compliance, ["answers"], ["findings"], ["rules"]),
    "report_generation": (report_generation, ["findings", "calculations"], ["report"], ["markdown"]),
}

def log(run_id, agent, status, attempt, start, error="", tokens=0):
    event = dict(run_id=run_id, task_id=uuid.uuid4().hex[:8], agent=agent, status=status, attempt=attempt,
                 latency_ms=round((time.time() - start) * 1000), tokens=tokens, cost=0, error=error, time=time.time())
    with open(f"data/runs/{run_id}/events.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")
    print(f"{agent:22} {status:16} attempt {attempt} {error}")

def node(name, fn, inputs):
    def run(state):
        if fn is None:
            log(state["run_id"], name, "not_implemented", 1, time.time())
            return {}
        for attempt in range(1, 4):
            start = time.time()
            try:
                missing = [k for k in inputs if k not in state]
                if missing:
                    raise ValueError(f"missing inputs {missing}")
                if name in FAIL:
                    raise RuntimeError("forced failure for testing")
                result = fn(state); used = result.pop("_tokens", 0)
                log(state["run_id"], name, result.pop("_status", "ok"), attempt, start, tokens=used)
                return result
            except Exception as e:
                log(state["run_id"], name, "failed", attempt, start, str(e))
                if attempt == 3:
                    raise
                time.sleep(attempt)
    return run

def build(checkpointer):
    g = StateGraph(State)
    previous = START
    for name, (fn, inputs, _, _) in REGISTRY.items():
        g.add_node(name, node(name, fn, inputs))
        g.add_edge(previous, name)
        previous = name
    g.add_edge(previous, END)
    return g.compile(checkpointer=checkpointer)

def orchestrate(run_id=None, resume=False, fail=()):
    run_id = run_id or uuid.uuid4().hex[:8]
    Path(f"data/runs/{run_id}").mkdir(parents=True, exist_ok=True)
    FAIL.clear()
    FAIL.update(fail)
    with SqliteSaver.from_conn_string("data/checkpoints.db") as saver:
        config = {"configurable": {"thread_id": run_id}}
        try:
            final = build(saver).invoke(None if resume else {"run_id": run_id}, config)
            print("Run", run_id, "finished")
            print(json.dumps(final.get("calculations"), indent=1))
        except Exception as e:
            print("ERROR:", type(e).__name__, str(e)[:300])
            print(f"Run {run_id} stopped. Resume with: python backend\\agents.py --resume {run_id}")

if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--resume"]:
        orchestrate(args[1], resume=True)
    elif args[:1] == ["--fail"]:
        orchestrate(fail=[args[1]])
    else:
        orchestrate()





