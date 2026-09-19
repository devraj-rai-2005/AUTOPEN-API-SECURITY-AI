# backend/core/taxonomy.py
import re
from typing import Dict, Optional
from enum import Enum


class OWASPCategory(str, Enum):
    API1_BOLA = "API1:2023 - Broken Object Level Authorization"
    API2_BROKEN_AUTH = "API2:2023 - Broken Authentication"
    API3_BOPLA = "API3:2023 - Broken Object Property Level Authorization"
    API4_UNRESTRICTED_RESOURCES = "API4:2023 - Unrestricted Resource Consumption"
    API5_BFLA = "API5:2023 - Broken Function Level Authorization"
    API6_UNRESTRICTED_ACCESS_SENSITIVE_FLOWS = "API6:2023 - Unrestricted Access to Sensitive Business Flows"
    API7_SERVER_SIDE_REQUEST_FORGERY = "API7:2023 - Server Side Request Forgery"
    API8_SECURITY_MISCONFIG = "API8:2023 - Security Misconfiguration"
    API9_IMPROPER_INVENTORY_MGMT = "API9:2023 - Improper Inventory Management"
    API10_UNSAFE_CONSUMPTION_APIS = "API10:2023 - Unsafe Consumption of APIs"


class TaxonomyEnforcer:
    """
    Validates and deterministically corrects agent classification
    based on the endpoint attributes and request pattern.
    """

    @staticmethod
    def enforce_classification(
        reported_category: str,
        path: str,
        method: str,
        had_auth_header: bool,
        hypothesis: str,
    ) -> str:
        """
        Prevents LLM drift (e.g., claiming BOLA when testing stripped auth tokens).
        """
        hypo = hypothesis.lower()
        cat = reported_category.upper()

        # Rule 1: Stripped/missing token is API2 (Broken Auth), NOT API1 (BOLA)
        if ("without token" in hypo or "stripped auth" in hypo or not had_auth_header) and (
            "API1" in cat or "BOLA" in cat or "IDOR" in cat
        ):
            return OWASPCategory.API2_BROKEN_AUTH.value

        # Rule 2: Path parameter ID substitution with valid auth is API1 (BOLA)
        has_path_param = bool(re.search(r"(/[\d]+|/\{[a-zA-Z_]+\})", path))
        if has_path_param and had_auth_header and ("IDOR" in hypo or "swap" in hypo or "substitut" in hypo):
            return OWASPCategory.API1_BOLA.value

        # Rule 3: Fuzzy matching to standard enum
        for standard in OWASPCategory:
            key_id = standard.value.split(" - ")[0]  # e.g., "API1:2023"
            if key_id in reported_category or standard.name.lower() in reported_category.lower():
                return standard.value

        # Fallback to closest match or original if already well-formed
        return reported_category