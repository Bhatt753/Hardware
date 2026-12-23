# Adamanture IoT Data Logger — PMF & Market Intelligence Report (Pilot v1)

**Generated:** 2026-12-23
**Scope:** Pilot research sweep — 9 hardware products, 5 software platforms, 7 target industries.
**Data source:** `data/adamanture.db` (SQLite). All findings are backed by rows in `sources` + `evidence_claims`.

---

## 1. Executive summary

The industrial multi-channel data-logger market is **mature but fragmented**:

- **Entry-level USB DAQ** ($300–700): DATAQ DI-2008, MCC USB-2408 — great value, no cloud, no MQTT.
- **Ethernet remote I/O** ($200–600): Advantech ADAM-6017, ICP DAS PET-7217, Moxa E1242 — Modbus TCP native, often no TC/RTD, rarely native MQTT.
- **Standalone industrial loggers** ($1000–3000+): Graphtec GL840, Campbell CR1000Xe, Comet MS6D — full sensor coverage, usually weaker cloud story.
- **Cloud-first loggers** ($800–1500): Onset HOBO RX3000, Novus FieldLogger — stronger cloud but channel count is modest or bound to vendor sensors.
- **Software is split** between hyperscaler usage-metered services (AWS IoT Core, Azure IoT Hub), general IoT PaaS (ThingsBoard, Blynk, Ubidots), and purpose-built verticals.

**Adamanture's defensible wedge** sits in the empty box: *affordable (under $1000), fully universal (V/mA/RTD/TC) 8–16 channel logger with native MQTT + Modbus + LTE option, paired with a transparently-priced cloud and an unmetered on-prem option*. Full gap analysis in §4.

---

## 2. Hardware competitor landscape (pilot, n=9)

| Company | Model | Country | AI ch | 4-20 mA | RTD | TC | MQTT | Modbus TCP |
|---|---|---|---:|:-:|:-:|:-:|:-:|:-:|
| Novus Automation | FieldLogger | BR | 8 | yes | yes | yes | yes | yes |
| DATAQ Instruments | DI-2008 | USA | 8 | yes | — | yes | — | — |
| Advantech | ADAM-6017 | TW | 8 | yes | — | — | yes | yes |
| ICP DAS | PET-7217 | TW | 8 | yes | — | — | — | yes |
| Moxa | ioLogik E1242 | TW | 4 | yes | — | — | — | yes |
| Onset HOBO | RX3000 | USA | smart-sensor | yes | — | — | — | — |
| Campbell Scientific | CR1000Xe | USA | 16 | yes (2 ch) | — | yes | — | — |
| Comet System | MS6D | CZ | multi | — | yes | yes | — | — |
| Graphtec | GL840 | JP | 20 (to 200) | yes | yes | yes | — | — |

### Key readings
- **Only 2/9** list native MQTT (Novus, Advantech). The rest rely on gateways.
- **Only Novus and Graphtec** carry the "full house" (V + mA + RTD + TC) in the pilot.
- **Only HOBO RX3000** has native 4G/LTE out of the box.
- **DATAQ DI-2008** is the only product in the pilot with a publicly-listed sub-$700 price for a complete multi-channel unit with 16-bit resolution and per-channel isolation.
- **Resolution**: 16-bit is the floor; Campbell and Novus push 24-bit ΔΣ for precision work.

---

## 3. Software platform landscape (pilot, n=5)

| Platform | Hosting | Open-source | MQTT | Modbus | Multi-tenant | Lowest paid tier |
|---|---|:-:|:-:|:-:|:-:|---|
| ThingsBoard | Cloud / on-prem | yes | yes | — | — | $49/mo Cloud Prototype |
| AWS IoT Core | Cloud | no | yes | — | — | usage-metered (≈$1/M msg) |
| Azure IoT Hub | Cloud | no | yes | — | — | undisclosed Basic B1 |
| Blynk | Cloud / enterprise | no | yes | gateway only | yes | $29/mo Starter |
| Ubidots | Cloud | no | yes | yes | yes | $99/mo Professional |

### Key readings
- **Transparent pricing is scarce**: Azure Basic/Standard tiers render `$-` on the public pricing page; Ubidots Industrial and ThingsBoard Enterprise require a quote.
- **MQTT is universal**; **Modbus is rare** (only Ubidots cites native Modbus in the pilot).
- **On-prem under 100 devices**: ThingsBoard Free is the only no-cost on-prem option; everything else is cloud-locked.
- **Analytics is a soft land-grab**: every vendor claims it, few show how it works.

---

## 4. Market gaps (evidence-backed, see `market_gaps` table)

| # | Gap | Strength | Adamanture angle |
|--:|---|---|---|
| 1 | Sub-$1000 universal (V/mA/RTD/TC) multi-channel with native MQTT + Modbus | strong | Price point between DATAQ ($599, no cloud) and CR1000Xe ($1500+). |
| 2 | Native MQTT in hardware below $1500 | strong | Only 2/9 ship it today — straight competitive advantage. |
| 3 | Unmetered on-prem industrial IoT platform under $5k perpetual | moderate | Serves pharma/water/defense suppliers blocked by cloud. |
| 4 | Transparent pricing (hardware + cloud + firmware) | strong | Public calculator vs hyperscaler/custom quotes. |
| 5 | Built-in 4G/LTE under $1500 | strong | Only HOBO RX3000 has it today. |
| 6 | Pre-wired harness kits (RTD / TC / 4-20 mA) | moderate | Cut integrator install time 30–60 min/unit. |

Details in the dashboard **Market Opportunities** tab.

---

## 5. Recommended Adamanture product configuration

### 5.1 Hardware — "Adamanture Logger 8/16"
- **Channel count:** 8 universal AI (base) + optional 8-ch expansion (total 16).
- **Universal inputs:** V (±20 mV to ±100 V), mA (0/4–20 with per-channel shunt), RTD (Pt100/Pt1000), TC (K/J/T/E/N/R/S/B), pulse/frequency on 2 channels.
- **ADC:** 24-bit ΔΣ per channel group.
- **Isolation:** per-channel (compete on DATAQ/Graphtec parity).
- **Terminals:** 3.5 mm pluggable, pre-wired harness SKU options.
- **Comms:** RS-485 (Modbus RTU/TCP), USB-C, 10/100 Ethernet, Wi-Fi 2.4 GHz, optional LTE Cat-M1.
- **Protocols:** MQTT (TLS), Modbus RTU/TCP, HTTP REST, OPC-UA optional.
- **Local storage:** 16 GB internal + microSD to 128 GB.
- **Power:** 12–30 VDC, optional PoE (802.3af).
- **Housing:** DIN-rail IP40, IP65 field box SKU.
- **Target BOM:** $220–280. **Target MSRP:** $699 (8 ch), $999 (16 ch).

### 5.2 Firmware
- Over-the-air updates signed + resumable (gap: only HOBO and a handful of IoT platforms cover OTA cleanly).
- Store-and-forward on connectivity loss (SD buffer).
- Edge rules engine (threshold + hysteresis + rate-limiting alarms).
- Zero-touch onboarding via QR → Adamanture Cloud.

### 5.3 Cloud platform — "Adamanture Cloud"
- Built on an open-source core (ThingsBoard CE or EMQX + TimescaleDB) to avoid lock-in and let us publish the on-prem bundle.
- Transparent pricing calculator on the website.
- Three skus:
  - **Free** — 5 devices, 30-day retention, community support.
  - **Growth** — $29/mo per 50 devices, 12 mo retention, email alerts.
  - **Enterprise** — $499/mo flat site license (unmetered devices, SSO, SLA).
  - **On-prem perpetual** — $4,999 one-time + 20% annual maintenance (gap #3).
- Native integrations: Grafana, AWS IoT, Azure IoT, MQTT bridge, REST webhooks, Slack/Email/SMS alerts.

### 5.4 Business model
- Hardware gross margin 55–65% at target BOM.
- Cloud ARR per hardware unit target: $50–120/device/yr.
- Channel: direct for pilots (<10 units), 2-tier distribution for scale (industrial distributors like RS Components, Allied, Mouser, Grainger).
- Pilot industries: cold storage + pharma (fast purchasing decisions, compliance tailwind) and solar O&M (LTE + remote telemetry fit).

---

## 6. What's missing (next phases)

The pilot deliberately stayed at n=9 hardware / n=5 software to validate the pipeline. To close the PMF case:

1. **Scale hardware to n=30** — add WAGO, Siemens, Beckhoff, Yokogawa (needs direct scrape), Delphin, Lascar, Omega, Testo, Eltek, Madgetech, Dewesoft, Dataq DI-4208, Ebro, MadgeTech, Omron ZR-RX45.
2. **Scale software to n=15** — add Datacake, Losant, Particle, Cumulocity, Node-RED/Grafana stack, MachineMetrics (vertical), Siemens Insights Hub, GE Proficy.
3. **Primary customer interviews** — 8–12 structured interviews across pharma QA, cold-chain operator, PV plant O&M, dairy/greenhouse, bottling line engineer. Capture pain points, current tools, willingness-to-pay.
4. **Distributor pricing** — pull from RS, Allied, Mouser, Grainger listings for the pilot products to compare street prices vs MSRP.
5. **Evidence verification pass** — downgrade `confidence='medium'` claims where only the summary hit was quoted rather than verbatim page text.

---

## 7. Appendix — how to reproduce

```powershell
cd D:\ADAMATURE\Hardware
.\.venv\Scripts\Activate.ps1
python -m src.db.init
# pipeline: each product scraped via web-fetch, written as data/raw/hw-batch-*.json
python -m src.pipeline.run open --target hardware --query "..."
python -m src.pipeline.run ingest --run <id> --file data/raw/<batch>.json
python -m src.pipeline.run close --run <id> --summary "..."
python -m src.research.synthesis
streamlit run src/dashboard/app.py
```
