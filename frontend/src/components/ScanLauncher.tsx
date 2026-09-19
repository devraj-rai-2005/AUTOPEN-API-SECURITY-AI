// frontend/src/components/ScanLauncher.tsx
"use client";

import React, { useState } from "react";
import { Play, ShieldAlert, Terminal } from "lucide-react";
import { createScan } from "@/lib/api";

interface ScanLauncherProps {
  onScanStarted: (scanId: string) => void;
  isScanning: boolean;
}

export const ScanLauncher: React.FC<ScanLauncherProps> = ({ onScanStarted, isScanning }) => {
  const [targetUrl, setTargetUrl] = useState("http://127.0.0.1:8080");
  const [specSource, setSpecSource] = useState("http://127.0.0.1:8080/openapi.json");
  const [authHeader, setAuthHeader] = useState("Bearer standard_user_token");
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setErr(null);

    try {
      const headers: Record<string, string> = {};
      if (authHeader.trim()) {
        headers["Authorization"] = authHeader.trim();
      }

      const res = await createScan({
        target_url: targetUrl.trim(),
        spec_source: specSource.trim(),
        auth_headers: headers,
      });

      onScanStarted(res.id);
    } catch (error: any) {
      setErr(error.message || "Failed to trigger scan");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-6 shadow-xl">
      <div className="flex items-center gap-3 mb-4">
        <div className="p-2 bg-red-500/10 border border-red-500/20 rounded-lg text-red-400">
          <ShieldAlert className="w-5 h-5" />
        </div>
        <div>
          <h2 className="text-lg font-semibold text-zinc-100">Launch Autonomous Red Team</h2>
          <p className="text-xs text-zinc-400">Target staging endpoints within authorized whitelist boundaries.</p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-xs font-medium text-zinc-300 mb-1">Target Base URL</label>
          <input
            type="text"
            value={targetUrl}
            onChange={(e) => setTargetUrl(e.target.value)}
            disabled={isScanning || loading}
            placeholder="http://127.0.0.1:8080"
            className="w-full bg-zinc-950 border border-zinc-800 rounded-lg px-3 py-2 text-sm text-zinc-200 focus:outline-none focus:border-red-500/50"
            required
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-zinc-300 mb-1">OpenAPI / Swagger Spec Source</label>
          <input
            type="text"
            value={specSource}
            onChange={(e) => setSpecSource(e.target.value)}
            disabled={isScanning || loading}
            placeholder="http://127.0.0.1:8080/openapi.json"
            className="w-full bg-zinc-950 border border-zinc-800 rounded-lg px-3 py-2 text-sm text-zinc-200 focus:outline-none focus:border-red-500/50"
            required
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-zinc-300 mb-1">Authorization Context (Optional)</label>
          <input
            type="text"
            value={authHeader}
            onChange={(e) => setAuthHeader(e.target.value)}
            disabled={isScanning || loading}
            placeholder="Bearer token"
            className="w-full bg-zinc-950 border border-zinc-800 rounded-lg px-3 py-2 text-sm text-zinc-200 focus:outline-none focus:border-red-500/50"
          />
        </div>

        {err && <div className="text-xs text-red-400 bg-red-950/40 border border-red-800/50 p-3 rounded-lg">{err}</div>}

        <button
          type="submit"
          disabled={isScanning || loading}
          className="w-full mt-2 flex items-center justify-center gap-2 bg-red-600 hover:bg-red-500 disabled:opacity-50 text-white font-medium py-2.5 px-4 rounded-lg text-sm transition-all"
        >
          {loading || isScanning ? (
            <>
              <div className="w-4 h-4 border-2 border-white/20 border-t-white rounded-full animate-spin" />
              <span>Agents Debating & Auditing...</span>
            </>
          ) : (
            <>
              <Play className="w-4 h-4 fill-current" />
              <span>Execute Pen-Test Loop</span>
            </>
          )}
        </button>
      </form>
    </div>
  );
};