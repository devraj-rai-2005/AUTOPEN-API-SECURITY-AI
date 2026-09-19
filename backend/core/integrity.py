# backend/core/integrity.py
import hashlib
import json
from typing import Optional


class EvidenceIntegrityEngine:
    """
    Computes cryptographic SHA-256 fingerprint hashes over exploit traces
    to guarantee evidence integrity and prevent duplicate findings.
    """

    @staticmethod
    def generate_finding_fingerprint(endpoint: str, method: str, owasp_category: str) -> str:
        """Unique identifier preventing duplicate reporting of identical flaws."""
        raw = f"{method.upper()}:{endpoint.strip().lower()}:{owasp_category.strip().upper()}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    @staticmethod
    def generate_evidence_hash(
        endpoint: str,
        method: str,
        request_headers: str,
        request_payload: Optional[str],
        response_status: int,
        response_body: str,
    ) -> str:
        """Tamper-evident digest proving exact HTTP proof was recorded."""
        evidence_block = {
            "endpoint": endpoint,
            "method": method.upper(),
            "req_headers": request_headers,
            "req_payload": request_payload or "",
            "resp_status": response_status,
            "resp_body_snippet": response_body[:2000],
        }
        serialized = json.dumps(evidence_block, sort_keys=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()