-- Target schema (not yet used by the code, which stores data in CSV/JSON files)
CREATE TABLE runs (run_id TEXT PRIMARY KEY, company TEXT, objective TEXT, started_at TEXT, status TEXT);
CREATE TABLE agent_events (event_id TEXT PRIMARY KEY, run_id TEXT REFERENCES runs, agent TEXT, status TEXT, attempt INT, latency_ms INT, tokens INT, cost REAL, error TEXT, time REAL);
CREATE TABLE documents (doc_id TEXT PRIMARY KEY, company TEXT, file_name TEXT, sha256 TEXT, source_url TEXT, retrieved_at TEXT, evidence_type TEXT CHECK (evidence_type IN ('primary','secondary')), boundary TEXT);
CREATE TABLE metrics (metric_id TEXT PRIMARY KEY, doc_id TEXT REFERENCES documents, metric TEXT, value REAL, unit TEXT, unit_source TEXT, financial_year TEXT, facility TEXT, actual_or_estimated TEXT, page_or_cell TEXT, confidence REAL, status TEXT);
CREATE TABLE emission_factors (factor_id TEXT PRIMARY KEY, name TEXT, value REAL, unit TEXT, source TEXT, version TEXT, year TEXT);
CREATE TABLE calculations (calc_id TEXT PRIMARY KEY, run_id TEXT REFERENCES runs, kind TEXT, input_metric_ids TEXT, factor_id TEXT REFERENCES emission_factors, result REAL, unit TEXT, status TEXT);
CREATE TABLE questions (question_id TEXT PRIMARY KEY, topic TEXT, text TEXT);
CREATE TABLE answers (answer_id TEXT PRIMARY KEY, run_id TEXT REFERENCES runs, question_id TEXT REFERENCES questions, status TEXT, answer TEXT, unit TEXT, original_unit TEXT, quote TEXT, doc_id TEXT REFERENCES documents, pdf_page INT);
CREATE TABLE answer_evidence (answer_id TEXT REFERENCES answers, metric_id TEXT REFERENCES metrics, calc_id TEXT REFERENCES calculations);
CREATE TABLE conflicts (conflict_id TEXT PRIMARY KEY, run_id TEXT, subject TEXT, values_json TEXT, reason TEXT, status TEXT);
CREATE TABLE compliance_findings (finding_id TEXT PRIMARY KEY, run_id TEXT, question_id TEXT, finding TEXT);
CREATE TABLE approvals (approval_id TEXT PRIMARY KEY, answer_id TEXT REFERENCES answers, decision TEXT, approved_by TEXT, approved_at TEXT);
