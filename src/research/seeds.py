"""Seed lists — curated starting points for research sweeps.

These are *candidates to investigate*, NOT verified claims. The pipeline must
confirm each via primary sources before persisting specs.
"""

# Industrial multi-channel data logger manufacturers (candidates).
HARDWARE_SEEDS: list[dict[str, str]] = [
    {"company": "Campbell Scientific", "country": "USA", "site": "https://www.campbellsci.com", "hint": "CR1000X, CR6"},
    {"company": "HBK (Hottinger Bruel & Kjaer)", "country": "DE", "site": "https://www.hbkworld.com", "hint": "QuantumX, MGCplus"},
    {"company": "Delphin Technology", "country": "DE", "site": "https://www.delphin.com", "hint": "ProfiMessage, Expert Logger"},
    {"company": "National Instruments (NI)", "country": "USA", "site": "https://www.ni.com", "hint": "CompactDAQ, CompactRIO"},
    {"company": "Yokogawa", "country": "JP", "site": "https://www.yokogawa.com", "hint": "GX / GP series, DX1000"},
    {"company": "Omega Engineering", "country": "USA", "site": "https://www.omega.com", "hint": "OM-SQ2010, OMB-DAQ"},
    {"company": "Graphtec", "country": "JP", "site": "https://www.graphteccorp.com", "hint": "GL240, GL840, midi LOGGER"},
    {"company": "HIOKI", "country": "JP", "site": "https://www.hioki.com", "hint": "LR8450, Memory HiLogger"},
    {"company": "Advantech", "country": "TW", "site": "https://www.advantech.com", "hint": "ADAM-6000, WISE-4000"},
    {"company": "Moxa", "command": "", "country": "TW", "site": "https://www.moxa.com", "hint": "ioLogik E1200, E2200"},
    {"company": "Onset HOBO", "country": "USA", "site": "https://www.onsetcomp.com", "hint": "MX, UX120, HOBO RX"},
    {"company": "Lascar Electronics", "country": "UK", "site": "https://www.lascarelectronics.com", "hint": "EL-WiFi, EL-USB"},
    {"company": "Testo", "country": "DE", "site": "https://www.testo.com", "hint": "Saveris, 174H / 175"},
    {"company": "T&D Corporation", "country": "JP", "site": "https://tandd.com", "hint": "TR-7wf, RTR-500"},
    {"company": "Rotronic", "country": "CH", "site": "https://www.rotronic.com", "hint": "HL-20, HL-1D"},
    {"company": "Elitech", "country": "CN/US", "site": "https://www.elitechus.com", "hint": "RC-5, GSP-6"},
    {"company": "Omron", "country": "JP", "site": "https://industrial.omron.us", "hint": "ZR-RX / ZR-RX45"},
    {"company": "Siemens", "country": "DE", "site": "https://www.siemens.com", "hint": "SIMATIC S7 data logger modules"},
    {"company": "Schneider Electric", "country": "FR", "site": "https://www.se.com", "hint": "EcoStruxure Panel Server, M171"},
    {"company": "WAGO", "country": "DE", "site": "https://www.wago.com", "hint": "PFC200, 750 series"},
    {"company": "Beckhoff", "country": "DE", "site": "https://www.beckhoff.com", "hint": "EK, EL I/O terminals + CX IPC loggers"},
    {"company": "ICP DAS", "country": "TW", "site": "https://www.icpdas.com", "hint": "iLogger, PET-7000, tM-AD"},
    {"company": "CAS DataLoggers / Measurement Computing", "country": "USA", "site": "https://www.mccdaq.com", "hint": "USB-TEMP, USB-2408"},
    {"company": "Dataq Instruments", "country": "USA", "site": "https://www.dataq.com", "hint": "DI-2008, DI-1100"},
    {"company": "Novus Automation", "country": "BR", "site": "https://www.novusautomation.com", "hint": "LogBox, FieldLogger"},
    {"company": "Comet System", "country": "CZ", "site": "https://www.cometsystem.com", "hint": "MS6, U3121M"},
    {"company": "Spectris / Omega / Dewesoft", "country": "SI", "site": "https://dewesoft.com", "hint": "SIRIUS, KRYPTON"},
    {"company": "Eltek / Darca", "country": "UK", "site": "https://www.eltekdataloggers.co.uk", "hint": "GenII, Squirrel"},
    {"company": "Madgetech", "country": "USA", "site": "https://www.madgetech.com", "hint": "OctTemp2000, QuadTemp"},
    {"company": "Ebro (Xylem)", "country": "DE", "site": "https://www.ebro.com", "hint": "EBI 310, EBI 25"},
    {"company": "Sensaphone", "country": "USA", "site": "https://www.sensaphone.com", "hint": "Sentinel, WEB600"},
]

# IoT software platforms (candidates).
SOFTWARE_SEEDS: list[dict[str, str]] = [
    {"name": "ThingsBoard", "website": "https://thingsboard.io", "category": "general_iot"},
    {"name": "Zoho IoT", "website": "https://www.zoho.com/iot", "category": "general_iot"},
    {"name": "Blynk", "website": "https://blynk.io", "category": "general_iot"},
    {"name": "AWS IoT Core", "website": "https://aws.amazon.com/iot-core", "category": "hyperscaler"},
    {"name": "Azure IoT Hub", "website": "https://azure.microsoft.com/en-us/products/iot-hub", "category": "hyperscaler"},
    {"name": "Google Cloud IoT (Partner)", "website": "https://cloud.google.com/solutions/iot", "category": "hyperscaler"},
    {"name": "Losant", "website": "https://www.losant.com", "category": "general_iot"},
    {"name": "Ubidots", "website": "https://ubidots.com", "category": "general_iot"},
    {"name": "Particle", "website": "https://www.particle.io", "category": "general_iot"},
    {"name": "Datacake", "website": "https://datacake.co", "category": "general_iot"},
    {"name": "Cumulocity (Software AG)", "website": "https://www.cumulocity.com", "category": "general_iot"},
    {"name": "MachineMetrics", "website": "https://www.machinemetrics.com", "category": "vertical"},
    {"name": "Seeq", "website": "https://www.seeq.com", "category": "vertical"},
    {"name": "Node-RED", "website": "https://nodered.org", "category": "open_source"},
    {"name": "Grafana + MQTT", "website": "https://grafana.com", "category": "open_source"},
]

INDUSTRIES = [
    "Manufacturing", "Pharmaceuticals", "Cold Storage", "Agriculture",
    "Water Treatment", "Energy and Solar", "Food Processing",
]
