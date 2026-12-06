from pathlib import Path

def swap(path, old, new, label):
    p = Path(path)
    c = p.read_text()
    if old not in c:
        print("NOT FOUND:", label)
        return
    p.write_text(c.replace(old, new, 1))
    print("patched:", label)

swap("backend/agents.py",
     "from verify_calc import check_electricity, scope2_location",
     "from verify_calc import check_electricity, scope2_location\nfrom conflicts import calculate_after_decisions\nfrom calc2 import conflict_records, scope1_fuel",
     "imports")

swap("backend/agents.py",
     'def verification(s):\n    return {"checks": check_electricity(pd.read_csv(s["records"], encoding="utf-8-sig"))}\n',
     'def verification(s):\n'
     '    checks = check_electricity(pd.read_csv(s["records"], encoding="utf-8-sig"))\n'
     '    folder = Path(f"data/runs/{s[\'run_id\']}")\n'
     '    folder.mkdir(parents=True, exist_ok=True)\n'
     '    (folder / "checks.json").write_text(json.dumps(checks))\n'
     '    if not (folder / "conflicts.json").exists():\n'
     '        (folder / "conflicts.json").write_text(json.dumps(conflict_records(checks, s["run_id"])))\n'
     '    return {"checks": checks}\n',
     "verification")

swap("backend/agents.py",
     'def calculation(s):\n    return {"calculations": [dict(facility=c["facility"], **scope2_location(c)) for c in s["checks"]]}\n',
     'def calculation(s):\n'
     '    out = calculate_after_decisions(s["checks"], s["run_id"])\n'
     '    office = pd.read_csv("data/office_records.csv", encoding="utf-8-sig")\n'
     '    for _, r in office[office.metric == "Diesel"].iterrows():\n'
     '        res = scope1_fuel("diesel", float(r["value"]))\n'
     '        res["facility"] = f"{r[\'facility\']} (Scope 1 diesel)"\n'
     '        out.append(res)\n'
     '    return {"calculations": out}\n',
     "calculation")

swap("app.py",
     'monitor, answers, calcs, report = st.tabs(["Agent monitor", "Answers and approval", "Calculations and compliance", "Report"])',
     'monitor, answers, calcs, conflict_tab, report = st.tabs(["Agent monitor", "Answers and approval", "Calculations and compliance", "Conflicts", "Report"])',
     "tabs")

block = '''with conflict_tab:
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

'''
swap("app.py", "with report:\n", block + "with report:\n", "conflicts tab")
