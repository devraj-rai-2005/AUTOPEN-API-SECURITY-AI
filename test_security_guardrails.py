# test_security_guardrails.py
from backend.core.security import validate_target_url

print("1. Testing blocked cloud metadata SSRF payload (169.254.169.254)...")
try:
    validate_target_url("http://169.254.169.254/latest/meta-data")
    print("FAILED: Metadata URL was not blocked.")
except (PermissionError, ValueError) as e:
    print(f"PASSED: Blocked SSRF attempt -> {e}")

print("\n2. Testing unapproved external domain (https://google.com)...")
try:
    validate_target_url("https://google.com")
    print("FAILED: Out-of-scope domain was not blocked.")
except PermissionError as e:
    print(f"PASSED: Blocked unapproved host -> {e}")