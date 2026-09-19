// frontend/src/components/AgentActivityFeed.tsx
"use client";

import React, { useEffect, useRef } from "react";
import { Terminal, Shield, Crosshair, CheckCircle2, AlertTriangle } from "lucide-react";
import { AgentTelemetryEvent } from "@/types";

interface AgentActivityFeedProps {
  events: AgentTelemetryEvent[];
  isConnected: boolean;
}

export const AgentActivityFeed: React.FC<AgentActivityFeedProps> = ({ events, isConnected }) => {
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [events]);

  const getAgentBadge = (agentName: string) => {
    switch (agentName.toLowerCase()) {
      case "reconagent":
        return { label: "Recon", bg: "bg-blue-500/10 text-blue-400 border-blue-500/30", icon: Shield };
      case "exploitagent":
        return { label: "Exploit", bg: "bg-purple-500/10 text-purple-400 border-purple-500/30", icon: Crosshair };
      case "criticagent":
        return { label: "Critic", bg: "bg-amber-500/10 text-amber-400 border-amber-500/30", icon: AlertTriangle };
      case "remediationagent":
        return { label: "Patch", bg: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30", icon: CheckCircle2 };
      default:
        return { label: "System", bg: "bg-zinc-500/10 text-zinc-400 border-zinc-500/30", icon: Terminal };
    }
  };

  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-6 shadow-xl flex flex-col h-[520px]">
      <div className="flex items-center justify-between pb-4 border-b border-zinc-800 mb-3">
        <div className="flex items-center gap-2">
          <Terminal className="w-5 h-5 text-zinc-400" />
          <h2 className="text-sm font-semibold uppercase tracking-wider text-zinc-200">Live Red-Team Telemetry</h2>
        </div>
        <div className="flex items-center gap-2">
          <div className={`w-2 h-2 rounded-full ${isConnected ? "bg-emerald-400 animate-pulse" : "bg-zinc-600"}`} />
          <span className="text-xs text-zinc-400">{isConnected ? "Stream Live" : "Standby"}</span>
        </div>
      </div>

      <div ref={scrollRef} className="flex-1 overflow-y-auto space-y-2.5 font-mono text-xs pr-2">
        {events.length === 0 ? (
          <div className="h-full flex items-center justify-center text-zinc-600">
            Awaiting target engagement. Telemetry will stream as agents debate attack surface.
          </div>
        ) : (
          events.map((evt, idx) => {
            const badge = getAgentBadge(evt.agent_name);
            const Icon = badge.icon;
            return (
              <div key={idx} className="p-2.5 rounded-lg bg-zinc-950/70 border border-zinc-800/80">
                <div className="flex items-center justify-between mb-1.5">
                  <div className="flex items-center gap-2">
                    <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded border text-[10px] font-semibold ${badge.bg}`}>
                      <Icon className="w-3 h-3" />
                      {badge.label}
                    </span>
                    {evt.endpoint && (
                      <span className="text-zinc-400 font-sans text-[11px] font-medium">
                        {evt.endpoint}
                      </span>
                    )}
                  </div>
                  <span className="text-zinc-500 text-[10px]">
                    {new Date(evt.timestamp).toLocaleTimeString()}
                  </span>
                </div>
                <p className="text-zinc-300 font-sans text-xs leading-relaxed">{evt.message}</p>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
};