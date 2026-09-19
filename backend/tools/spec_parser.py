# backend/tools/spec_parser.py
from typing import Any, Dict, List, Optional
import httpx
import yaml
import json
from pydantic import BaseModel, Field


class ParameterSchema(BaseModel):
    name: str
    location: str  # query, path, header, cookie
    required: bool = False
    param_type: str = "string"
    description: Optional[str] = None


class EndpointDefinition(BaseModel):
    path: str
    method: str
    summary: Optional[str] = None
    description: Optional[str] = None
    parameters: List[ParameterSchema] = Field(default_factory=list)
    request_body_schema: Optional[Dict[str, Any]] = None
    responses: Dict[str, Any] = Field(default_factory=dict)
    auth_required: bool = False


class OpenAPISpecParser:
    """Parses and validates OpenAPI 3.x and Swagger 2.0 documents."""

    @staticmethod
    async def load_spec(spec_source: str) -> Dict[str, Any]:
        """Loads spec from a raw URL or inline JSON/YAML string."""
        spec_source = spec_source.strip()
        if spec_source.startswith("http://") or spec_source.startswith("https://"):
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(spec_source)
                response.raise_for_status()
                raw_text = response.text
        else:
            raw_text = spec_source

        try:
            return json.loads(raw_text)
        except json.JSONDecodeError:
            try:
                return yaml.safe_load(raw_text)
            except yaml.YAMLError as exc:
                raise ValueError(f"Failed to parse spec as JSON or YAML: {exc}")

    @classmethod
    def extract_endpoints(cls, spec_dict: Dict[str, Any]) -> List[EndpointDefinition]:
        """Flattens paths and operations into a structured list."""
        endpoints: List[EndpointDefinition] = []
        paths = spec_dict.get("paths", {})

        # Global security schemes
        has_global_security = bool(spec_dict.get("security", []))

        for path, path_item in paths.items():
            if not isinstance(path_item, dict):
                continue

            for method in ["get", "post", "put", "delete", "patch", "options"]:
                if method not in path_item:
                    continue

                op = path_item[method]
                if not isinstance(op, dict):
                    continue

                # Parse parameters (path-level + operation-level)
                combined_params = path_item.get("parameters", []) + op.get("parameters", [])
                parsed_params: List[ParameterSchema] = []
                for p in combined_params:
                    if not isinstance(p, dict) or "name" not in p:
                        continue
                    schema = p.get("schema", {})
                    p_type = schema.get("type", p.get("type", "string"))
                    parsed_params.append(
                        ParameterSchema(
                            name=p["name"],
                            location=p.get("in", "query"),
                            required=p.get("required", False),
                            param_type=p_type,
                            description=p.get("description"),
                        )
                    )

                # Parse request body (OpenAPI 3.x style)
                req_body = op.get("requestBody", {})
                req_schema = None
                if isinstance(req_body, dict):
                    content = req_body.get("content", {})
                    if "application/json" in content:
                        req_schema = content["application/json"].get("schema")

                # Auth status check
                auth_req = has_global_security
                if "security" in op:
                    auth_req = len(op["security"]) > 0

                endpoints.append(
                    EndpointDefinition(
                        path=path,
                        method=method.upper(),
                        summary=op.get("summary"),
                        description=op.get("description"),
                        parameters=parsed_params,
                        request_body_schema=req_schema,
                        responses=op.get("responses", {}),
                        auth_required=auth_req,
                    )
                )

        return endpoints