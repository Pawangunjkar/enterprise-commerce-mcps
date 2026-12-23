# Changelog

## 2.0.0

### Highlights
- **MCP SDK v2.x (`mcp>=2.2,<3`)**: Upgraded all 54 servers from legacy FastMCP to `mcp.server.mcpserver.MCPServer` with async lifespan resource management (`aclose()` on exit).
- **Combined Server (`ecs-mcp-all`)**: Added `ecs_mcps.all_in_one` console script with optional `ECS_MCP_APPS` comma-separated filtering and bounded `<prefix>__<tool>` names (`<= 60` chars).
- **Shared Async Client (`EcsClient`)**: Persistent `httpx.AsyncClient` connection pooling, `connect=3s` / `ECS_HTTP_TIMEOUT=20s` default timeouts, `ECS_GATEWAY_URL` precedence, `X-Correlation-Id` and `Idempotency-Key` headers, and sanitized `ProblemDetail` (`EcsHttpError` -> `ToolError`) translation.
- **Safety & Privacy Guards**:
  - `MCP ToolAnnotations` (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`) on every tool.
  - `confirm: bool = False` dry-run preview guard on every `danger` tool.
  - `ECS_MCP_READ_ONLY=1` toggle blocking all `write` and `danger` tools.
  - `simulate_success` hidden by default unless `ECS_MCP_LAB=1`.
  - Safe URL path encoding (`EcsClient.path`) rejecting traversal (`..`), `/`, `?`, `#`, and blank values.
  - Automatic PII masking (`redact`) for PAN, GSTIN, Aadhaar, and mobile numbers (disable via `ECS_MCP_UNMASK=1`), while OTPs, passwords, and tokens remain permanently masked.
- **Strict Decimal Money Validation**: Monetary parameters now use validated decimal strings (`^\d{1,10}(\.\d{1,2})?$`) via `validate_money` instead of `float`.
- **OpenAPI Drift Checker**: Added `tools/sync_from_openapi.py` validating all routes and typed parameters against `enterprise-commerce-suite/docs/openapi/*.json`.

### Breaking Changes
- Removed `amount` from `place_order` (`order-orchestrator`) so totals are computed authoritatively by the server.
- Updated `get_profile` (`customer-360-service`) to prefer `customer_id` while keeping `mobile` as a deprecated alias.
- Updated `create_return_rma`, `authorize_payment`, `refund_payment`, `list_schema_categories`, `materialize_variants`, `list_tickets`, and `update_ticket_status` signatures to match exact Suite OpenAPI contracts.
- Renamed `create_bharat_qr` / `create_upi_qr` to accept `orderId` only.
