from pathlib import Path
p = Path("README.md")
c = p.read_text(encoding="utf-8")
c = c.replace("- Conflict detection covers electricity only; it does not compare period, boundary or actual vs estimated, and there is no conflict review screen.",
 "- Conflict detection covers electricity only (same facility and year, after unit conversion). It does not compare period, boundary or actual vs estimated.")
c = c.replace("Calculations cover location-based Scope 2 (CO2 only) on synthetic electricity data. Market-based Scope 2, Scope 1 and Scope 3 calculations are not built.",
 "Calculations cover location-based Scope 2 and diesel Scope 1 (CO2 only), on synthetic data. Market-based Scope 2 and Scope 3 are not built.")
c = c.replace("- Streamlit dashboard:",
 "- Conflicts tab: a person chooses a value or requests evidence; name, reason and time are saved, and the blocked calculation then runs with the chosen value.\n- Streamlit dashboard:", 1)
p.write_text(c, encoding="utf-8")
print("README updated")
