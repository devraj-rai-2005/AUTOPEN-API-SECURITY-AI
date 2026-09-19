# test_e2e_scan.py
import asyncio
import httpx

async def trigger_test_scan():
    async with httpx.AsyncClient(timeout=120.0) as client:
        print("1. Submitting scan request to FastAPI backend...")
        payload = {
            "target_url": "http://127.0.0.1:8080",
            "spec_source": "http://127.0.0.1:8080/openapi.json",
            "auth_headers": {"Authorization": "Bearer standard_user_token"}
        }
        res = await client.post("http://127.0.0.1:8000/api/v1/scans", json=payload)
        assert res.status_code == 202, f"Failed to initiate scan: {res.text}"
        scan_id = res.json()["id"]
        print(f"Scan accepted! Scan ID: {scan_id}")

        print("\n2. Polling scan status while agents debate and execute...")
        for _ in range(30):
            await asyncio.sleep(4)
            check_res = await client.get(f"http://127.0.0.1:8000/api/v1/scans/{scan_id}")
            data = check_res.json()
            status = data["status"]
            print(f"Current Status: {status}")
            if status in ["COMPLETED", "FAILED"]:
                print(f"\nScan finished with status: {status}")
                print(f"Summary: {data.get('summary')}")
                print(f"\nTotal Findings Confirmed: {len(data.get('findings', []))}")
                for f in data.get("findings", []):
                    print(f"\n[!] VULNERABILITY: {f['title']}")
                    print(f"    Severity: {f['severity']} | CVSS: {f['cvss_score']}")
                    print(f"    Category: {f['owasp_category']}")
                    print(f"    Endpoint: {f['http_method']} {f['endpoint']}")
                    print(f"    Curl Repro: {f['reproduction_curl']}")
                    print(f"    Fix: {f['remediation_advice']}")
                break

if __name__ == "__main__":
    asyncio.run(trigger_test_scan())