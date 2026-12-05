from pathlib import Path
p = Path("app.py")
c = p.read_text()
c = c.replace('with st.sidebar:\n', '''with st.sidebar:
    password = os.getenv("APP_PASSWORD", "")
    unlocked = not password or st.text_input("Password to run or approve", type="password") == password
''', 1)
for old in ['"Save document"', '"Run workflow (uses LLM tokens)"', '"Resume this run"', '"Reject"']:
    c = c.replace(f'button({old})', f'button({old}, disabled=not unlocked)')
c = c.replace('disabled=r.status != "drafted"', 'disabled=not unlocked or r.status != "drafted"')
p.write_text(c)
print("password gate added")
