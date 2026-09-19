# backend/core/cvss_engine.py
import re
from typing import Tuple
from cvss import CVSS3
from backend.core.logging import logger

DEFAULT_FALLBACK_VECTOR = "CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:L/I:N/A:N"


class DeterministicCVSSEngine:
    """
    Validates and calculates CVSS v3.1 scores mathematically
    using official FIRST.org specification metrics.
    """

    @staticmethod
    def calculate_score(vector_str: str) -> Tuple[float, str, str]:
        """
        Calculates the authoritative base score and severity from a vector.
        Returns: (base_score, clean_vector, severity_rating)
        """
        clean_vector = vector_str.strip() if vector_str else ""

        # Normalize prefix
        if not clean_vector.startswith("CVSS:3.1/"):
            match = re.search(r"(CVSS:3\.1/.*)", clean_vector)
            if match:
                clean_vector = match.group(1).split()[0]
            else:
                clean_vector = DEFAULT_FALLBACK_VECTOR

        try:
            c = CVSS3(clean_vector)
            score = float(c.base_score)
            severity = str(c.severities()[0]).upper()
            return score, c.clean_vector(), severity
        except Exception as exc:
            logger.warning(f"Invalid CVSS vector '{vector_str}': {exc}. Falling back to default.")
            fallback = CVSS3(DEFAULT_FALLBACK_VECTOR)
            return float(fallback.base_score), fallback.clean_vector(), "LOW"