# Changelog

## 2.1.0

### Highlights
- **Preview before every change.** All `write` tools now have the `confirm` argument that only `danger` tools had. Without it they make no HTTP request and return the method, path and masked body.
- **Arguments match the suite.** The drift check now compares where each argument goes (path, query or body), its type and whether it is required. It found and this version fixes wrong locations in `ship_wave` and `collect_pickup`, and raw `payload` arguments that hid missing fields.
- **`mcp-tools.json`.** The generator writes a list of all servers, tools, kinds and arguments for other programs. The agents repository tests itself against it.
- **ONDC tools sign their requests** with Ed25519 and BLAKE2b-512 (`ECS_ONDC_KEY_ID`, `ECS_ONDC_PRIVATE_KEY`). Without a key they refuse to run. They were always rejected before.
- **Server instructions** tell the client how previews, money values, masking and 401/403 answers work.

### New tools
- `list_payments`, `list_invoices`, `get_order_saga`, `get_order_shipment`, `list_waves_for_order`.

### Changed
- Real arguments instead of `payload`: `compute_tcs_194o`, `compute_tds_194o`, `compute_gst_tcs_section52`, `create_ticket`, `record_consent`, `create_wave`, `post_journal`, `unlock_stock`, `commit_stock`.
- `qty` is required in `add_cart_item`, `update_cart_item`, `lock_stock` and `b2b_quote`; `moq` in `upsert_b2b_tiers`. A forgotten quantity is an error now, not a guess.
- `create_return_rma` no longer takes `deliveredAt` and `customerId`, and `refundAmountInr` is optional: the suite reads them from the order and the shipment.
- `ingest_webhook` takes the provider's `rawBody` and `signature` and sends them unchanged.
- New optional arguments: `place_order` (`addressLine`, `buyerGstin`), `lock_stock` (`holdMinutes`), `ship_wave` (`carrier`, pincodes), `list_offers` (`sku`, `offerCode`, `asOf`, paging), `create_offer` (`productId`), `upsert_b2b_tiers` (`accountTier`, validity), `authorize_payment` and `issue_invoice` (`customerId`).
- Now `danger`: `authorize_payment`, `issue_invoice`, `commit_stock`, `get_paylink`, `get_tax_ids`, `redeem_loyalty`, `ingest_webhook`. `get_paylink` and `get_tax_ids` are GET requests, but the first uses up the link and the second reveals personal data and writes an audit record.
- Now `write`: `match_cod` and `explode_variants`, because the suite stores their results.
- Health tools call the gateway's `/healthz`.
- The README has the same layout as the owner's other MCP servers, with a generated tool table.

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
