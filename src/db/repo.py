"""Repository helpers: upsert, dedupe, evidence recording."""
from __future__ import annotations

from typing import Any
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.db.models import (
    Company, Product, ProductSpecification, Connectivity, SensorCompatibility,
    Pricing, SoftwarePlatform, SoftwareFeature, Source, EvidenceClaim,
)


def get_or_create_company(s: Session, name: str, **kwargs: Any) -> Company:
    c = s.scalar(select(Company).where(Company.name == name))
    if c:
        for k, v in kwargs.items():
            if v is not None and getattr(c, k, None) in (None, ""):
                setattr(c, k, v)
        return c
    c = Company(name=name, **kwargs)
    s.add(c)
    s.flush()
    return c


def get_or_create_source(s: Session, url: str, kind: str, **kwargs: Any) -> Source:
    src = s.scalar(select(Source).where(Source.url == url))
    if src:
        return src
    src = Source(url=url, kind=kind, **kwargs)
    s.add(src)
    s.flush()
    return src


def upsert_product(s: Session, company: Company, model_number: str, **fields: Any) -> Product:
    p = s.scalar(select(Product).where(Product.company_id == company.id, Product.model_number == model_number))
    if p:
        for k, v in fields.items():
            if v is not None:
                setattr(p, k, v)
        return p
    p = Product(company_id=company.id, model_number=model_number, **fields)
    s.add(p)
    s.flush()
    return p


def set_specs(s: Session, product: Product, **fields: Any) -> ProductSpecification:
    spec = product.specs or ProductSpecification(product_id=product.id)
    for k, v in fields.items():
        if v is not None:
            setattr(spec, k, v)
    if not spec.id:
        s.add(spec)
    s.flush()
    return spec


def set_connectivity(s: Session, product: Product, **fields: Any) -> Connectivity:
    c = product.connectivity or Connectivity(product_id=product.id)
    for k, v in fields.items():
        if v is not None:
            setattr(c, k, v)
    if not c.id:
        s.add(c)
    s.flush()
    return c


def set_sensor_compat(s: Session, product: Product, **fields: Any) -> SensorCompatibility:
    sc = product.sensor_compat or SensorCompatibility(product_id=product.id)
    for k, v in fields.items():
        if v is not None:
            setattr(sc, k, v)
    if not sc.id:
        s.add(sc)
    s.flush()
    return sc


def add_pricing(s: Session, *, product: Product | None = None, platform: SoftwarePlatform | None = None, **fields: Any) -> Pricing:
    p = Pricing(
        product_id=product.id if product else None,
        software_platform_id=platform.id if platform else None,
        **fields,
    )
    s.add(p)
    s.flush()
    return p


def get_or_create_platform(s: Session, name: str, **kwargs: Any) -> SoftwarePlatform:
    pf = s.scalar(select(SoftwarePlatform).where(SoftwarePlatform.name == name))
    if pf:
        for k, v in kwargs.items():
            if v is not None and getattr(pf, k, None) in (None, ""):
                setattr(pf, k, v)
        return pf
    pf = SoftwarePlatform(name=name, **kwargs)
    s.add(pf)
    s.flush()
    return pf


def set_software_features(s: Session, platform: SoftwarePlatform, **fields: Any) -> SoftwareFeature:
    f = platform.features or SoftwareFeature(platform_id=platform.id)
    for k, v in fields.items():
        if v is not None:
            setattr(f, k, v)
    if not f.id:
        s.add(f)
    s.flush()
    return f


def record_evidence(
    s: Session,
    *,
    source: Source,
    target_table: str,
    target_id: int,
    field: str,
    claim_text: str,
    confidence: str,
    notes: str | None = None,
) -> EvidenceClaim:
    ec = EvidenceClaim(
        source_id=source.id,
        target_table=target_table,
        target_id=target_id,
        field=field,
        claim_text=claim_text,
        confidence=confidence,
        notes=notes,
    )
    s.add(ec)
    s.flush()
    return ec
