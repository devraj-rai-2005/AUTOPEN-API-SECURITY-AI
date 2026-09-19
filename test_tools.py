# test_tools.py
import asyncio
from backend.tools.spec_parser import OpenAPISpecParser
from backend.tools.http_runner import SandboxedHTTPRunner

SAMPLE_SPEC = """
openapi: 3.0.0
info:
  title: Test Service
  version: 1.0.0
paths:
  /users/{id}:
    get:
      summary: Retrieve user profile
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: integer
      responses:
        '200':
          description: OK
"""

async def main():
    print("1. Testing OpenAPI Parser...")
    spec_dict = await OpenAPISpecParser.load_spec(SAMPLE_SPEC)
    endpoints = OpenAPISpecParser.extract_endpoints(spec_dict)
    assert len(endpoints) == 1
    assert endpoints[0].path == "/users/{id}"
    print(f"Parser OK: Extracted {endpoints[0].method} {endpoints[0].path}")

    print("2. Testing Scope Enforcer (Expecting PermissionError for unauthorized host)...")
    runner = SandboxedHTTPRunner()
    try:
        await runner.execute_request("https://malicious-external-target.com", "/test", "GET")
        print("FAILED: Scope enforcer did not catch out-of-scope domain.")
    except PermissionError as e:
        print(f"Scope Enforcer OK: Successfully blocked request -> {e}")

if __name__ == "__main__":
    asyncio.run(main())