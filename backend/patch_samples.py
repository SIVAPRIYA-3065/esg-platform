from pathlib import Path
p = Path("app.py")
c = p.read_text()
c = c.replace('RAW, RUNS = Path("data/raw"), Path("data/runs")', 'RAW, RUNS, SAMPLES = Path("data/raw"), Path("data/runs"), Path("data/sample_runs")\nSAMPLES.mkdir(parents=True, exist_ok=True)')
c = c.replace('runs = sorted((p for p in RUNS.iterdir() if p.is_dir()), key=lambda p: p.stat().st_mtime, reverse=True)\n    run = st.selectbox("Run", [p.name for p in runs])',
 'runs = sorted((p for p in list(RUNS.iterdir()) + list(SAMPLES.iterdir()) if p.is_dir()), key=lambda p: p.stat().st_mtime, reverse=True)\n    run = st.selectbox("Run", [p.name for p in runs], format_func=lambda n: n + (" (saved sample)" if (SAMPLES / n).exists() else ""))')
c = c.replace('folder = RUNS / run\n', 'folder = SAMPLES / run if (SAMPLES / run).exists() else RUNS / run\n')
p.write_text(c)
print("patched")
