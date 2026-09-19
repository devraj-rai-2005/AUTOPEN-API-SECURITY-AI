# backend/schemas/scan.py
from typing import Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from backend.database.models import ScanStatus, SeverityLevel


class ScanCreateRequest(BaseModel):
    target_url: str = Field(..., example="http://localhost:8080")
    spec_source: str = Field(..., description="Raw JSON/YAML string or URL to OpenAPI spec")
    auth_headers: Optional[Dict[str, str]] = Field(
        default_factory=dict,
        example={"Authorization": "Bearer sample_token_user_1"}
    )


class FindingResponse(BaseModel):
    id: str
    endpoint: str
    http_method: str
    owasp_category: str
    severity: SeverityLevel
    cvss_score: float
    cvss_vector: Optional[str]
    title: str
    description: str
    reproduction_curl: str
    remediation_advice: str
    remediation_code: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ScanCreatedResponse(BaseModel):
    id: str
    target_url: str
    status: ScanStatus
    created_at: datetime

    class Config:
        from_attributes = True


class ScanResponse(BaseModel):
    id: str
    target_url: str
    status: ScanStatus
    created_at: datetime
    completed_at: Optional[datetime]
    summary: Optional[str]
    findings: List[FindingResponse] = []

    class Config:
        from_attributes = True