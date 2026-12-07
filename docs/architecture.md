# Architecture

```mermaid
flowchart TD
    U[User: dashboard] --> O[Orchestrator: LangGraph, retries, event log, checkpoints]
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
```

Agents pass file paths and small records through shared state. Every attempt is logged with status, latency and tokens. A failed run resumes from the last checkpoint.
