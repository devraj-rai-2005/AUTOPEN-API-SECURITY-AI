# backend/database/models.py
import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    Enum,
)
from sqlalchemy.orm import relationship
import enum
from backend.database.session import Base


class ScanStatus(str, enum.Enum):
    PENDING = "PENDING"
    RECON = "RECON"
    RUNNING = "RUNNING"
    TRIAGING = "TRIAGING"
    CANCELLING = "CANCELLING"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class SeverityLevel(str, enum.Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"


class Scan(Base):
    __tablename__ = "scans"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    target_url = Column(String(255), nullable=False)
    spec_source = Column(Text, nullable=False)  # Raw OpenAPI JSON/YAML content or URL
    status = Column(Enum(ScanStatus), default=ScanStatus.PENDING, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    summary = Column(Text, nullable=True)

    # Relationships
    findings = relationship("Finding", back_populates="scan", cascade="all, delete-orphan")
    traces = relationship("HTTPTrace", back_populates="scan", cascade="all, delete-orphan")


class Finding(Base):
    __tablename__ = "findings"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id = Column(String(36), ForeignKey("scans.id"), nullable=False, index=True)
    
    endpoint = Column(String(255), nullable=False)
    http_method = Column(String(10), nullable=False)
    owasp_category = Column(String(100), nullable=False)  # e.g., API1:2023 BOLA
    severity = Column(Enum(SeverityLevel), nullable=False)
    cvss_score = Column(Float, nullable=False, default=0.0)
    cvss_vector = Column(String(100), nullable=True)
    
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    reproduction_curl = Column(Text, nullable=False)
    remediation_advice = Column(Text, nullable=False)
    remediation_code = Column(Text, nullable=True)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    scan = relationship("Scan", back_populates="findings")
    trace = relationship("HTTPTrace", back_populates="finding", uselist=False)
    fingerprint = Column(String(64), nullable=False, index=True)
    evidence_hash = Column(String(64), nullable=False)


class HTTPTrace(Base):
    __tablename__ = "http_traces"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id = Column(String(36), ForeignKey("scans.id"), nullable=False, index=True)
    finding_id = Column(String(36), ForeignKey("findings.id"), nullable=True)
    
    endpoint = Column(String(255), nullable=False)
    method = Column(String(10), nullable=False)
    request_headers = Column(Text, nullable=False)  # JSON string
    request_payload = Column(Text, nullable=True)
    
    response_status = Column(Integer, nullable=False)
    response_headers = Column(Text, nullable=False)  # JSON string
    response_body = Column(Text, nullable=True)
    latency_ms = Column(Float, nullable=False)
    
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    scan = relationship("Scan", back_populates="traces")
    finding = relationship("Finding", back_populates="trace")