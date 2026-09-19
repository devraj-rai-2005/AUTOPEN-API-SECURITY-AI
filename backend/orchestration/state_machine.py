# backend/orchestration/state_machine.py
from typing import Dict, List, Optional
from backend.database.models import ScanStatus
from backend.tools.spec_parser import EndpointDefinition


class ScanStateMachine:
    """Manages deterministic state progression for an automated security scan."""

    def __init__(self, scan_id: str, endpoints: List[EndpointDefinition]):
        self.scan_id = scan_id
        self.status = ScanStatus.PENDING
        self.endpoints = endpoints
        self.current_endpoint_index = 0
        self.tested_endpoints_count = 0
        self.confirmed_vulnerabilities_count = 0

    def start_recon(self):
        self.status = ScanStatus.RECON

    def start_testing(self):
        self.status = ScanStatus.RUNNING

    def get_next_endpoint(self) -> Optional[EndpointDefinition]:
        if self.current_endpoint_index < len(self.endpoints):
            ep = self.endpoints[self.current_endpoint_index]
            self.current_endpoint_index += 1
            return ep
        return None

    def record_finding(self):
        self.confirmed_vulnerabilities_count += 1

    def endpoint_completed(self):
        self.tested_endpoints_count += 1

    def complete(self):
        self.status = ScanStatus.COMPLETED

    def fail(self):
        self.status = ScanStatus.FAILED

    @property
    def is_finished(self) -> bool:
        return self.current_endpoint_index >= len(self.endpoints)