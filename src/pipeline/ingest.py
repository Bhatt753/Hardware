"""Ingest a JSON batch of research findings into the database.

Batch schema (see docs/batch-schema.md):

{
  "kind": "hardware" | "software" | "pricing" | "interview" | "gap",
  "items": [ ... items matching that kind ... ]
}

Design:
- Every item MUST carry a `sources: [{url, kind, title?}]` list.
- Every scalar spec SHOULD carry a `_evidence: { "field_name": {source_url, confidence, claim}, ... }`
  map; anything without evidence is stored but tagged confidence='low'.
- Dedupe keys: hardware -> (company, model_number); software -> name.
- Returns counts {discovered, persisted, errors}.
"""
from __future__ import annotations

from typing import Any
from sqlalchemy import select

from src.db.session import get_session
from src.db.models import ResearchRun
from src.db import repo
from src.logging_setup import get_logger

log = get_logger("pipeline.ingest")


HARDWARE_FIELDS = {
    "specs": {
        "total_channels", "analog_input_channels", "digital_input_channels",
        "analog_output_channels", "digital_output_channels",
        "supports_4_20ma", "supports_0_10v", "supports_rtd", "supports_thermocouple",
        "terminal_configuration", "channel_isolation", "resolution_bits",
        "sample_rate_hz", "local_storage_mb", "power_supply", "operating_temp_c",
        "enclosure_rating", "dimensions_mm", "weight_g", "certifications", "extras",
    },
    "connectivity": {
        "rs485", "rs232", "modbus_rtu", "modbus_tcp", "mqtt", "http_rest", "opc_ua",
        "wifi", "ethernet", "cellular_4g", "lora", "bluetooth", "usb",
        "cloud_native", "supported_clouds", "extras",
    },
    "sensor_compat": {
        "rtd_types", "thermocouple_types", "voltage_ranges", "current_ranges",
        "pulse_counter", "strain_gauge", "accepts_smart_sensors", "extras",
    },
}

SOFTWARE_FEATURE_FIELDS = {
    "device_management", "real_time_monitoring", "dashboards", "cloud_storage",
    "data_visualization", "alerts", "automation_rules", "analytics", "rest_api",
    "mqtt", "modbus", "ota_updates", "multi_tenant", "white_label", "integrations", "extras",
}


def _split(item: dict[str, Any], fields: set[str]) -> dict[str, Any]:
    return {k: v for k, v in item.items() if k in fields and v is not None}


def _record_sources(s, item: dict[str, Any]) -> list:
    out = []
    for src in item.get("sources", []) or []:
        out.append(repo.get_or_create_source(
            s, url=src["url"], kind=src.get("kind", "manufacturer"),
            title=src.get("title"), publisher=src.get("publisher"),
            raw_path=src.get("raw_path"),
        ))
    return out


def _record_evidence_for(s, sources, target_table: str, target_id: int, item: dict[str, Any]) -> None:
    evid = item.get("_evidence") or {}
    default_src = sources[0] if sources else None
    for field, info in evid.items():
        url = info.get("source_url")
        src = next((x for x in sources if x.url == url), default_src)
        if not src:
            continue
        repo.record_evidence(
            s, source=src, target_table=target_table, target_id=target_id,
            field=field, claim_text=info.get("claim", ""),
            confidence=info.get("confidence", "medium"),
            notes=info.get("notes"),
        )


def ingest_hardware(items: list[dict[str, Any]]) -> dict[str, int]:
    persisted = errors = 0
    with get_session() as s:
        for it in items:
            try:
                sources = _record_sources(s, it)
                company = repo.get_or_create_company(
                    s, name=it["company"], country=it.get("country"),
                    website=it.get("company_website"),
                )
                prod = repo.upsert_product(
                    s, company=company,
                    model_number=it["model_number"],
                    name=it.get("name") or it["model_number"],
                    category=it.get("category", "data_logger"),
                    description=it.get("description"),
                    product_url=it.get("product_url"),
                    datasheet_url=it.get("datasheet_url"),
                )
                spec = repo.set_specs(s, prod, **_split(it, HARDWARE_FIELDS["specs"]))
                conn = repo.set_connectivity(s, prod, **_split(it, HARDWARE_FIELDS["connectivity"]))
                sc = repo.set_sensor_compat(s, prod, **_split(it, HARDWARE_FIELDS["sensor_compat"]))

                _record_evidence_for(s, sources, "products", prod.id, it)
                for price in it.get("pricing", []) or []:
                    repo.add_pricing(s, product=prod, **price)
                persisted += 1
            except Exception:
                log.exception("hardware item failed: %s", it.get("model_number"))
                errors += 1
    return {"persisted": persisted, "errors": errors}


def ingest_software(items: list[dict[str, Any]]) -> dict[str, int]:
    persisted = errors = 0
    with get_session() as s:
        for it in items:
            try:
                sources = _record_sources(s, it)
                pf = repo.get_or_create_platform(
                    s, name=it["name"], vendor=it.get("vendor"),
                    website=it.get("website"), category=it.get("category", "general_iot"),
                    hosting=it.get("hosting"), open_source=it.get("open_source"),
                    description=it.get("description"),
                )
                repo.set_software_features(s, pf, **_split(it, SOFTWARE_FEATURE_FIELDS))
                _record_evidence_for(s, sources, "software_platforms", pf.id, it)
                for price in it.get("pricing", []) or []:
                    repo.add_pricing(s, platform=pf, **price)
                persisted += 1
            except Exception:
                log.exception("software item failed: %s", it.get("name"))
                errors += 1
    return {"persisted": persisted, "errors": errors}


def ingest_batch(run_id: int, payload: dict[str, Any]) -> dict[str, int]:
    kind = payload.get("kind")
    items = payload.get("items", [])
    if kind == "hardware":
        counts = ingest_hardware(items)
    elif kind == "software":
        counts = ingest_software(items)
    else:
        raise ValueError(f"unsupported batch kind: {kind}")

    with get_session() as s:
        r = s.scalar(select(ResearchRun).where(ResearchRun.id == run_id))
        if r:
            r.discovered = (r.discovered or 0) + len(items)
            r.persisted = (r.persisted or 0) + counts["persisted"]
            r.errors = (r.errors or 0) + counts["errors"]
    counts["discovered"] = len(items)
    return counts
