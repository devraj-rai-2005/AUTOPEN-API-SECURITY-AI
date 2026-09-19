"use client";

import { useEffect, useRef, useState, useCallback } from "react";
import { AgentTelemetryEvent } from "@/types";

const WS_BASE =
  process.env.NEXT_PUBLIC_WS_BASE_URL ||
  "ws://localhost:8000/api/v1/ws";

interface UseScanStreamOptions {
  onScanCompleted?: () => void;
}

export function useScanStream(
  scanId: string | null,
  options?: UseScanStreamOptions
) {
  const [events, setEvents] = useState<AgentTelemetryEvent[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  const onScanCompletedRef = useRef(options?.onScanCompleted);

  useEffect(() => {
    onScanCompletedRef.current = options?.onScanCompleted;
  }, [options?.onScanCompleted]);

  const clearEvents = useCallback(() => {
    setEvents([]);
  }, []);

  useEffect(() => {
    if (!scanId) {
      setIsConnected(false);
      return;
    }

    // Attach development/system auth token query param to pass backend security checks
    const devToken = process.env.NEXT_PUBLIC_SYSTEM_API_KEY || "dev-secret-key";
    const socketUrl = `${WS_BASE}/scans/${scanId}?token=${encodeURIComponent(devToken)}`;
    const ws = new WebSocket(socketUrl);

    wsRef.current = ws;

    ws.onopen = () => {
      setIsConnected(true);
      setError(null);
    };

    ws.onmessage = (event) => {
      try {
        const parsed: AgentTelemetryEvent = JSON.parse(event.data);

        setEvents((prev) => [...prev, parsed]);

        if (
          parsed.event_type === "COMPLETED" &&
          onScanCompletedRef.current
        ) {
          onScanCompletedRef.current();
        }
      } catch (err) {
        console.error(
          "Failed to parse incoming WebSocket message:",
          err
        );
      }
    };

    ws.onerror = (evt) => {
      console.error("WebSocket transport error:", evt);
      setError("WebSocket connection failed or was interrupted.");
    };

    ws.onclose = () => {
      setIsConnected(false);
    };

    return () => {
      if (
        ws.readyState === WebSocket.OPEN ||
        ws.readyState === WebSocket.CONNECTING
      ) {
        ws.close();
      }

      if (wsRef.current === ws) {
        wsRef.current = null;
      }
    };
  }, [scanId]);

  return {
    events,
    isConnected,
    error,
    clearEvents,
  };
}