import json, os, re, subprocess, sys, time
from pathlib import Path
import pandas as pd
import streamlit as st
sys.path.insert(0, "backend")
from more_agents import write_report

st.set_page_config(page_title="ESG Intelligence", layout="wide")
st.title("ESG Sustainability Intelligence Platform")
RAW, RUNS, SAMPLES = Path("data/raw"), Path("data/runs"), Path("data/sample_runs")
SAMPLES.mkdir(parents=True, exist_ok=True)
RUNS.mkdir(parents=True, exist_ok=True)

def run_agents(args, company):
    with st.spinner("Agents running. This can take a few minutes."):
        done = subprocess.run([sys.executable, "backend/agents.py", *args], capture_output=True, text=True,
                              env={**os.environ, "ESG_COMPANY": company})
    st.code(done.stdout + done.stderr[-1000:])

with st.sidebar:
    password = os.getenv("APP_PASSWORD", "")
    unlocked = not password or st.text_input("Password to run or approve", type="password") == password
    upload = st.file_uploader("Upload a company report (PDF)", type="pdf")
    name = st.text_input("Company short name for the upload")
    if upload and name and st.button("Save document", disabled=not unlocked):
        folder = RAW / re.sub(r"[^a-z0-9_]", "", name.lower())
        folder.mkdir(parents=True, exist_ok=True)
        if any(folder.glob("*.pdf")):
            st.error("This company already has a PDF. Use another name.")
        else:
            (folder / "report.pdf").write_bytes(upload.getvalue())
            st.success("Saved")
    company = st.selectbox("Company", sorted((p.name for p in RAW.iterdir() if p.is_dir()), reverse=True))
    fail = st.checkbox("Force verification to fail (recovery demo)")
    if st.button("Run workflow (uses LLM tokens)", disabled=not unlocked):
        run_agents(["--fail", "verification"] if fail else [], company)
    runs = sorted((p for p in list(RUNS.iterdir()) + list(SAMPLES.iterdir()) if p.is_dir()), key=lambda p: p.stat().st_mtime, reverse=True)
    run = st.selectbox("Run", [p.name for p in runs], format_func=lambda n: n + (" (saved sample)" if (SAMPLES / n).exists() else ""))
    if run and st.button("Resume this run", disabled=not unlocked):
        run_agents(["--resume", run], company)

if not run:
    st.info("No runs yet.")
    st.stop()
folder = SAMPLES / run if (SAMPLES / run).exists() else RUNS / run
monitor, answers, calcs, conflict_tab, report = st.tabs(["Agent monitor", "Answers and approval", "Calculations and compliance", "Conflicts", "Report"])

with monitor:
    path = folder / "events.jsonl"
    if path.exists():
        e = pd.DataFrame([json.loads(line) for line in path.read_text().splitlines()])
        e["time"] = pd.to_datetime(e["time"], unit="s", utc=True).dt.tz_convert("Asia/Kolkata").dt.strftime("%H:%M:%S")
        a, b, c = st.columns(3)
        a.metric("Failed attempts", int((e.status == "failed").sum()))
        b.metric("LLM tokens", int(e.tokens.sum()))
        c.metric("Agent time (s)", round(e.latency_ms.sum() / 1000, 1))
        st.dataframe(e[["time", "agent", "status", "attempt", "latency_ms", "tokens", "error"]], hide_index=True)

with answers:
    path = folder / "answers.csv"
    if path.exists():
        df = pd.read_csv(path, encoding="utf-8-sig", dtype=str).fillna("")
        st.dataframe(df[["question", "status", "answer", "unit", "pdf_page", "approval", "approved_at"]], hide_index=True)
        i = st.selectbox("Review an answer", df.index, format_func=lambda n: df.question[n])
        r = df.loc[i]
        st.write(f"**Source:** {r.source_file}, PDF page {r.pdf_page}")
        st.info(r.quote or "No evidence found")
        unit = st.text_input("Unit", r.unit, key=f"unit_{run}_{i}")
        yes, no = st.columns(2)
        choice = "approved" if yes.button("Approve", disabled=not unlocked or r.status != "drafted") else "rejected" if no.button("Reject", disabled=not unlocked) else None
        if choice:
            if unit != r.unit:
                df.loc[i, "original_unit"] = r.unit
                df.loc[i, "unit"] = unit
            df.loc[i, "approval"] = choice
            df.loc[i, "approved_at"] = time.strftime("%Y-%m-%d %H:%M")
            df.to_csv(path, index=False, encoding="utf-8-sig")
            if (folder / "report_input.json").exists():
                write_report(run)
            st.rerun()
    else:
        st.write("No answers for this run yet.")

with calcs:
    path = folder / "report_input.json"
    if path.exists():
        data = json.loads(path.read_text())
        st.subheader("Scope 2, location-based (SYNTHETIC test data)")
        st.dataframe(pd.DataFrame(data["calculations"]), hide_index=True)
        st.subheader("Compliance findings")
        st.dataframe(pd.DataFrame(data["findings"]), hide_index=True)

with conflict_tab:
    import conflicts as cf
    base = str(folder.parent)
    items = cf.load(run, base)
    if not items:
        st.write("No conflicts recorded for this run.")
    for c in items:
        cid = c["conflict_id"]
        st.subheader(f"{c['facility']} {c['year']}: {c['status']}")
        st.write("Conflicting values (MWh):", c["values_mwh"])
        st.write("Sources:", c["sources"])
        if c["status"] != "open":
            st.write(f"Decision by {c['resolved_by']} at {c['resolved_at']}: {c['resolution']}. Reason: {c['reason']}")
            continue
        who = st.text_input("Your name", key="who_" + cid)
        why = st.text_input("Reason for your decision", key="why_" + cid)
        pick = st.selectbox("Value to use", c["values_mwh"], key="pick_" + cid)
        ready = bool(who.strip() and why.strip() and unlocked)
        a, b = st.columns(2)
        choice = "choose" if a.button("Use this value", disabled=not ready, key="a_" + cid) else "evidence" if b.button("Request evidence", disabled=not ready, key="b_" + cid) else None
        if choice:
            cf.resolve(run, cid, choice, float(pick), who.strip(), why.strip(), base)
            ri = folder / "report_input.json"
            if (RUNS / run).exists() and (folder / "checks.json").exists() and ri.exists():
                checks = json.loads((folder / "checks.json").read_text())
                data = json.loads(ri.read_text())
                keep = [x for x in data["calculations"] if "Scope 1" in str(x.get("facility", ""))]
                data["calculations"] = cf.calculate_after_decisions(checks, run, base) + keep
                ri.write_text(json.dumps(data))
                write_report(run)
            st.rerun()

with report:
    path = folder / "report.md"
    if path.exists():
        text = path.read_text(encoding="utf-8")
        st.download_button("Download report", text, file_name=f"esg_report_{run}.md")
        st.markdown(text)
