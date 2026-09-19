# test_final_production_e2e.py
import asyncio
import httpx
import websockets
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"
WS_URL = "ws://127.0.0.1:8000/api/v1/ws"
API_KEY = "dev-secret-key"

async def main():
    print("=" * 60)
    print("RUNNING FINAL PRODUCTION END-TO-END SYSTEM TEST")
    print("=" * 60)

    async with httpx.AsyncClient(timeout=60.0) as client:
        # 1. Verify Authentication Rejection
        print("\n1. Testing Auth Gate (Expecting 401 on unauthenticated request)...")
        unauth_res = await client.post(f"{BASE_URL}/scans", json={
            "target_url": "http://127.0.0.1:8080",
            "spec_source": "http://127.0.0.1:8080/openapi.json",
        })
        assert unauth_res.status_code == 401, f"Expected 401, got {unauth_res.status_code}"
        print("PASSED: Unauthenticated request rejected.")

        # 2. Launch Authorized Scan
        print("\n2. Launching Authenticated Security Assessment...")
        headers = {"X-API-Key": API_KEY}
        scan_payload = {
            "target_url": "http://127.0.0.1:8080",
            "spec_source": "http://127.0.0.1:8080/openapi.json",
            "auth_headers": {"Authorization": "Bearer victim_token_1"}
        }
        res = await client.post(f"{BASE_URL}/scans", json=scan_payload, headers=headers)
        assert res.status_code == 202, f"Scan launch failed: {res.text}"
        scan_id = res.json()["id"]
        print(f"PASSED: Scan created with ID: {scan_id}")

        # 3. Test Protected WebSocket Stream
        print("\n3. Subscribing to Protected WebSocket Telemetry Channel...")
        ws_endpoint = f"{WS_URL}/scans/{scan_id}?token={API_KEY}"
        async with websockets.connect(ws_endpoint) as ws:
            print("Connected to WebSocket feed. Awaiting agent activity...")
            for _ in range(3):
                msg = await asyncio.wait_for(ws.recv(), timeout=15.0)
                event = json.loads(msg)
                print(f"  -> Agent Event: [{event.get('agent_name')}] {event.get('message')}")

        # 4. Wait for scan completion and verify Deduplication & Evidence Hash
        print("\n4. Polling Scan Completion and Integrity Verification...")
        for _ in range(25):
            await asyncio.sleep(3)
            status_res = await client.get(f"{BASE_URL}/scans/{scan_id}", headers=headers)
            print(f"STATUS CODE: {status_res.status_code}")
            print(f"STATUS BODY: {status_res.text}")    
            scan_data = status_res.json()
            status = scan_data["status"]
            print(f"Current Status: {status}")
            if status in ["COMPLETED", "FAILED"]:
                break

        findings_res = await client.get(f"{BASE_URL}/scans/{scan_id}/findings", headers=headers)
        findings = findings_res.json()
        print(f"\nFinal Findings Confirmed: {len(findings)}")
        for f in findings:
            print(f"\n[+] Flaw: {f['title']}")
            print(f"    Category: {f['owasp_category']}")
            print(f"    Calculated CVSS: {f['cvss_score']} ({f['severity']})")
            print(f"    Evidence Hash: {f.get('evidence_hash')}")
            print(f"    Fingerprint: {f.get('fingerprint')}")
            assert f.get("evidence_hash"), "Missing evidence integrity hash!"
            assert f.get("fingerprint"), "Missing deduplication fingerprint!"

        # 5. Test Cancellation Endpoint
        print("\n5. Testing Cooperative Cancellation Pipeline...")
        cancel_launch = await client.post(f"{BASE_URL}/scans", json=scan_payload, headers=headers)
        second_scan_id = cancel_launch.json()["id"]
        cancel_res = await client.post(f"{BASE_URL}/scans/{second_scan_id}/cancel", headers=headers)
        assert cancel_res.status_code == 200
        print(f"PASSED: Scan {second_scan_id} cancellation acknowledged.")

    print("\n" + "=" * 60)
    print("PRODUCTION AUDIT VERIFICATION: ALL 5 CHECKS PASSED.")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())