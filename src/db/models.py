"""SQLAlchemy models for Adamanture market intelligence.

Design notes
- Portable across SQLite (dev) and Postgres (prod). JSON columns use SQLAlchemy's
  generic JSON type which maps to JSONB on Postgres and TEXT-JSON on SQLite.
- Every important fact has a provenance path: Source -> EvidenceClaim -> target row.
- Dedupe key for products: (company_id, model_number). Enforced as unique.
"""

from __future__ import annotations

from datetime import datetime, date
from sqlalchemy import (
    String, Integer, Float, Boolean, Text, Date, DateTime, ForeignKey,
    UniqueConstraint, Index, JSON, func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# ---------- Sources & evidence ----------

class Source(Base):
    __tablename__ = "sources"
    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(String(1024), unique=True, index=True)
    kind: Mapped[str] = mapped_column(String(40))  # manufacturer, datasheet, distributor, review, forum, article, docs
    title: Mapped[str | None] = mapped_column(String(512))
    publisher: Mapped[str | None] = mapped_column(String(256))
    retrieved_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    content_hash: Mapped[str | None] = mapped_column(String(64))
    raw_path: Mapped[str | None] = mapped_column(String(512))  # local path if scraped+saved

    claims: Mapped[list["EvidenceClaim"]] = relationship(back_populates="source")


class EvidenceClaim(Base):
    __tablename__ = "evidence_claims"
    id: Mapped[int] = mapped_column(primary_key=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("sources.id", ondelete="CASCADE"), index=True)
    target_table: Mapped[str] = mapped_column(String(64), index=True)  # e.g. "products", "software_features"
    target_id: Mapped[int] = mapped_column(Integer, index=True)
    field: Mapped[str] = mapped_column(String(64))
    claim_text: Mapped[str] = mapped_column(Text)
    confidence: Mapped[str] = mapped_column(String(16))  # high | medium | low | unavailable
    collected_at: Mapped[date] = mapped_column(Date, server_default=func.current_date())
    notes: Mapped[str | None] = mapped_column(Text)

    source: Mapped[Source] = relationship(back_populates="claims")


# ---------- Companies & hardware products ----------

class Company(Base):
    __tablename__ = "companies"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(256), unique=True, index=True)
    country: Mapped[str | None] = mapped_column(String(80))
    website: Mapped[str | None] = mapped_column(String(512))
    founded_year: Mapped[int | None] = mapped_column(Integer)
    hq_city: Mapped[str | None] = mapped_column(String(120))
    notes: Mapped[str | None] = mapped_column(Text)

    products: Mapped[list["Product"]] = relationship(back_populates="company")


class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(256))
    model_number: Mapped[str] = mapped_column(String(128), index=True)
    category: Mapped[str] = mapped_column(String(64))  # data_logger | daq | gateway | plc_hybrid
    description: Mapped[str | None] = mapped_column(Text)
    product_url: Mapped[str | None] = mapped_column(String(1024))
    datasheet_url: Mapped[str | None] = mapped_column(String(1024))
    first_seen: Mapped[date] = mapped_column(Date, server_default=func.current_date())

    __table_args__ = (UniqueConstraint("company_id", "model_number", name="uq_product_company_model"),)

    company: Mapped[Company] = relationship(back_populates="products")
    specs: Mapped["ProductSpecification"] = relationship(back_populates="product", uselist=False, cascade="all, delete-orphan")
    connectivity: Mapped["Connectivity"] = relationship(back_populates="product", uselist=False, cascade="all, delete-orphan")
    sensor_compat: Mapped["SensorCompatibility"] = relationship(back_populates="product", uselist=False, cascade="all, delete-orphan")
    pricing: Mapped[list["Pricing"]] = relationship(back_populates="product", cascade="all, delete-orphan")


class ProductSpecification(Base):
    __tablename__ = "product_specifications"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), unique=True, index=True)
    total_channels: Mapped[int | None] = mapped_column(Integer)
    analog_input_channels: Mapped[int | None] = mapped_column(Integer)
    digital_input_channels: Mapped[int | None] = mapped_column(Integer)
    analog_output_channels: Mapped[int | None] = mapped_column(Integer)
    digital_output_channels: Mapped[int | None] = mapped_column(Integer)
    supports_4_20ma: Mapped[bool | None] = mapped_column(Boolean)
    supports_0_10v: Mapped[bool | None] = mapped_column(Boolean)
    supports_rtd: Mapped[bool | None] = mapped_column(Boolean)
    supports_thermocouple: Mapped[bool | None] = mapped_column(Boolean)
    terminal_configuration: Mapped[str | None] = mapped_column(String(256))  # e.g. "pluggable screw, 3.5mm"
    channel_isolation: Mapped[str | None] = mapped_column(String(128))  # none | group | per-channel
    resolution_bits: Mapped[int | None] = mapped_column(Integer)
    sample_rate_hz: Mapped[float | None] = mapped_column(Float)
    local_storage_mb: Mapped[float | None] = mapped_column(Float)
    power_supply: Mapped[str | None] = mapped_column(String(128))  # e.g. "10-30 VDC"
    operating_temp_c: Mapped[str | None] = mapped_column(String(64))  # e.g. "-20 to 70"
    enclosure_rating: Mapped[str | None] = mapped_column(String(32))  # IP65, etc.
    dimensions_mm: Mapped[str | None] = mapped_column(String(64))
    weight_g: Mapped[float | None] = mapped_column(Float)
    certifications: Mapped[dict | None] = mapped_column(JSON)  # {"CE": true, "FCC": true, ...}
    extras: Mapped[dict | None] = mapped_column(JSON)

    product: Mapped[Product] = relationship(back_populates="specs")


class Connectivity(Base):
    __tablename__ = "connectivity"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), unique=True, index=True)
    rs485: Mapped[bool | None] = mapped_column(Boolean)
    rs232: Mapped[bool | None] = mapped_column(Boolean)
    modbus_rtu: Mapped[bool | None] = mapped_column(Boolean)
    modbus_tcp: Mapped[bool | None] = mapped_column(Boolean)
    mqtt: Mapped[bool | None] = mapped_column(Boolean)
    http_rest: Mapped[bool | None] = mapped_column(Boolean)
    opc_ua: Mapped[bool | None] = mapped_column(Boolean)
    wifi: Mapped[bool | None] = mapped_column(Boolean)
    ethernet: Mapped[bool | None] = mapped_column(Boolean)
    cellular_4g: Mapped[bool | None] = mapped_column(Boolean)
    lora: Mapped[bool | None] = mapped_column(Boolean)
    bluetooth: Mapped[bool | None] = mapped_column(Boolean)
    usb: Mapped[bool | None] = mapped_column(Boolean)
    cloud_native: Mapped[bool | None] = mapped_column(Boolean)
    supported_clouds: Mapped[dict | None] = mapped_column(JSON)  # {"aws": true, "azure": false, "vendor": true}
    extras: Mapped[dict | None] = mapped_column(JSON)

    product: Mapped[Product] = relationship(back_populates="connectivity")


class SensorCompatibility(Base):
    __tablename__ = "sensor_compatibility"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), unique=True, index=True)
    rtd_types: Mapped[dict | None] = mapped_column(JSON)       # {"PT100": true, "PT1000": true}
    thermocouple_types: Mapped[dict | None] = mapped_column(JSON)  # {"J": true, "K": true, "T": true, ...}
    voltage_ranges: Mapped[dict | None] = mapped_column(JSON)  # {"0-10V": true, "+-5V": true}
    current_ranges: Mapped[dict | None] = mapped_column(JSON)  # {"4-20mA": true}
    pulse_counter: Mapped[bool | None] = mapped_column(Boolean)
    strain_gauge: Mapped[bool | None] = mapped_column(Boolean)
    accepts_smart_sensors: Mapped[bool | None] = mapped_column(Boolean)
    extras: Mapped[dict | None] = mapped_column(JSON)

    product: Mapped[Product] = relationship(back_populates="sensor_compat")


class Pricing(Base):
    __tablename__ = "pricing"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), index=True)
    software_platform_id: Mapped[int | None] = mapped_column(ForeignKey("software_platforms.id", ondelete="CASCADE"), index=True)
    region: Mapped[str | None] = mapped_column(String(32))  # US, EU, IN, Global
    currency: Mapped[str | None] = mapped_column(String(8))
    price: Mapped[float | None] = mapped_column(Float)
    tier_name: Mapped[str | None] = mapped_column(String(128))  # unit | starter | pro | enterprise | per-device/month
    billing_period: Mapped[str | None] = mapped_column(String(32))  # one-time | monthly | yearly
    moq: Mapped[int | None] = mapped_column(Integer)
    source_url: Mapped[str | None] = mapped_column(String(1024))
    notes: Mapped[str | None] = mapped_column(Text)
    collected_at: Mapped[date] = mapped_column(Date, server_default=func.current_date())

    product: Mapped[Product | None] = relationship(back_populates="pricing")
    software_platform: Mapped["SoftwarePlatform | None"] = relationship(back_populates="pricing")


# ---------- Software platforms ----------

class SoftwarePlatform(Base):
    __tablename__ = "software_platforms"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(256), unique=True, index=True)
    vendor: Mapped[str | None] = mapped_column(String(256))
    website: Mapped[str | None] = mapped_column(String(512))
    category: Mapped[str] = mapped_column(String(64))  # hyperscaler | open_source | vertical | general_iot
    hosting: Mapped[str | None] = mapped_column(String(64))  # cloud | on-prem | hybrid
    open_source: Mapped[bool | None] = mapped_column(Boolean)
    description: Mapped[str | None] = mapped_column(Text)

    features: Mapped["SoftwareFeature"] = relationship(back_populates="platform", uselist=False, cascade="all, delete-orphan")
    pricing: Mapped[list[Pricing]] = relationship(back_populates="software_platform", cascade="all, delete-orphan")


class SoftwareFeature(Base):
    __tablename__ = "software_features"
    id: Mapped[int] = mapped_column(primary_key=True)
    platform_id: Mapped[int] = mapped_column(ForeignKey("software_platforms.id", ondelete="CASCADE"), unique=True, index=True)
    device_management: Mapped[bool | None] = mapped_column(Boolean)
    real_time_monitoring: Mapped[bool | None] = mapped_column(Boolean)
    dashboards: Mapped[bool | None] = mapped_column(Boolean)
    cloud_storage: Mapped[bool | None] = mapped_column(Boolean)
    data_visualization: Mapped[bool | None] = mapped_column(Boolean)
    alerts: Mapped[bool | None] = mapped_column(Boolean)
    automation_rules: Mapped[bool | None] = mapped_column(Boolean)
    analytics: Mapped[bool | None] = mapped_column(Boolean)
    rest_api: Mapped[bool | None] = mapped_column(Boolean)
    mqtt: Mapped[bool | None] = mapped_column(Boolean)
    modbus: Mapped[bool | None] = mapped_column(Boolean)
    ota_updates: Mapped[bool | None] = mapped_column(Boolean)
    multi_tenant: Mapped[bool | None] = mapped_column(Boolean)
    white_label: Mapped[bool | None] = mapped_column(Boolean)
    integrations: Mapped[dict | None] = mapped_column(JSON)  # {"zapier": true, "slack": true, ...}
    extras: Mapped[dict | None] = mapped_column(JSON)

    platform: Mapped[SoftwarePlatform] = relationship(back_populates="features")


# ---------- Market & customer ----------

class Industry(Base):
    __tablename__ = "industries"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    description: Mapped[str | None] = mapped_column(Text)

    segments: Mapped[list["CustomerSegment"]] = relationship(back_populates="industry")


class CustomerSegment(Base):
    __tablename__ = "customer_segments"
    id: Mapped[int] = mapped_column(primary_key=True)
    industry_id: Mapped[int] = mapped_column(ForeignKey("industries.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(128))
    size_descriptor: Mapped[str | None] = mapped_column(String(64))  # SMB | mid | enterprise
    typical_budget_usd: Mapped[str | None] = mapped_column(String(64))  # e.g. "500-5000"
    key_pain_points: Mapped[str | None] = mapped_column(Text)
    buying_cycle: Mapped[str | None] = mapped_column(String(64))
    notes: Mapped[str | None] = mapped_column(Text)

    industry: Mapped[Industry] = relationship(back_populates="segments")
    interviews: Mapped[list["CustomerInterview"]] = relationship(back_populates="segment")


class CustomerInterview(Base):
    __tablename__ = "customer_interviews"
    id: Mapped[int] = mapped_column(primary_key=True)
    segment_id: Mapped[int | None] = mapped_column(ForeignKey("customer_segments.id", ondelete="SET NULL"), index=True)
    respondent_role: Mapped[str | None] = mapped_column(String(128))
    company_type: Mapped[str | None] = mapped_column(String(128))
    region: Mapped[str | None] = mapped_column(String(64))
    interview_type: Mapped[str] = mapped_column(String(32))  # primary | secondary | forum_review | case_study
    date_collected: Mapped[date] = mapped_column(Date, server_default=func.current_date())
    pain_points: Mapped[str | None] = mapped_column(Text)
    current_solution: Mapped[str | None] = mapped_column(String(256))
    willingness_to_pay_usd: Mapped[str | None] = mapped_column(String(64))
    verbatim: Mapped[str | None] = mapped_column(Text)
    source_url: Mapped[str | None] = mapped_column(String(1024))

    segment: Mapped[CustomerSegment | None] = relationship(back_populates="interviews")


class MarketGap(Base):
    __tablename__ = "market_gaps"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(256))
    category: Mapped[str] = mapped_column(String(64))  # hardware | software | pricing | integration | install | support
    description: Mapped[str] = mapped_column(Text)
    affected_segments: Mapped[dict | None] = mapped_column(JSON)
    evidence_strength: Mapped[str] = mapped_column(String(16))  # strong | moderate | weak
    adamanture_opportunity: Mapped[str | None] = mapped_column(Text)
    priority: Mapped[int | None] = mapped_column(Integer)  # 1=high
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ResearchRun(Base):
    __tablename__ = "research_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)
    target: Mapped[str] = mapped_column(String(32))  # hardware | software | market | customer
    query: Mapped[str | None] = mapped_column(Text)
    tool: Mapped[str | None] = mapped_column(String(64))  # firecrawl_search, firecrawl_scrape, etc.
    status: Mapped[str] = mapped_column(String(16), default="running")
    discovered: Mapped[int] = mapped_column(Integer, default=0)
    extracted: Mapped[int] = mapped_column(Integer, default=0)
    persisted: Mapped[int] = mapped_column(Integer, default=0)
    errors: Mapped[int] = mapped_column(Integer, default=0)
    summary: Mapped[str | None] = mapped_column(Text)
    notes: Mapped[dict | None] = mapped_column(JSON)


Index("ix_evidence_target", EvidenceClaim.target_table, EvidenceClaim.target_id)
