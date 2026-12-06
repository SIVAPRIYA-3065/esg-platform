from pathlib import Path
p = Path("backend/agents.py")
c = p.read_text()
old = '        except Exception:\n            print(f"Run {run_id} stopped.'
new = '        except Exception as e:\n            print("ERROR:", type(e).__name__, str(e)[:300])\n            print(f"Run {run_id} stopped.'
print("patched" if old in c else "NOT FOUND")
p.write_text(c.replace(old, new, 1))
