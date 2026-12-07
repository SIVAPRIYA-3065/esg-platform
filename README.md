# ESG Sustainability Intelligence Platform

A multi-agent system that reads company sustainability reports (BRSR), extracts ESG metrics with page references, answers questions with cited evidence, runs rule-based checks and calculations, and produces an approved report. Built for the Impactree assignment.

**Live app (saved sample run only):** https://esg-platform-amju.onrender.com
**Demo video:** TODO
**Domain:** BRSR (India). GRI, IFRS S1/S2 and ESRS are not implemented.

## What works

- 12 agents run in order through a LangGraph graph: Planner, Research, Web Search, Web Scraping, Document Extraction, ESG Mapping, RAG, Verification, Calculation, Compliance, Report Generation, plus the Orchestrator (the graph itself, with retries, event log and checkpoint resume).
- Extraction from PDF text, Excel (merged cells, hidden sheets, formulas), Word tables, and scanned PDFs with OCR (Tesseract).
- E/S/G classifier (sentence embeddings + logistic regression), trained on 251 chunks labelled by the author.
- Hybrid retrieval (semantic + BM25) with a small glossary; answers cite a quote and PDF page.
- Conflict detection for electricity (unit conversion, hidden-draft warning) and location-based Scope 2. A conflict blocks the calculation.
- Compliance rules separating not applicable, not material, missing disclosure, not found (needs check) and potential non-compliance.
- Conflicts tab: a person chooses a value or requests evidence; name, reason and time are saved, and the blocked calculation then runs with the chosen value.
- Streamlit dashboard: run workflow, agent monitor (status, latency, tokens), answers with human approval, calculations, report. Resume after a forced failure.

## Architecture

```mermaid
flowchart TD
    U[User: Streamlit dashboard] --> O[Orchestrator: LangGraph, retries, event log, checkpoints]
    O --> P[Planner]
    P --> R[Research]
    R --> WS[Web Search]
    WS --> WC[Web Scraping]
    WC --> DE[Document Extraction]
    DE --> M[ESG Mapping: E/S/G classifier]
    M --> RAG[RAG: hybrid retrieval and LLM answers]
    RAG --> V[Verification: unit and conflict checks]
    V --> C[Calculation: rules only, no LLM]
    C --> CO[Compliance: rule engine]
    CO --> RG[Report Generation: approved answers only]
    RAG --> H{{Human approval}}
    H --> RG
    V --> X{{Conflict decision by a person}}
    X --> C
```

Agents pass file paths and small records through shared state. Every attempt is logged (status, latency, tokens) and a failed run resumes from its last checkpoint. Full notes: docs/architecture.md. Target database schema: docs/schema.sql (not yet used by the code).

## Tech stack

Python 3.13, LangGraph (SQLite checkpoints), Streamlit, PyMuPDF, pdfplumber, openpyxl, python-docx, Tesseract, fastembed (BAAI/bge-small-en-v1.5), scikit-learn, rank-bm25, ddgs, an OpenAI-compatible LLM API (Groq, openai/gpt-oss-120b).

## Run locally (Windows PowerShell)

~~~
git clone https://github.com/SIVAPRIYA-3065/esg-platform.git
cd esg-platform
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
winget install UB-Mannheim.TesseractOCR
~~~

Create a file named .env (never commit it):

~~~
LLM_API_KEY=your-key
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=openai/gpt-oss-120b
APP_PASSWORD=optional-password-for-the-dashboard
~~~

Optional variables: ESG_COMPANY (default ultratech), ESG_OBJECTIVE, LIGHT_MODE=1 (skips the classifier step).

~~~
python backend\build_index.py          # only if you change the PDFs
python backend\agents.py               # full 12-agent run
python backend\more_agents.py RUN-ID   # approve answers in the terminal
streamlit run app.py                   # dashboard
python -m pytest tests -q
~~~

A full run uses about 20,000 LLM tokens.

## Data

| Data | Source |
|---|---|
| BRSR FY 2025-26: UltraTech, Ambuja, Shree Cement | NSE/BSE filings (links in data/sources.csv, TODO) |
| India grid factor 0.675 tCO2/MWh (FY 2025-26) | CEA CO2 Baseline Database v22.0 |
| Synthetic test files (fictional company) | data/synthetic/ |
| 251 hand-labelled text chunks | data/ground_truth/chunks_to_label.csv |
| 300-question set | data/ground_truth/questionnaire_300.csv (75 topics x 2 wordings x 2 years, written by the author; not an official 300-question form) |

Shree Cement is held out and not yet used in any score.

## Accuracy scores

| Score | Result | Basis and limits |
|---|---|---|
| Classifier macro F1 | 0.77 both ways (keyword baseline 0.70 and 0.64) | Train one company, test the other; same sector; one labeller |
| Extraction, UltraTech | values 50/50, units 49/50 | 50 random FY 2025-26 rows from PDF pages 14, 15, 16, 18; 19 are zeros; compared by an AI assistant; not independently verified by the author |
| Extraction, Ambuja | values 30/30, units 27/30 | 30 non-zero rows, pages 37-41; compared by an AI assistant, not manual |
| Auto-fill | 14/20 = 0.70 | First 20 of 300 questions, UltraTech only; answer key read by an AI assistant from the PDF |
| Evidence coverage | 1.00 (quote and page present), 0.875 (evidence supports the correct answer) | Same 20 questions |
| Validation pass rate | 17/17 rule tests | Author-written tests of the rules, not general robustness |

The extraction and unit rules were written while looking at UltraTech, so those scores are optimistic. The glossary was tuned on failed UltraTech questions and its effect on auto-fill has not been re-measured.

## Stress tests

| Test | Result | Limit |
|---|---|---|
| Corrupted .xlsx | openpyxl raised BadZipFile | Library behaviour only; the workflow's handling of a corrupted upload is not tested |
| 100,000-row .xlsx | 100,000 rows read in 7.4 s | Reading only; extraction, mapping and answering not run at this size |
| 3 PDFs, 114 pages | opened in 0.1 s | Not a very large PDF |
| Duplicate PDF | identical SHA-256 hash | Detection is possible; the app does not yet reject duplicates |
| Forced agent failure | verification failed 3 times, run stopped; resume continued from checkpoint without repeating earlier agents | Run on the synthetic electricity data |
| Free Render instance | ran out of memory during a workflow (512 MB) | Cloud shows a saved sample run |
| LLM rate limit | batch runs retry on HTTP 429/5xx with backoff | A real limit was not forced |

## Known limitations

- The free Render instance (512 MB) ran out of memory during a workflow, so the live app shows a saved sample run. The full workflow was run locally.
- The saved sample run predates the four web agents, so they show not_implemented in it.
- Calculations cover location-based Scope 2 and diesel Scope 1 (CO2 only), on synthetic data. Market-based Scope 2 and Scope 3 are not built.
- Conflict detection covers electricity only (same facility and year, after unit conversion). It does not compare period, boundary or actual vs estimated.
- Web search uses a free library and can be rate limited. Scraping respects robots.txt and rate limits but does not render JavaScript or read PDFs. Web evidence is stored but not yet used in answers.
- The compliance engine has no framework configuration file yet.
- Data is stored in CSV and JSON files. docs/schema.sql is the intended schema; the code does not use it yet.
- Ambuja's figures are standalone and include merged Sanghi and Penna; UltraTech's are consolidated unless stated. They are not like-for-like. Ambuja reports Scope 1 and 2 as CO2 only, UltraTech as CO2e.
- Retrieval filters by company only, not by period or facility.
