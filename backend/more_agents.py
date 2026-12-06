import json, os, subprocess, sys, time
from pathlib import Path
import pandas as pd
sys.path.insert(0, "backend")
from compliance import assess

QUESTIONS = "data/ground_truth/questions_starter.csv"
COMPANY = os.getenv("ESG_COMPANY", "ultratech")

def rag(s):
    done = subprocess.run([sys.executable, "backend/rag.py", COMPANY, QUESTIONS], capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(done.stderr.strip()[-300:])
    df = pd.read_csv(f"data/answers_{COMPANY}.csv", encoding="utf-8-sig", dtype=str).fillna("")
    df["source_file"] = next(Path("data/raw", COMPANY).glob("*.pdf")).name
    df["company"] = COMPANY
    df["approval"] = "pending"
    df["approved_at"] = ""
    out = f"data/runs/{s['run_id']}/answers.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    return {"answers": out, "_tokens": int(df["tokens"].astype(int).sum())}

def compliance(s):
    path = Path("backend/compliance_config.json")
    config = json.loads(path.read_text()) if path.exists() else {}
    findings = []
    for r in pd.read_csv(s["answers"], encoding="utf-8-sig", dtype=str).fillna("").to_dict("records"):
        rule = config.get(r["question"], {})
        if r["status"] == "needs_review":
            result = "needs_review"
        else:
            result = assess(dict(applicable=rule.get("applicable", True), material=rule.get("material", True),
                                 value=r["answer"] if r["status"] == "drafted" else None, search_confirmed=False))
        findings.append({"question": r["question"], "finding": result})
    return {"findings": findings}

def write_report(run_id):
    folder = Path(f"data/runs/{run_id}")
    data = json.loads((folder / "report_input.json").read_text())
    df = pd.read_csv(folder / "answers.csv", encoding="utf-8-sig", dtype=str).fillna("")
    company = df.company.iloc[0] if "company" in df else COMPANY
    lines = [f"# ESG report, run {run_id}", "", f"## {company}: approved answers", ""]
    for r in df[df.approval == "approved"].to_dict("records"):
        lines.append(f"- {r['question']} **{r['answer']} {r['unit']}** ({r['source_file']}, PDF page {r['pdf_page']}; approved {r['approved_at']})")
    lines += ["", f"Not approved and therefore left out: {(df.approval != 'approved').sum()}", "", "## Compliance findings", ""]
    lines += [f"- {f['question']} : {f['finding']}" for f in data["findings"]]
    lines += ["", "## SYNTHETIC TEST DATA (fictional company, not " + company + ")", "", "Location-based Scope 2, CO2 only:", ""]
    for c in data["calculations"]:
        detail = (f"{c['tco2']} tCO2 ({c['factor_source']})" + (f"; {c['note']}" if c.get("note") else "")) if c["status"] == "calculated" else f"blocked: {c['reason']}"
        lines.append(f"- {c['facility']}: {detail}")
    (folder / "report.md").write_text("\n".join(lines), encoding="utf-8")
    return str(folder / "report.md")

def report_generation(s):
    folder = Path(f"data/runs/{s['run_id']}")
    (folder / "report_input.json").write_text(json.dumps({"findings": s["findings"], "calculations": s["calculations"]}))
    return {"report": write_report(s["run_id"])}

if __name__ == "__main__":
    run_id = sys.argv[1]
    path = f"data/runs/{run_id}/answers.csv"
    df = pd.read_csv(path, encoding="utf-8-sig", dtype=str).fillna("")
    for i, r in df[(df.status == "drafted") & (df.approval == "pending")].iterrows():
        print(f"\n{r['question']}\n  {r['answer']} {r['unit']} | PDF page {r['pdf_page']}\n  quote: {r['quote']}")
        key = ""
        while key not in ("a", "r", "s", "e"):
            key = input("a = approve, e = edit unit and approve, r = reject, s = skip: ").strip().lower()
        if key == "e":
            df.loc[i, "original_unit"] = r["unit"]
            df.loc[i, "unit"] = input("correct unit: ").strip()
            key = "a"
        if key != "s":
            df.loc[i, "approval"] = "approved" if key == "a" else "rejected"
            df.loc[i, "approved_at"] = time.strftime("%Y-%m-%d %H:%M")
        df.to_csv(path, index=False, encoding="utf-8-sig")
    print("Report written to", write_report(run_id))

