# test_hardening_stage1.py
from backend.core.cvss_engine import DeterministicCVSSEngine
from backend.core.redaction import RedactionEngine
from backend.core.taxonomy import TaxonomyEnforcer

print("1. Testing Deterministic CVSS Calculation...")
# A low-impact vector where an LLM might hallucinate a 9.0
vector = "CVSS:3.1/AV:N/AC:H/PR:H/UI:R/S:U/C:L/I:N/A:N"
score, clean_vector, severity = DeterministicCVSSEngine.calculate_score(vector)
print(f"Calculated Score: {score} | Severity: {severity} | Clean: {clean_vector}")
assert score < 5.0, f"Expected low score, got {score}"

print("\n2. Testing Credential Redaction...")
headers = {
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
    "X-Api-Key": "secret_live_key_999888777",
    "Content-Type": "application/json"
}
sanitized = RedactionEngine.redact_headers(headers)
assert sanitized["Authorization"] == "[REDACTED_SECRET]"
assert sanitized["X-Api-Key"] == "[REDACTED_SECRET]"
assert sanitized["Content-Type"] == "application/json"
print("Redaction OK:", sanitized)

print("\n3. Testing Classification Enforcer (Preventing API1/API2 confusion)...")
# Agent claims BOLA, but hypothesis proves it stripped the token
corrected = TaxonomyEnforcer.enforce_classification(
    reported_category="API1:2023 - BOLA",
    path="/api/v1/orders/100",
    method="GET",
    had_auth_header=False,
    hypothesis="Testing endpoint without token to verify if public access is allowed."
)
print("Taxonomy Correction:", corrected)
assert "API2:2023 - Broken Authentication" in corrected

print("\nHardening Stage 1 PASSED.")