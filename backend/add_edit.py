from pathlib import Path
p = Path("backend/more_agents.py")
c = p.read_text()
c = c.replace('("a", "r", "s")', '("a", "r", "s", "e")')
c = c.replace('a = approve, r = reject, s = skip: ', 'a = approve, e = edit unit and approve, r = reject, s = skip: ')
c = c.replace('        if key != "s":\n', '''        if key == "e":
            df.loc[i, "original_unit"] = r["unit"]
            df.loc[i, "unit"] = input("correct unit: ").strip()
            key = "a"
        if key != "s":
''')
p.write_text(c)
print("edit option added")
