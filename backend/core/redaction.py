# backend/core/redaction.py
import json
import re
from typing import Any, Dict, Union

SENSITIVE_KEY_PATTERNS = re.compile(
    r"(authorization|bearer|token|secret|password|passwd|api[_-]?key|access[_-]?token|refresh[_-]?token|cookie|set-cookie)",
    re.IGNORECASE,
)

JWT_REGEX = re.compile(r"eyJ[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}")
BEARER_REGEX = re.compile(r"(Bearer\s+)[a-zA-Z0-9_\-\.=]+", re.IGNORECASE)
GENERIC_SECRET_REGEX = re.compile(r"(api[_-]?key[\s:=]+)[a-zA-Z0-9_\-]{8,}", re.IGNORECASE)


class RedactionEngine:
    """Sanitizes sensitive authentication tokens, passwords, and secrets."""

    REDACTED_STR = "[REDACTED_SECRET]"

    @classmethod
    def redact_headers(cls, headers: Dict[str, str]) -> Dict[str, str]:
        sanitized = {}
        for k, v in headers.items():
            if SENSITIVE_KEY_PATTERNS.search(k):
                sanitized[k] = cls.REDACTED_STR
            else:
                sanitized[k] = cls.redact_string(str(v))
        return sanitized

    @classmethod
    def redact_string(cls, text: str) -> str:
        if not text:
            return ""
        text = JWT_REGEX.sub(cls.REDACTED_STR, text)
        text = BEARER_REGEX.sub(r"\1" + cls.REDACTED_STR, text)
        text = GENERIC_SECRET_REGEX.sub(r"\1" + cls.REDACTED_STR, text)
        return text

    @classmethod
    def redact_json_payload(cls, data: Union[Dict, list, str, None]) -> Any:
        if data is None:
            return None
        if isinstance(data, str):
            try:
                parsed = json.loads(data)
                return json.dumps(cls.redact_json_payload(parsed))
            except Exception:
                return cls.redact_string(data)
        elif isinstance(data, dict):
            sanitized = {}
            for k, v in data.items():
                if SENSITIVE_KEY_PATTERNS.search(str(k)):
                    sanitized[k] = cls.REDACTED_STR
                else:
                    sanitized[k] = cls.redact_json_payload(v)
            return sanitized
        elif isinstance(data, list):
            return [cls.redact_json_payload(item) for item in data]
        return data