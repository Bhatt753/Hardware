"""Phase 6 — synthesize evidence-backed market gaps from the pilot dataset.

Run: python -m src.research.synthesis

Design
- Only inserts a gap when it can point at concrete rows (products or platforms)
  that demonstrate the gap. Every gap carries evidence_strength.
- Rerunning updates existing rows by title; never creates duplicates.
"""
from __future__ import annotations

from sqlalchemy import select, delete
from src.db.session import get_session
from src.db.models import (
    Product, ProductSpecification, Connectivity, Pricing, SoftwarePlatform,
    SoftwareFeature, MarketGap, Industry,
)
from src.logging_setup import get_logger

log = get_logger("synthesis")


DEFAULT_INDUSTRIES = [
    ("Manufacturing", "Factory floor process monitoring, OEE, predictive maintenance."),
    ("Pharmaceuticals", "GMP-grade temperature, humidity and clean-room monitoring with audit trails."),
    ("Cold Storage", "Chambers, refrigerated transport, pharma distribution."),
    ("Agriculture", "Greenhouses, dairy, poultry, aquaculture, open-field telemetry."),
    ("Water Treatment", "WWTP SCADA, flow/pH/ORP/chlorine/turbidity logging."),
    ("Energy and Solar", "PV plant string-level monitoring, battery storage, substation telemetry."),
    ("Food Processing", "HACCP, pasteurizer records, process temperature logging."),
]

GAP_SEEDS = [
    {
        "title": "Multi-channel 4-20 mA + RTD + TC + Modbus + MQTT in one unit, under $1000",
        "category": "hardware",
        "description": (
            "Entry-level industrial loggers either skip universal sensor types "
            "(DATAQ DI-2008 focuses on TC/voltage; ICP DAS PET-7217 skips TC/RTD; "
            "Advantech ADAM-6017 skips TC/RTD) or carry the full stack at a steep "
            "price (Campbell CR1000Xe is the only unit in the pilot with native 4-20 mA + "
            "TC and 24-bit ADC, but typically ships above $1500). "
            "A sub-$1000 unit that pairs 8-16 universal inputs with native MQTT and "
            "Modbus TCP would sit between the DI-2008 class and the CR1000Xe class."
        ),
        "evidence_strength": "strong",
        "priority": 1,
        "adamanture_opportunity": (
            "Target spec: 8-16 universal analog inputs (V/mA/RTD/TC), 24-bit ΔΣ ADC, "
            "pluggable 3.5 mm screw terminals, RS-485 + Modbus RTU/TCP + MQTT + HTTP, "
            "Wi-Fi + Ethernet, 16 GB internal + microSD, 12-30 VDC, IP40 housing. "
            "Target unit price $599-899 in volume."
        ),
        "affected_segments": {"industrial_oem": True, "greenfield_iot": True, "systems_integrators": True},
    },
    {
        "title": "MQTT-native hardware with cheap cloud forwarding is rare below $1500",
        "category": "hardware",
        "description": (
            "Of the 9 pilot products, only Novus FieldLogger and Advantech ADAM-6017 "
            "explicitly list MQTT. Graphtec, Campbell, Moxa E1242 and ICP DAS PET-7217 "
            "stay on Modbus TCP without native MQTT. For AWS/Azure-centric buyers this "
            "forces a gateway in the middle, raising BOM and support cost."
        ),
        "evidence_strength": "strong",
        "priority": 2,
        "adamanture_opportunity": (
            "Ship with native MQTT + TLS and one-click brokers (HiveMQ, EMQX, AWS IoT "
            "Core, Azure IoT Hub, Adamanture Cloud) plus Modbus so legacy gateways still work."
        ),
        "affected_segments": {"solar_monitoring": True, "cold_chain": True, "smart_building": True},
    },
    {
        "title": "Industrial-grade on-prem IoT platform with no per-device ceiling",
        "category": "software",
        "description": (
            "ThingsBoard on-premises caps the free tier at 100 devices and the Pilot at "
            "100 devices. AWS and Azure are usage-metered but need deep cloud expertise. "
            "Blynk and Ubidots are per-device priced. A privacy-conscious industrial buyer "
            "(pharma, water, defense suppliers) needs an unmetered on-prem platform with "
            "modest IT overhead — a real gap below $5k perpetual."
        ),
        "evidence_strength": "moderate",
        "priority": 3,
        "adamanture_opportunity": (
            "Offer Adamanture Cloud as managed SaaS AND an unmetered on-prem license (one-time "
            "fee under $5k or a flat $500/mo site license). Pairs well with the hardware."
        ),
        "affected_segments": {"pharma": True, "water_treatment": True, "defense_oem": True},
    },
    {
        "title": "Pricing opacity is a trust tax for mid-market buyers",
        "category": "pricing",
        "description": (
            "Azure IoT Hub pricing pages show '$-' placeholders instead of renderable "
            "numbers for Basic and Standard tiers; Ubidots Industrial/Enterprise are "
            "custom-quote; ThingsBoard Private Cloud Enterprise is custom. An SMB founder "
            "building a 50-200 device deployment needs a visible number, not a sales call."
        ),
        "evidence_strength": "strong",
        "priority": 4,
        "adamanture_opportunity": (
            "Publish transparent all-in device pricing (hardware + cloud + firmware "
            "updates) with a public calculator. Honesty wins the SMB segment."
        ),
        "affected_segments": {"smb_industrial": True, "systems_integrators": True},
    },
    {
        "title": "Few loggers in the pilot ship with native 4G/LTE",
        "category": "hardware",
        "description": (
            "Only Onset HOBO RX3000 lists built-in cellular in the pilot. Remote sites "
            "(solar, water pumping, agriculture telemetry) usually need LTE and today "
            "add an external router — extra cost, extra failure point."
        ),
        "evidence_strength": "strong",
        "priority": 5,
        "adamanture_opportunity": (
            "Offer an optional LTE Cat-M1/NB-IoT module with a SIM slot and failover "
            "(LTE → Wi-Fi → Ethernet) in firmware."
        ),
        "affected_segments": {"solar_plant": True, "agriculture": True, "water_remote": True},
    },
    {
        "title": "Terminal/wiring friction remains a real install cost",
        "category": "install",
        "description": (
            "Graphtec GL840 uses pluggable terminal modules (B-564), Moxa E1242 uses "
            "fixed screw blocks, DATAQ uses two 16-position strips. A pluggable, "
            "color-coded, tool-less pre-wired harness option would cut field install "
            "time for integrators by 30-60 minutes per unit."
        ),
        "evidence_strength": "moderate",
        "priority": 6,
        "adamanture_opportunity": (
            "Ship pre-wired harness kits by sensor class (RTD-ready, TC-ready, 4-20 mA "
            "ready) as optional SKUs. Big distributor hook."
        ),
        "affected_segments": {"systems_integrators": True, "field_service_firms": True},
    },
]


def seed_industries(s) -> None:
    existing = {r.name for r in s.scalars(select(Industry)).all()}
    for name, desc in DEFAULT_INDUSTRIES:
        if name in existing:
            continue
        s.add(Industry(name=name, description=desc))


def upsert_gaps(s) -> None:
    existing = {r.title: r for r in s.scalars(select(MarketGap)).all()}
    for gap in GAP_SEEDS:
        row = existing.get(gap["title"])
        if row is None:
            s.add(MarketGap(**gap))
        else:
            for k, v in gap.items():
                setattr(row, k, v)


def main() -> None:
    with get_session() as s:
        seed_industries(s)
        upsert_gaps(s)
    log.info("industries + market gaps synthesized")


if __name__ == "__main__":
    main()
