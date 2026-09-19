// frontend/src/lib/api.ts
import { Finding, Scan, ScanCreatePayload } from "@/types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1";

const API_KEY =
  process.env.NEXT_PUBLIC_SYSTEM_API_KEY || "dev-secret-key";

const authHeaders = (): Record<string, string> => ({
  "X-API-Key": API_KEY,
});

export async function createScan(
  payload: ScanCreatePayload
): Promise<{ id: string; status: string }> {
  const res = await fetch(`${API_BASE}/scans`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...authHeaders(),
    },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(
      errorData.detail || `Failed to initiate scan (Status ${res.status})`
    );
  }

  return res.json();
}

export async function getScan(scanId: string): Promise<Scan> {
  const res = await fetch(`${API_BASE}/scans/${scanId}`, {
    headers: authHeaders(),
    cache: "no-store",
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(
      errorData.detail || `Failed to fetch scan details (Status ${res.status})`
    );
  }

  return res.json();
}

export async function getScanFindings(scanId: string): Promise<Finding[]> {
  const res = await fetch(`${API_BASE}/scans/${scanId}/findings`, {
    headers: authHeaders(),
    cache: "no-store",
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(
      errorData.detail || `Failed to fetch scan findings (Status ${res.status})`
    );
  }

  return res.json();
}

export async function listScans(): Promise<Scan[]> {
  const res = await fetch(`${API_BASE}/scans`, {
    headers: authHeaders(),
    cache: "no-store",
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(
      errorData.detail || `Failed to fetch scans list (Status ${res.status})`
    );
  }

  return res.json();
}

