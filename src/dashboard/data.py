"""Data access helpers for the Streamlit dashboard.

All read operations against the market-intel database. Pandas DataFrames are
returned, cached per session.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st
from sqlalchemy import select, func as sfunc
from src.db.session import SessionLocal
from src.db.models import (
    Company, Product, ProductSpecification, Connectivity, SensorCompatibility,
    SoftwarePlatform, SoftwareFeature, Pricing, Source, EvidenceClaim,
    MarketGap, Industry, CustomerSegment, CustomerInterview, ResearchRun,
)


@st.cache_data(ttl=60)
def hardware_df() -> pd.DataFrame:
    with SessionLocal() as s:
        rows = s.execute(
            select(
                Product.id, Product.name, Product.model_number, Product.category,
                Company.name.label("company"), Company.country,
                Product.product_url, Product.datasheet_url, Product.description,
            ).join(Company, Product.company_id == Company.id)
        ).mappings().all()
        specs = {r.product_id: r for r in s.scalars(select(ProductSpecification)).all()}
        conn = {r.product_id: r for r in s.scalars(select(Connectivity)).all()}
        sc = {r.product_id: r for r in s.scalars(select(SensorCompatibility)).all()}

        data = []
        for r in rows:
            sp = specs.get(r["id"])
            cn = conn.get(r["id"])
            sens = sc.get(r["id"])
            data.append({
                **dict(r),
                "total_channels": sp.total_channels if sp else None,
                "analog_in": sp.analog_input_channels if sp else None,
                "digital_in": sp.digital_input_channels if sp else None,
                "4-20mA": sp.supports_4_20ma if sp else None,
                "0-10V": sp.supports_0_10v if sp else None,
                "RTD": sp.supports_rtd if sp else None,
                "Thermocouple": sp.supports_thermocouple if sp else None,
                "isolation": sp.channel_isolation if sp else None,
                "resolution_bits": sp.resolution_bits if sp else None,
                "sample_rate_hz": sp.sample_rate_hz if sp else None,
                "local_storage_mb": sp.local_storage_mb if sp else None,
                "power": sp.power_supply if sp else None,
                "temp_c": sp.operating_temp_c if sp else None,
                "RS485": cn.rs485 if cn else None,
                "Modbus RTU": cn.modbus_rtu if cn else None,
                "Modbus TCP": cn.modbus_tcp if cn else None,
                "MQTT": cn.mqtt if cn else None,
                "HTTP/REST": cn.http_rest if cn else None,
                "WiFi": cn.wifi if cn else None,
                "Ethernet": cn.ethernet if cn else None,
                "4G": cn.cellular_4g if cn else None,
                "USB": cn.usb if cn else None,
                "cloud_native": cn.cloud_native if cn else None,
            })
    df = pd.DataFrame(data)
    df = df.drop(columns=["id"], errors="ignore")
    return df


@st.cache_data(ttl=60)
def hardware_pricing_df() -> pd.DataFrame:
    with SessionLocal() as s:
        rows = s.execute(
            select(
                Product.model_number, Company.name.label("company"),
                Pricing.region, Pricing.currency, Pricing.price,
                Pricing.tier_name, Pricing.billing_period, Pricing.source_url, Pricing.notes,
            ).join(Product, Pricing.product_id == Product.id)
             .join(Company, Product.company_id == Company.id)
        ).mappings().all()
    return pd.DataFrame(rows)


@st.cache_data(ttl=60)
def software_df() -> pd.DataFrame:
    with SessionLocal() as s:
        rows = s.execute(select(SoftwarePlatform)).scalars().all()
        feat = {r.platform_id: r for r in s.scalars(select(SoftwareFeature)).all()}
        data = []
        for p in rows:
            f = feat.get(p.id)
            data.append({
                "name": p.name, "vendor": p.vendor, "category": p.category,
                "hosting": p.hosting, "open_source": p.open_source,
                "website": p.website, "description": p.description,
                "device_mgmt": f.device_management if f else None,
                "dashboards": f.dashboards if f else None,
                "alerts": f.alerts if f else None,
                "automation": f.automation_rules if f else None,
                "analytics": f.analytics if f else None,
                "REST API": f.rest_api if f else None,
                "MQTT": f.mqtt if f else None,
                "Modbus": f.modbus if f else None,
                "OTA": f.ota_updates if f else None,
                "multi_tenant": f.multi_tenant if f else None,
                "white_label": f.white_label if f else None,
            })
    return pd.DataFrame(data)


@st.cache_data(ttl=60)
def software_pricing_df() -> pd.DataFrame:
    with SessionLocal() as s:
        rows = s.execute(
            select(
                SoftwarePlatform.name.label("platform"),
                Pricing.tier_name, Pricing.price, Pricing.currency,
                Pricing.billing_period, Pricing.notes, Pricing.source_url,
            ).join(SoftwarePlatform, Pricing.software_platform_id == SoftwarePlatform.id)
        ).mappings().all()
    return pd.DataFrame(rows)


@st.cache_data(ttl=60)
def sources_df() -> pd.DataFrame:
    with SessionLocal() as s:
        rows = s.execute(select(Source)).scalars().all()
        data = [{
            "url": r.url, "kind": r.kind, "title": r.title,
            "retrieved_at": r.retrieved_at,
        } for r in rows]
    return pd.DataFrame(data)


@st.cache_data(ttl=60)
def evidence_df() -> pd.DataFrame:
    with SessionLocal() as s:
        rows = s.execute(
            select(
                EvidenceClaim.target_table, EvidenceClaim.target_id,
                EvidenceClaim.field, EvidenceClaim.claim_text,
                EvidenceClaim.confidence, EvidenceClaim.collected_at,
                Source.url.label("source_url"),
            ).join(Source, EvidenceClaim.source_id == Source.id)
        ).mappings().all()
    return pd.DataFrame(rows)


@st.cache_data(ttl=60)
def market_gaps_df() -> pd.DataFrame:
    with SessionLocal() as s:
        rows = s.scalars(select(MarketGap)).all()
        data = [{
            "title": r.title, "category": r.category,
            "evidence_strength": r.evidence_strength,
            "priority": r.priority, "description": r.description,
            "adamanture_opportunity": r.adamanture_opportunity,
        } for r in rows]
    return pd.DataFrame(data)


@st.cache_data(ttl=60)
def industries_df() -> pd.DataFrame:
    with SessionLocal() as s:
        rows = s.scalars(select(Industry)).all()
        data = [{"name": r.name, "description": r.description} for r in rows]
    return pd.DataFrame(data)


@st.cache_data(ttl=60)
def runs_df() -> pd.DataFrame:
    with SessionLocal() as s:
        rows = s.scalars(select(ResearchRun)).all()
        data = [{
            "id": r.id, "target": r.target, "tool": r.tool, "status": r.status,
            "started_at": r.started_at, "finished_at": r.finished_at,
            "discovered": r.discovered, "persisted": r.persisted, "errors": r.errors,
            "summary": r.summary,
        } for r in rows]
    return pd.DataFrame(data)


def overview_counts() -> dict:
    with SessionLocal() as s:
        return {
            "manufacturers": s.scalar(select(sfunc.count(Company.id))) or 0,
            "hardware_products": s.scalar(select(sfunc.count(Product.id))) or 0,
            "software_platforms": s.scalar(select(sfunc.count(SoftwarePlatform.id))) or 0,
            "sources": s.scalar(select(sfunc.count(Source.id))) or 0,
            "evidence": s.scalar(select(sfunc.count(EvidenceClaim.id))) or 0,
            "pricing_records": s.scalar(select(sfunc.count(Pricing.id))) or 0,
            "runs_total": s.scalar(select(sfunc.count(ResearchRun.id))) or 0,
            "runs_completed": s.scalar(select(sfunc.count(ResearchRun.id)).where(ResearchRun.status == "completed")) or 0,
            "industries": s.scalar(select(sfunc.count(Industry.id))) or 0,
            "market_gaps": s.scalar(select(sfunc.count(MarketGap.id))) or 0,
        }


# ---------- Aggregates for charts ----------

_HW_PROTOCOLS = ["RS485", "Modbus RTU", "Modbus TCP", "MQTT",
                 "HTTP/REST", "Ethernet", "WiFi", "4G", "USB"]
_HW_SENSORS = ["4-20mA", "0-10V", "RTD", "Thermocouple"]


@st.cache_data(ttl=60)
def hardware_connectivity_coverage() -> pd.DataFrame:
    df = hardware_df()
    if df.empty:
        return pd.DataFrame(columns=["protocol", "supported", "total", "pct"])
    rows = []
    n = len(df)
    for col in _HW_PROTOCOLS:
        if col not in df.columns:
            continue
        s = df[col].map(lambda v: 1 if v is True else 0).sum()
        rows.append({"protocol": col, "supported": int(s), "total": n,
                     "pct": round(100 * s / n, 1) if n else 0})
    return pd.DataFrame(rows).sort_values("pct", ascending=True)


@st.cache_data(ttl=60)
def hardware_sensor_coverage() -> pd.DataFrame:
    df = hardware_df()
    if df.empty:
        return pd.DataFrame(columns=["sensor", "supported", "total", "pct"])
    rows = []
    n = len(df)
    for col in _HW_SENSORS:
        if col not in df.columns:
            continue
        s = df[col].map(lambda v: 1 if v is True else 0).sum()
        rows.append({"sensor": col, "supported": int(s), "total": n,
                     "pct": round(100 * s / n, 1) if n else 0})
    return pd.DataFrame(rows).sort_values("pct", ascending=True)


@st.cache_data(ttl=60)
def hardware_country_counts() -> pd.DataFrame:
    df = hardware_df()
    if df.empty or "country" not in df.columns:
        return pd.DataFrame(columns=["country", "count"])
    s = df["country"].fillna("Unknown").value_counts().reset_index()
    s.columns = ["country", "count"]
    return s


@st.cache_data(ttl=60)
def hardware_channel_distribution() -> pd.DataFrame:
    df = hardware_df()
    if df.empty or "analog_in" not in df.columns:
        return pd.DataFrame(columns=["model_number", "company", "analog_in"])
    out = df[["model_number", "company", "analog_in"]].dropna(subset=["analog_in"]).copy()
    out["analog_in"] = out["analog_in"].astype(int)
    return out.sort_values("analog_in", ascending=True)


@st.cache_data(ttl=60)
def software_feature_matrix() -> pd.DataFrame:
    df = software_df()
    if df.empty:
        return pd.DataFrame()
    feats = ["device_mgmt", "dashboards", "alerts", "automation", "analytics",
             "REST API", "MQTT", "Modbus", "OTA", "multi_tenant", "white_label"]
    feats = [f for f in feats if f in df.columns]
    out = df[["name"] + feats].set_index("name")
    out = out.map(lambda v: 1 if v is True else (0 if v is False else None))
    return out


@st.cache_data(ttl=60)
def evidence_confidence_breakdown() -> pd.DataFrame:
    df = evidence_df()
    if df.empty or "confidence" not in df.columns:
        return pd.DataFrame(columns=["confidence", "count"])
    s = df["confidence"].fillna("unknown").value_counts().reset_index()
    s.columns = ["confidence", "count"]
    return s


@st.cache_data(ttl=60)
def evidence_by_target_table() -> pd.DataFrame:
    df = evidence_df()
    if df.empty or "target_table" not in df.columns:
        return pd.DataFrame(columns=["target_table", "count"])
    s = df["target_table"].fillna("unknown").value_counts().reset_index()
    s.columns = ["target_table", "count"]
    return s


@st.cache_data(ttl=60)
def market_gap_priority_counts() -> pd.DataFrame:
    df = market_gaps_df()
    if df.empty or "priority" not in df.columns:
        return pd.DataFrame(columns=["priority", "count"])
    s = df["priority"].fillna("unknown").astype(str).value_counts().reset_index()
    s.columns = ["priority", "count"]
    return s
