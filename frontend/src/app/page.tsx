// frontend/src/app/page.tsx
"use client";

import { useState } from "react";
import { ScanLauncher } from "@/components/ScanLauncher";
import { AgentActivityFeed } from "@/components/AgentActivityFeed";
import { VulnerabilityMatrix } from "@/components/VulnerabilityMatrix";
import { ExploitDrawer } from "@/components/ExploitDrawer";
import { useScanStream } from "@/hooks/useScanStream";
import { getScanFindings } from "@/lib/api";
import { Finding } from "@/types";
import { ShieldAlert } from "lucide-react";

export default function SecurityConsole() {
  const [activeScanId, setActiveScanId] = useState<string | null>(null);
  const [findings, setFindings] = useState<Finding[]>([]);
  const [selectedFinding, setSelectedFinding] = useState<Finding | null>(null);
  const [isScanning, setIsScanning] = useState(false);

  const fetchFindings = async (scanId: string) => {
    try {
      const res = await getScanFindings(scanId);
      setFindings(res);
    } catch (err) {
      console.error("Failed to load findings", err);
    }
  };

  const { events, isConnected } = useScanStream(activeScanId, {
    onScanCompleted: () => {
      setIsScanning(false);
      if (activeScanId) fetchFindings(activeScanId);
    },
  });

  const handleScanStarted = (scanId: string) => {
    setActiveScanId(scanId);
    setIsScanning(true);
    setFindings([]);
  };

  return (
    <main className="min-h-screen bg-zinc-950 text-zinc-100 p-6 md:p-10 font-sans">
      <header className="max-w-7xl mx-auto flex items-center justify-between pb-8 border-b border-zinc-800/80 mb-8">
        <div className="flex items-center gap-3">
          <div className="p-2.5 bg-red-600/10 border border-red-500/20 rounded-xl text-red-500">
            <ShieldAlert className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight text-white">AUTOPEN-AI</h1>
            <p className="text-xs text-zinc-400">Autonomous Red-Team & API Vulnerability Bot (AutoGen + Groq + Gemini)</p>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto space-y-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-4">
            <ScanLauncher onScanStarted={handleScanStarted} isScanning={isScanning} />
          </div>
          <div className="lg:col-span-8">
            <AgentActivityFeed events={events} isConnected={isConnected} />
          </div>
        </div>

        <VulnerabilityMatrix
          findings={findings}
          onSelectFinding={(f) => setSelectedFinding(f)}
        />
      </div>

      <ExploitDrawer
        finding={selectedFinding}
        onClose={() => setSelectedFinding(null)}
      />
    </main>
  );
}