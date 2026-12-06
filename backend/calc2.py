FUELS = {
    "diesel": {"density_kg_per_l": 0.83, "gcv_kcal_per_kg": 10500, "ef_g_per_mj": 69.1,
               "source": "CEA CO2 Baseline Database v22.0 User Guide, Appendix B (diesel density, GCV, emission factor)"},
}
KJ_PER_KCAL = 4.1868

def scope1_fuel(fuel, litres):
    if fuel not in FUELS:
        return {"status": "blocked", "reason": f"no emission factor for {fuel}", "tco2": None}
    f = FUELS[fuel]
    mj = litres * f["density_kg_per_l"] * f["gcv_kcal_per_kg"] * KJ_PER_KCAL / 1000
    return {"status": "calculated", "tco2": round(mj * f["ef_g_per_mj"] / 1_000_000, 3), "litres": litres,
            "energy_mj": round(mj, 1), "factor_g_per_mj": f["ef_g_per_mj"], "factor_source": f["source"],
            "basis": "CO2 only"}

def intensity(emissions_t, output_t):
    if not output_t:
        return {"status": "blocked", "reason": "no output quantity", "kg_per_t": None}
    return {"status": "calculated", "kg_per_t": round(emissions_t * 1000 / output_t, 3)}

def conflict_records(checks, run_id):
    out = []
    for c in checks:
        if c["status"] == "conflict":
            out.append({"conflict_id": f"{run_id}-{c['facility']}-{c['year']}".replace(" ", "_"), "run_id": run_id,
                        "facility": c["facility"], "year": c["year"], "values_mwh": c["values_mwh"],
                        "sources": c["sources"], "reason": "different values for the same facility and year after unit conversion",
                        "status": "open", "resolution": "", "chosen_mwh": None, "resolved_by": "", "resolved_at": ""})
    return out
