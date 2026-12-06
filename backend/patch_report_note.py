from pathlib import Path
p = Path("backend/more_agents.py")
c = p.read_text()
old = 'detail = f"{c[\'tco2\']} tCO2 ({c[\'factor_source\']})" if c["status"] == "calculated" else f"blocked: {c[\'reason\']}"'
new = 'detail = (f"{c[\'tco2\']} tCO2 ({c[\'factor_source\']})" + (f"; {c[\'note\']}" if c.get("note") else "")) if c["status"] == "calculated" else f"blocked: {c[\'reason\']}"'
print("patched" if old in c else "NOT FOUND")
p.write_text(c.replace(old, new, 1))
