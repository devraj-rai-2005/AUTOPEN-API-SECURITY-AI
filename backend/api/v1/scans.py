
# backend/api/v1/scans.py
import asyncio
from typing import List , Dict
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.api.v1.ws import ws_manager
from backend.core.logging import logger
from backend.database.models import Finding, HTTPTrace, Scan, ScanStatus
from backend.core.auth import require_auth
from backend.database.session import AsyncSessionLocal, get_db
from backend.orchestration.scan_runner import ScanOrchestrator
from backend.schemas.scan import (
    FindingResponse,
    ScanCreateRequest,
    ScanCreatedResponse,
    ScanResponse,
)


from backend.core.auth import require_auth
from backend.orchestration.scan_registry import ScanTaskRegistry




router = APIRouter(prefix="/scans", tags=["Scans"])


async def execute_background_scan(scan_id: str, auth_headers: dict):
    """Executes the agent loop inside an isolated database session."""
    async with AsyncSessionLocal() as session:
        orchestrator = ScanOrchestrator(
            db=session,
            event_broadcaster=ws_manager.broadcast_event
        )
        try:
            await orchestrator.run_scan(scan_id=scan_id, auth_headers=auth_headers)
        except Exception as exc:
            logger.error(f"Background execution failed for scan {scan_id}: {exc}")


@router.post("", response_model=ScanCreatedResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_scan(
    request: ScanCreateRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    _auth: str = Depends(require_auth) ,
):
    """Submits an OpenAPI spec to initiate an autonomous pen-test run."""
    new_scan = Scan(
        target_url=request.target_url,
        spec_source=request.spec_source,
        status=ScanStatus.PENDING,
    )
    db.add(new_scan)
    await db.commit()
    await db.refresh(new_scan)

    # Launch multi-agent orchestrator in background task worker
    background_tasks.add_task(
        execute_background_scan,
        scan_id=new_scan.id,
        auth_headers=request.auth_headers or {}
    )

    return new_scan


@router.get("", response_model=List[ScanResponse])
async def list_scans(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """Fetches list of historical scans."""
    query = (
        select(Scan)
        .options(selectinload(Scan.findings))
        .order_by(Scan.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{scan_id}", response_model=ScanResponse)
async def get_scan(
    scan_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Retrieves full scan status and triage findings."""
    query = (
        select(Scan)
        .options(selectinload(Scan.findings))
        .where(Scan.id == scan_id)
    )
    result = await db.execute(query)
    scan = result.scalar_one_or_none()

    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found.")
    return scan


@router.get("/{scan_id}/findings", response_model=List[FindingResponse])
async def get_scan_findings(
    scan_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Returns verified vulnerabilities for a given scan."""
    query = select(Finding).where(Finding.scan_id == scan_id).order_by(Finding.cvss_score.desc())
    result = await db.execute(query)
    return result.scalars().all()





@router.post("/{scan_id}/cancel", status_code=status.HTTP_200_OK)
async def cancel_scan(
    scan_id: str,
    db: AsyncSession = Depends(get_db),
    user: Dict = Depends(require_auth),
):
    """Cooperatively cancels an ongoing security assessment scan."""
    scan = await db.get(Scan, scan_id)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found.")

    if scan.status in [ScanStatus.COMPLETED, ScanStatus.FAILED, ScanStatus.CANCELLED]:
        return {"message": f"Scan already finalized in state {scan.status}"}

    scan.status = ScanStatus.CANCELLED
    scan.summary = f"Scan aborted by user {user.get('sub')}."
    await db.commit()

    ScanTaskRegistry.request_cancellation(scan_id)
    return {"message": f"Cancellation requested for scan {scan_id}"}