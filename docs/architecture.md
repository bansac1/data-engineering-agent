# Architecture

## Overview

The AI Data Agent follows a three-tier architecture:

1. **Frontend (React)**: Clean, accessible UI for URL submission, job tracking, and dataset iteration
2. **Backend (FastAPI)**: Job orchestration with LLM-driven ingestion agent
3. **Storage**: DuckDB + Parquet for data, PostgreSQL for metadata

## Agent Flow

```
User Input (URL + Prompt) 
  ↓
Planner (LLM) → Structured Plan
  ↓
Executor → Tool Chain:
  - fetch → detect_format → parse → profile
  - propose_schema → normalise → validate → load
  ↓
Evaluator → Quality Check
  ↓
Recipe (YAML) → Reproducible Pipeline
```

## Tools

- **fetch**: Download with retries, handle redirects/compression
- **detect_format**: Content sniffing (CSV/Excel/JSON/PDF/etc)
- **parse_***: Format-specific parsers with UK data quirks
- **profile**: Statistical analysis, type inference
- **propose_schema**: LLM-assisted canonical mapping
- **normalise**: Wide→long, unit conversion, region codes
- **validate**: Pandera rules, quality gates
- **load**: Parquet storage + metadata registry

## Data Models

- **Job**: Orchestration state, progress, errors
- **Dataset**: Versioned data with schema + stats
- **Recipe**: YAML pipeline for reproducibility
- **LineageEvent**: Audit trail of transformations

## UK Government Context

- ONS/OECD data patterns (multi-row headers, footnotes)
- NUTS region code mapping
- OGL licence detection
- PII guards and audit trails
- Accessible UI following GDS patterns