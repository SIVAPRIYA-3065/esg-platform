import pandas as pd

TO_MWH = {"MWh": 1.0, "GWh": 1000.0, "kWh": 0.001}
GRID = {"2025-26": (0.675, "CEA CO2 Baseline Database v22.0"),
        "2024-25": (0.710, "CEA CO2 Baseline Database v22.0")}

def check_electricity(df):
    d = df[(df.metric == "Electricity") & (df.facility != "Total")].copy()
    d["mwh"] = [v * TO_MWH[u] for v, u in zip(d.value, d.unit)]
    d["draft"] = d.note.fillna("").str.contains("hidden")
    results = []
    for (facility, year), g in d.groupby(["facility", "year"]):
        main = sorted(set(g[~g.draft].mwh.round(3)))
        drafts = sorted(set(g[g.draft].mwh.round(3)))
        status = "no_primary_evidence" if not main else "conflict" if len(main) > 1 else "consistent"
        warning = "draft differs" if main and any(x not in main for x in drafts) else ""
        results.append({"facility": facility, "year": year, "status": status, "values_mwh": main,
                        "draft_values_mwh": drafts, "warning": warning,
                        "sources": [f"{f} {r}" for f, r in zip(g.file, g.reference)]})
    return results

def scope2_location(result):
    if result["status"] != "consistent":
        return {"status": "blocked", "reason": result["status"], "tco2": None}
    if result["year"] not in GRID:
        return {"status": "blocked", "reason": "no emission factor for year", "tco2": None}
    factor, source = GRID[result["year"]]
    mwh = result["values_mwh"][0]
    return {"status": "calculated", "tco2": round(mwh * factor, 3), "mwh": mwh,
            "factor_tco2_per_mwh": factor, "factor_source": source}

if __name__ == "__main__":
    for r in check_electricity(pd.read_csv("data/office_records.csv", encoding="utf-8-sig")):
        print(r["facility"], r["status"], r["values_mwh"], "drafts:", r["draft_values_mwh"], r["warning"])
        print("   Scope 2:", scope2_location(r))
