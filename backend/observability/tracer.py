# backend/observability/tracer.py
import time
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from backend.core.logging import logger


class AgentSpan(BaseModel):
    span_id: str
    scan_id: str
    agent_name: str
    endpoint: Optional[str] = None
    action: str
    duration_ms: float
    token_count_estimated: int = 0
    status: str = "SUCCESS"  # SUCCESS | ERROR


class ScanMetricsTracker:
    """Tracks token budgets, agent execution latencies, and operation status."""

    def __init__(self, scan_id: str):
        self.scan_id = scan_id
        self.spans: List[AgentSpan] = []
        self.total_tokens: int = 0

    def start_span(self, agent_name: str, action: str, endpoint: Optional[str] = None):
        return _SpanContext(self, agent_name, action, endpoint)

    def record_span(self, span: AgentSpan):
        self.spans.append(span)
        self.total_tokens += span.token_count_estimated
        logger.info(
            f"Span completed: [{span.agent_name}] {span.action} on {span.endpoint} "
            f"in {span.duration_ms}ms (~{span.token_count_estimated} tokens)"
        )

    def get_summary(self) -> Dict:
        agent_latencies = {}
        for s in self.spans:
            agent_latencies[s.agent_name] = agent_latencies.get(s.agent_name, 0.0) + s.duration_ms

        return {
            "scan_id": self.scan_id,
            "total_spans": len(self.spans),
            "total_estimated_tokens": self.total_tokens,
            "latency_breakdown_ms": {k: round(v, 2) for k, v in agent_latencies.items()},
        }


class _SpanContext:
    def __init__(self, tracker: ScanMetricsTracker, agent_name: str, action: str, endpoint: Optional[str]):
        self.tracker = tracker
        self.agent_name = agent_name
        self.action = action
        self.endpoint = endpoint
        self.start_time = 0.0

    def __enter__(self):
        self.start_time = time.monotonic()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = round((time.monotonic() - self.start_time) * 1000, 2)
        status = "ERROR" if exc_type else "SUCCESS"
        # Rough heuristic: 1 token ~= 4 chars of prompt/output
        span = AgentSpan(
            span_id=f"span_{len(self.tracker.spans) + 1}",
            scan_id=self.tracker.scan_id,
            agent_name=self.agent_name,
            endpoint=self.endpoint,
            action=self.action,
            duration_ms=duration,
            token_count_estimated=250,  # Baseline token estimate per turn
            status=status,
        )
        self.tracker.record_span(span)