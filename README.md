# Adamanture — IoT Data Logger Market Intelligence

Evidence-backed market research platform to guide Adamanture's IoT Data Logger hardware, firmware and cloud product decisions.

## Stack
- Python 3.12+ (3.14 tested)
- SQLAlchemy 2.x + Alembic (DB-agnostic: SQLite for dev, PostgreSQL / Supabase for prod)
- Firecrawl MCP for web scraping
- Streamlit dashboard
- Pandas + Plotly for analysis

## Setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# edit .env
python -m src.db.init        # creates tables
python -m src.pipeline.run --target hardware --limit 10
streamlit run src/dashboard/app.py
```

## Layout
```
src/
  db/           SQLAlchemy models, session, init
  pipeline/     Orchestrator: discovery -> scrape -> extract -> persist
  scrapers/     Firecrawl wrappers
  extractors/   Spec extraction from HTML / PDF
  research/     Seed lists, query builders
  dashboard/    Streamlit app
sql/migrations/ Alembic
data/           Raw HTML, datasheets, SQLite db
reports/        Generated analyses
```

## Data integrity rules
- Every important claim has a `sources` row and an `evidence_claims` entry.
- Missing specs are `NULL` + `confidence='unavailable'`. Never fabricate.
- Dedupe key: `(manufacturer, model_number)`.

## Phased build (tracked in session TaskList)
0. Scaffolding
1. Schema + migrations
2. Pipeline skeleton
3. Hardware sweep (10 pilot → 30)
4. Software sweep (5 pilot → 15)
5. Market & customer research
6. Gap / PMF synthesis
7. Dashboard
8. Final report
