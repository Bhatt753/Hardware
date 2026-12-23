"""Research run lifecycle: open/close rows in `research_runs`.

The actual scrape/search calls are made by the operator (me, Claude Code) via
Firecrawl MCP, because those tools aren't available inside Python. This module
is the persistence spine: it opens a run, accepts ingest batches via JSON, and
closes the run with a summary.

CLI:
    python -m src.pipeline.run open --target hardware --query "industrial multi-channel data logger"
    python -m src.pipeline.run ingest --run 3 --file data/raw/batch-3.json
    python -m src.pipeline.run close --run 3 --summary "10 products, 2 skipped"
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, UTC
from pathlib import Path

from sqlalchemy import select
from src.db.session import get_session
from src.db.models import ResearchRun
from src.logging_setup import get_logger
from src.pipeline.ingest import ingest_batch

log = get_logger("pipeline.run")


def open_run(target: str, query: str | None, tool: str | None) -> int:
    with get_session() as s:
        r = ResearchRun(target=target, query=query, tool=tool, status="running")
        s.add(r)
        s.flush()
        rid = r.id
        log.info("opened research_run #%d target=%s", rid, target)
        return rid


def close_run(run_id: int, summary: str | None, status: str = "completed") -> None:
    with get_session() as s:
        r = s.scalar(select(ResearchRun).where(ResearchRun.id == run_id))
        if not r:
            raise SystemExit(f"run {run_id} not found")
        r.finished_at = datetime.now(UTC)
        r.status = status
        r.summary = summary
        log.info("closed run #%d status=%s", run_id, status)


def ingest(run_id: int, path: Path) -> None:
    payload = json.loads(path.read_text(encoding="utf-8"))
    counts = ingest_batch(run_id, payload)
    log.info("run #%d ingested: %s", run_id, counts)


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    o = sub.add_parser("open")
    o.add_argument("--target", required=True, choices=["hardware", "software", "market", "customer"])
    o.add_argument("--query", default=None)
    o.add_argument("--tool", default="firecrawl_search")

    i = sub.add_parser("ingest")
    i.add_argument("--run", type=int, required=True)
    i.add_argument("--file", type=Path, required=True)

    c = sub.add_parser("close")
    c.add_argument("--run", type=int, required=True)
    c.add_argument("--summary", default=None)
    c.add_argument("--status", default="completed")

    args = p.parse_args()
    if args.cmd == "open":
        print(open_run(args.target, args.query, args.tool))
    elif args.cmd == "ingest":
        ingest(args.run, args.file)
    elif args.cmd == "close":
        close_run(args.run, args.summary, args.status)


if __name__ == "__main__":
    main()
