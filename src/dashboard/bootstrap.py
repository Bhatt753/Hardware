"""Deployment bootstrap: make sure the database the dashboard reads from is
usable even on a fresh container (Streamlit Cloud, Render, Docker).

Idempotent — safe to call on every app start. Never deletes or truncates data.
"""
from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import inspect as sa_inspect, select, func as sfunc

from src.config import ROOT, settings
from src.db.models import Base, Product, SoftwarePlatform, Industry, MarketGap, ResearchRun
from src.db.session import engine, SessionLocal


def _ensure_schema() -> set[str]:
    """Create any tables that are missing; return the ones that were created."""
    before = set(sa_inspect(engine).get_table_names())
    expected = set(Base.metadata.tables.keys())
    missing = expected - before
    if missing:
        Base.metadata.create_all(engine)
    return missing


def _is_empty() -> bool:
    with SessionLocal() as s:
        hw = s.scalar(select(sfunc.count(Product.id))) or 0
        sw = s.scalar(select(sfunc.count(SoftwarePlatform.id))) or 0
    return hw == 0 and sw == 0


def _ingest_raw_batches() -> dict[str, int]:
    """Replay every raw batch under data/raw into the DB.

    Uses the normal pipeline helpers so dedupe (company+model_number for
    hardware, name for software) prevents duplicate rows.
    """
    from src.pipeline.ingest import ingest_batch
    from src.db.repo import get_or_create_source
    from src.db.models import Source

    raw_dir = ROOT / "data" / "raw"
    summary = {"files": 0, "persisted": 0, "errors": 0}
    if not raw_dir.exists():
        return summary

    files = sorted(raw_dir.glob("*.json"))
    if not files:
        return summary

    with SessionLocal() as s:
        run = ResearchRun(
            target="bootstrap",
            query="auto-seed from data/raw/*.json",
            tool="bootstrap",
            status="running",
        )
        s.add(run)
        s.flush()
        run_id = run.id
        s.commit()

    for fp in files:
        try:
            payload = json.loads(fp.read_text(encoding="utf-8"))
            counts = ingest_batch(run_id, payload)
            summary["files"] += 1
            summary["persisted"] += counts.get("persisted", 0)
            summary["errors"] += counts.get("errors", 0)
        except Exception:
            summary["errors"] += 1

    with SessionLocal() as s:
        run = s.get(ResearchRun, run_id)
        if run:
            from datetime import datetime, UTC
            run.status = "completed"
            run.finished_at = datetime.now(UTC)
            run.summary = f"bootstrap: {summary['files']} files, {summary['persisted']} persisted"
            s.commit()
    return summary


def _seed_synthesis() -> dict[str, int]:
    """Seed industries + market gaps if missing. Idempotent."""
    with SessionLocal() as s:
        ic = s.scalar(select(sfunc.count(Industry.id))) or 0
        gc = s.scalar(select(sfunc.count(MarketGap.id))) or 0
    if ic > 0 and gc > 0:
        return {"industries": ic, "gaps": gc, "ran": 0}
    try:
        from src.research import synthesis
        if hasattr(synthesis, "seed_all"):
            synthesis.seed_all()
        elif hasattr(synthesis, "main"):
            synthesis.main()
    except Exception:
        pass
    with SessionLocal() as s:
        ic = s.scalar(select(sfunc.count(Industry.id))) or 0
        gc = s.scalar(select(sfunc.count(MarketGap.id))) or 0
    return {"industries": ic, "gaps": gc, "ran": 1}


def bootstrap() -> dict:
    """Run every startup step the dashboard needs. Returns a status dict."""
    created = _ensure_schema()
    status = {
        "database_url": settings.database_url,
        "db_file_exists": _db_file_exists(),
        "tables_created": sorted(created),
        "ingest_summary": {"files": 0, "persisted": 0, "errors": 0},
        "synthesis_summary": {"industries": 0, "gaps": 0, "ran": 0},
    }
    if _is_empty():
        status["ingest_summary"] = _ingest_raw_batches()
    status["synthesis_summary"] = _seed_synthesis()
    return status


def _db_file_exists() -> bool:
    url = settings.database_url
    if not url.startswith("sqlite:///"):
        return True
    path = url[len("sqlite:///"):]
    if path == ":memory:":
        return True
    return Path(path).exists()
