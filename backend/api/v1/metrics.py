# backend/api/v1/metrics.py
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database.models import Finding, Scan, HTTPTrace
from backend.database.session import get_db

router = APIRouter(prefix="/metrics", tags=["Observability"])


@router.get("/summary")
async def get_system_metrics(db: AsyncSession = Depends(get_db)):
    """Aggregated operational metrics for executive reporting."""
    total_scans = await db.scalar(select(func.count(Scan.id)))
    total_findings = await db.scalar(select(func.count(Finding.id)))
    total_traces = await db.scalar(select(func.count(HTTPTrace.id)))

    # Average latency across all sandboxed requests
    avg_latency = await db.scalar(select(func.avg(HTTPTrace.latency_ms)))

    return {
        "total_scans_executed": total_scans or 0,
        "total_vulnerabilities_confirmed": total_findings or 0,
        "total_http_probes_dispatched": total_traces or 0,
        "average_network_latency_ms": round(avg_latency or 0.0, 2),
    }