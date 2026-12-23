"""Compare MCP tool definitions in tools/generate_mcps.py against Suite OpenAPI specs.

Checked for every tool: the route exists; required parameters and body fields are there and required; every argument
exists in the suite, travels in the right place (path, query or body) and has a compatible type. Also reported: suite
routes that no tool covers.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import generate_mcps

PARAM_PLACEHOLDER_RE = re.compile(r"\{[^}]+\}")

# Explicitly exempted OpenAPI routes (internal service-to-service callbacks, HMAC-signed
# external carrier webhooks, multipart file uploads, or deprecated aliases).
IGNORED_OPENAPI_ROUTES: set[tuple[str, str]] = {
    ("POST", "/api/v1/payments/{idOrRef}/webhook-transition"),
    ("POST", "/api/v1/logistics/webhooks/{carrier}"),
    ("POST", "/api/v1/dlq/replay"),
    ("POST", "/api/v1/catalog/media"),
    ("POST", "/api/v1/catalog/imports"),
    ("POST", "/api/v1/pincodes/import"),
}


# Handlers that read a free-form JSON tree, so OpenAPI cannot describe their body. Kept by hand, with the handler named.
FREE_FORM_BODIES: dict[tuple[str, str], dict[str, str]] = {
    # WmsController.createWave
    ("POST", "/api/v1/wms/waves"): {
        "orderId": "string", "warehouse": "string", "originPincode": "string", "destinationPincode": "string",
        "lines": "array",
    },
    # LedgerController.post
    ("POST", "/api/v1/ledger/journals"): {
        "refType": "string", "refId": "string", "narration": "string", "journalDate": "string", "entries": "array",
    },
    # Api.create (support-ticket-service), Api.consent (dpdp-compliance-service), section194OAlias
    ("POST", "/api/v1/tickets"): {
        "subject": "string", "description": "string", "orderId": "string", "customerId": "string", "priority": "string",
    },
    ("POST", "/api/v1/dpdp/consent"): {
        "purpose": "string", "principalId": "string", "noticeVersion": "string", "channel": "string",
    },
    ("POST", "/api/v1/tcs/194o"): {"gmv": "number"},
    ("POST", "/api/v1/orders/{}/cancel"): {"reason": "string"},
}

# MCP parameter type -> JSON types the suite accepts for it. Money travels as a string; Jackson reads it as BigDecimal.
COMPATIBLE_TYPES = {
    "str": {"string"},
    "int": {"integer", "number"},
    "bool": {"boolean"},
    "money": {"number", "string"},
    "dict": {"object"},
    "list_str": {"array"},
    "list_dict": {"array"},
}


def _json_type(spec: dict[str, Any], schema: dict[str, Any] | None) -> str | None:
    resolved = _resolve_schema(spec, schema)
    kind = resolved.get("type")
    if isinstance(kind, list):
        kind = next((k for k in kind if k != "null"), None)
    return kind or ("object" if resolved.get("properties") else None)


def _norm_path(path: str) -> str:
    return PARAM_PLACEHOLDER_RE.sub("{}", path)


def _is_ignored_openapi(method: str, raw_path: str) -> bool:
    if raw_path.startswith("/internal/") or raw_path == "/internal":
        return True
    if raw_path.startswith("/actuator/"):
        return True
    return any(
        m == method.upper() and _norm_path(p) == _norm_path(raw_path)
        for m, p in IGNORED_OPENAPI_ROUTES
    )


def _resolve_schema(spec: dict[str, Any], schema: dict[str, Any] | None) -> dict[str, Any]:
    if not schema:
        return {}
    if "$ref" in schema:
        ref = schema["$ref"]
        if ref.startswith("#/components/schemas/"):
            name = ref.split("/")[-1]
            return spec.get("components", {}).get("schemas", {}).get(name, {})
    return schema


def _load_openapi_operations(openapi_dir: Path) -> dict[tuple[str, str], dict[str, Any]]:
    ops: dict[tuple[str, str], dict[str, Any]] = {}
    for file in sorted(openapi_dir.glob("*.json")):
        spec = json.loads(file.read_text(encoding="utf-8"))
        for raw_path, path_item in spec.get("paths", {}).items():
            for method, op in path_item.items():
                if method.lower() not in {"get", "post", "put", "patch", "delete"}:
                    continue
                upper_m = method.upper()
                key = (upper_m, _norm_path(raw_path))
                params = list(op.get("parameters", []))
                rb_props: dict[str, Any] = {}
                rb_required: set[str] = set()
                rb_additional = False
                rb = op.get("requestBody", {})
                content = rb.get("content", {})
                json_media = content.get("application/json") or content.get("*/*") or {}
                rb_schema = _resolve_schema(spec, json_media.get("schema"))
                if isinstance(rb_schema, dict):
                    rb_props = rb_schema.get("properties", {}) or {}
                    rb_required = set(rb_schema.get("required", []) or [])
                    rb_additional = bool(rb_schema.get("additionalProperties"))
                free_form = FREE_FORM_BODIES.get(key)
                if free_form:
                    rb_props = {name: {"type": kind} for name, kind in free_form.items()}
                entry = {
                    "spec": spec,
                    "service": file.stem,
                    "method": upper_m,
                    "raw_path": raw_path,
                    "params": params,
                    "rb_props": rb_props,
                    "rb_required": rb_required,
                    "rb_additional": rb_additional,
                }
                # Prefer non-aggregator service specs when the same path appears in multiple files
                if key not in ops:
                    ops[key] = entry
    return ops


def check_sync(openapi_dir: Path) -> list[str]:
    if not openapi_dir.is_dir():
        return [f"OpenAPI directory not found: {openapi_dir}"]

    ops = _load_openapi_operations(openapi_dir)
    if not ops:
        return [f"No OpenAPI JSON files found in: {openapi_dir}"]

    errors: list[str] = []
    covered_keys: set[tuple[str, str]] = set()

    for app in generate_mcps.APPS:
        for tool in app.tools:
            if tool.path == "/healthz":
                continue
            key = (tool.method.upper(), _norm_path(tool.path))
            covered_keys.add(key)
            op = ops.get(key)
            if op is None:
                errors.append(
                    f"[{app.title}:{tool.name}] route not found in OpenAPI: {tool.method} {tool.path}"
                )
                continue

            aliases = dict(tool.openapi_param_aliases)
            tool_params_by_openapi: dict[str, generate_mcps.ParamSpec] = {}
            for p in tool.params:
                if p.location in {"raw_body", "local"}:
                    continue
                api_name = aliases.get(p.name, p.name)
                tool_params_by_openapi[api_name] = p

            # Verify OpenAPI path/query parameters exist when required and tool params match valid API names
            oa_params = {p["name"]: p for p in op["params"] if p.get("in") in {"path", "query"}}
            for oa_name, oa_meta in oa_params.items():
                oa_in = oa_meta.get("in")
                oa_req = bool(oa_meta.get("required", oa_in == "path"))
                tp = tool_params_by_openapi.get(oa_name)
                if tp is None:
                    # Only fail on missing required path/query param (optional query pagination filters may be omitted)
                    if oa_req:
                        errors.append(
                            f"[{app.title}:{tool.name}] missing required {oa_in} param '{oa_name}' ({op['service']})"
                        )
                elif oa_in == "path":
                    # Special-case deprecated mobile alias where either customer_id or mobile satisfies path
                    has_alias_override = any(v == oa_name for v in aliases.values())
                    if not has_alias_override and not tp.required:
                        errors.append(
                            f"[{app.title}:{tool.name}] path param '{oa_name}' must be required=True"
                        )
                elif oa_req and not tp.required:
                    errors.append(
                        f"[{app.title}:{tool.name}] query param '{oa_name}' is required in OpenAPI but optional in MCP"
                    )

            has_raw_body = any(p.location == "raw_body" for p in tool.params)
            if not has_raw_body and op["rb_props"]:
                for req_prop in sorted(op["rb_required"]):
                    tp = tool_params_by_openapi.get(req_prop)
                    if tp is None:
                        errors.append(
                            f"[{app.title}:{tool.name}] missing required body field '{req_prop}' ({op['service']})"
                        )
                    elif not tp.required:
                        errors.append(
                            f"[{app.title}:{tool.name}] body field '{req_prop}' is required in OpenAPI but optional in MCP"
                        )

            for api_name, tp in tool_params_by_openapi.items():
                where = f"[{app.title}:{tool.name}] param '{tp.name}'"
                in_path = "{" + tp.name + "}" in tool.path or tp.name in aliases
                sent_in = "path" if in_path else "query" if tp.location == "query" else "body"
                if api_name in oa_params:
                    declared_in, schema = oa_params[api_name]["in"], oa_params[api_name].get("schema")
                elif api_name in op["rb_props"]:
                    declared_in, schema = "body", op["rb_props"][api_name]
                else:
                    declared_in, schema = None, None
                if declared_in and declared_in != sent_in:
                    errors.append(f"{where} is sent in the {sent_in} but the suite reads it from the {declared_in}")
                json_type = _json_type(op["spec"], schema)
                if json_type and json_type not in COMPATIBLE_TYPES[tp.type]:
                    errors.append(f"{where} has type {tp.type} but the suite expects {json_type}")

            for api_name, tp in tool_params_by_openapi.items():
                if api_name not in oa_params and api_name not in op["rb_props"]:
                    errors.append(
                        f"[{app.title}:{tool.name}] param '{tp.name}' (-> '{api_name}') "
                        f"does not exist in {tool.method} {tool.path}"
                    )

    # Verify every non-ignored OpenAPI endpoint has at least one MCP tool
    for key, op in sorted(ops.items()):
        method, _norm = key
        raw_path = op["raw_path"]
        if _is_ignored_openapi(method, raw_path):
            continue
        if key not in covered_keys:
            errors.append(
                f"[UNCOVERED:{op['service']}] OpenAPI route {method} {raw_path} has no MCP tool"
            )

    return errors


def main() -> int:
    default_dir = Path(
        os.environ.get(
            "ECS_OPENAPI_DIR",
            str(ROOT.parent / "enterprise-commerce-suite" / "docs" / "openapi"),
        )
    )
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openapi-dir", type=Path, default=default_dir)
    args = parser.parse_args()

    errors = check_sync(args.openapi_dir)
    if errors:
        print(f"OpenAPI sync FAILED with {len(errors)} mismatch(es):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"OpenAPI sync OK against {args.openapi_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
