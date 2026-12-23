# Batch ingest schema

The research pipeline accepts JSON batches written to `data/raw/*.json` and
ingested via `python -m src.pipeline.run ingest --run <id> --file <path>`.

## Hardware batch

```jsonc
{
  "kind": "hardware",
  "items": [
    {
      "company": "Graphtec",
      "country": "JP",
      "company_website": "https://www.graphteccorp.com",
      "name": "midi LOGGER GL840",
      "model_number": "GL840",
      "category": "data_logger",
      "description": "Standalone multi-channel logger with pluggable terminal modules.",
      "product_url": "https://www.graphteccorp.com/.../gl840.html",
      "datasheet_url": "https://.../GL840_datasheet.pdf",

      "total_channels": 20,
      "analog_input_channels": 20,
      "supports_4_20ma": true,
      "supports_0_10v": true,
      "supports_rtd": true,
      "supports_thermocouple": true,
      "terminal_configuration": "screw-terminal plug-in modules B-564 etc.",
      "channel_isolation": "per-channel",
      "resolution_bits": 16,
      "sample_rate_hz": 10,
      "local_storage_mb": 32768,
      "power_supply": "100-240 VAC / 8.5-24 VDC",
      "operating_temp_c": "0 to 45",

      "rs485": false,
      "modbus_tcp": false,
      "mqtt": false,
      "wifi": true,
      "ethernet": true,
      "usb": true,
      "cloud_native": false,

      "rtd_types": {"Pt100": true, "Pt1000": true},
      "thermocouple_types": {"K": true, "J": true, "T": true, "R": true, "E": true, "B": true, "N": true, "S": true},
      "voltage_ranges": {"20mV": true, "50mV": true, "100V": true},
      "current_ranges": {"4-20mA": true},

      "pricing": [
        {"region": "US", "currency": "USD", "price": 2995, "tier_name": "unit", "billing_period": "one-time", "source_url": "https://..."}
      ],

      "sources": [
        {"url": "https://www.graphteccorp.com/.../gl840.html", "kind": "manufacturer", "title": "GL840 product page"},
        {"url": "https://.../GL840_datasheet.pdf", "kind": "datasheet"}
      ],
      "_evidence": {
        "total_channels": {"source_url": "https://.../GL840_datasheet.pdf", "confidence": "high", "claim": "Standard 20-ch input (expandable to 200)"},
        "supports_4_20ma": {"source_url": "https://.../GL840_datasheet.pdf", "confidence": "high", "claim": "Current range 4-20mA via B-564"}
      }
    }
  ]
}
```

## Software batch

```jsonc
{
  "kind": "software",
  "items": [
    {
      "name": "ThingsBoard",
      "vendor": "ThingsBoard, Inc.",
      "website": "https://thingsboard.io",
      "category": "general_iot",
      "hosting": "cloud",
      "open_source": true,
      "device_management": true,
      "real_time_monitoring": true,
      "dashboards": true,
      "mqtt": true,
      "modbus": true,
      "rest_api": true,
      "pricing": [
        {"tier_name": "Community (self-hosted)", "price": 0, "currency": "USD", "billing_period": "one-time"},
        {"tier_name": "PE Prototype Cloud", "price": 10, "currency": "USD", "billing_period": "monthly"}
      ],
      "sources": [{"url": "https://thingsboard.io/pricing/", "kind": "manufacturer"}]
    }
  ]
}
```

## Rules
- `sources[]` is required. Every item must cite at least one URL.
- `_evidence` entries tag spec-level provenance. Fields without an entry are stored but inherit the first source at `confidence: 'low'` unless overridden.
- Dedupe keys: hardware = `(company, model_number)`; software = `name`.
- Missing specs = omit the key. Never fabricate; the value stays `NULL` and the dashboard shows "unavailable".
