# backend/orchestration/scan_registry.py
import asyncio
from typing import Dict, Optional

class ScanTaskRegistry:
    """Manages active running scan async tasks for safe external cancellation."""
    _tasks: Dict[str, asyncio.Task] = {}
    _cancellation_flags: Dict[str, bool] = {}

    @classmethod
    def register(cls, scan_id: str, task: asyncio.Task):
        cls._tasks[scan_id] = task
        cls._cancellation_flags[scan_id] = False

    @classmethod
    def request_cancellation(cls, scan_id: str) -> bool:
        if scan_id in cls._tasks:
            cls._cancellation_flags[scan_id] = True
            cls._tasks[scan_id].cancel()
            return True
        return False

    @classmethod
    def is_cancelled(cls, scan_id: str) -> bool:
        return cls._cancellation_flags.get(scan_id, False)

    @classmethod
    def unregister(cls, scan_id: str):
        cls._tasks.pop(scan_id, None)
        cls._cancellation_flags.pop(scan_id, None)