import sys, json
from pathlib import Path
import pandas as pd
sys.path.insert(0, "backend")
import agents
from more_agents import write_report

run = "demo1"
folder = Path(f"data/runs/{run}")
folder.mkdir(parents=True, exist_ok=True)
s = {"run_id": run, "records": "data/office_records.csv"}
s.update(agents.verification(s))
s.update(agents.calculation(s))
pd.DataFrame([{"question": "demo", "status": "missing", "answer": "", "unit": "", "pdf_page": "", "quote": "",
               "source_file": "", "company": "demo", "approval": "pending", "approved_at": ""}]).to_csv(folder / "answers.csv", index=False, encoding="utf-8-sig")
(folder / "report_input.json").write_text(json.dumps({"findings": [], "calculations": s["calculations"]}))
write_report(run)
for c in s["calculations"]:
    print(c["facility"], c["status"], c.get("tco2"))
