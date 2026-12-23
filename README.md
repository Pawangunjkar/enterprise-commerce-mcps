# Enterprise Commerce MCPs

[![M8ven Score](https://m8ven.ai/badge/mcp/pawangunjkar/enterprise-commerce-mcps)](https://m8ven.ai/mcp/pawangunjkar/enterprise-commerce-mcps)

Public open-source project owned by **Pawan Gunjkar** (`pawangunjkar@gmail.com` · [GitHub](https://github.com/Pawangunjkar)). MIT licensed. See `OWNER.md` and `LICENSE`.

Standalone **Python MCP** project built on `mcp>=2.2,<3` (`MCPServer`) and persistent async `httpx.AsyncClient` transport. Each Spring Boot microservice and each React portal has its own stdio MCP server, alongside a combined **`ecs-mcp-all`** server with `ECS_MCP_APPS` filtering.

LangGraph operators that consume these MCPs live in the sibling repo [enterprise-commerce-agents](https://github.com/Pawangunjkar/enterprise-commerce-agents).

## Install

```bash
cd enterprise-commerce-mcps
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

## Run Servers (stdio)

Run any individual server (`54` apps listed in `mcp-servers.txt`) or the combined server:

```bash
ecs-mcp-product-service
ecs-mcp-gst-tax-engine
ecs-mcp-ecommerce-storefront-portal

# Combined server (all apps, or filter with ECS_MCP_APPS)
ECS_MCP_APPS=product-service,order-orchestrator ecs-mcp-all
```

## Configuration & Auth

| Variable | Default | Purpose |
| --- | --- | --- |
| `ECS_GATEWAY_URL` | `http://localhost:8080` | Primary API Gateway URL (takes precedence over `ECS_SERVICE_URL`). |
| `ECS_SERVICE_URL` | `http://localhost:8080` | Fallback base URL when `ECS_GATEWAY_URL` is unset. |
| `ECS_BEARER_TOKEN` | _(unset)_ | Required for protected Suite endpoints; sent as `Authorization: Bearer <token>`. |
| `ECS_TENANT_ID` | _(unset)_ | Tenant scope header (`X-Tenant-Id`). |
| `ECS_HTTP_TIMEOUT` | `20.0` | HTTP read timeout in seconds (`connect` timeout fixed at `3s`). |
| `ECS_MCP_READ_ONLY` | `0` | Set to `1` to block all `write` and `danger` tools before any HTTP call. |
| `ECS_MCP_LAB` | `0` | Set to `1` to expose lab-only simulation tools such as `simulate_success`. |
| `ECS_MCP_UNMASK` | `0` | Set to `1` to reveal masked PAN, GSTIN, Aadhaar, and mobile numbers (OTPs, passwords, and bearer tokens remain masked). |
| `ECS_MCP_APPS` | _(all apps)_ | Comma-separated app names (e.g. `product-service,order-orchestrator`) loaded by `ecs-mcp-all`. |

## Safety, Privacy & Confirm Flow

- **MCP `ToolAnnotations`**: Every tool declares `readOnlyHint`, `destructiveHint`, `idempotentHint`, and `openWorldHint` (`read`, `write`, or `danger`).
- **Two-Step Danger Confirmation (`confirm: bool = False`)**: Calling any `danger` tool without `confirm=True` makes **zero HTTP requests** and returns a redacted dry-run preview `{preview: true, method, path, body, message}`. Re-invoke with `confirm=True` after explicit user approval.
- **Read-Only Mode (`ECS_MCP_READ_ONLY=1`)**: Rejects all `write` and `danger` invocations cleanly as MCP errors before making network calls.
- **Lab Mode (`ECS_MCP_LAB=1`)**: Hides `simulate_success` from tool discovery by default unless lab testing is explicitly enabled.
- **PII Redaction**: Responses and dry-run previews automatically mask PAN (`ABC****34F`), Indian mobile (`90******01`), GSTIN, Aadhaar, OTPs, passwords, and tokens unless `ECS_MCP_UNMASK=1` is set (OTPs and secrets stay permanently masked).
- **Idempotency & Tracing**: Non-GET calls attach `Idempotency-Key` (deterministic per canonical payload or caller-supplied) and every request attaches `X-Correlation-Id`.
- **URL Path & Money Validation**: Path parameters reject `..`, `/`, `?`, `#`, and blanks; monetary amounts require validated decimal strings (`^\d{1,10}(\.\d{1,2})?$`) rather than floats.

## Cursor MCP config

Copy entries from `cursor-mcp.example.json` into Cursor MCP settings. It configures `ecs-mcp-all` (and sample individual servers) in safe read-only mode (`ECS_MCP_READ_ONLY=1`) pointing at `http://localhost:8080`. To allow mutations, set `ECS_MCP_READ_ONLY=0` and pass `confirm=True` for `danger` tools. All `54` server names are listed in `mcp-servers.txt`.

## Tools by Application (`54` apps, `156` tools)

| Server Command | Purpose | Tools & Kinds |
| --- | --- | --- |
| `ecs-mcp-api-gateway` | Platform API Gateway health and info endpoints | `health` (read), `info` (read) |
| `ecs-mcp-search-solr-indexer` | Apache Solr faceted product search and Hinglish autocomplete | `search_products` (read), `autocomplete` (read) |
| `ecs-mcp-pincode-master-service` | Indian pincode master, ODA detection, and EDD calculation | `get_pincode` (read), `serviceability` (read) |
| `ecs-mcp-kafka-dlq-manager` | Dead-letter queue inspection, replay, and discard operations | `list_dlq` (read), `replay` (danger), `replay_dlq_batch` (danger), `discard_dlq` (danger) |
| `ecs-mcp-mca-audit-trail-service` | MCA tamper-evident hash-chained audit trail | `append_audit` (write), `list_audit` (read), `verify_audit_chain` (read) |
| `ecs-mcp-notification-service` | WhatsApp, SMS, and email customer notifications | `send_notification` (danger), `get_notification` (read) |
| `ecs-mcp-product-service` | SKU master catalog and product lifecycle management | `list_products` (read), `get_product` (read), `create_product` (write), `activate_product` (danger), `retire_product` (danger), `stage_product` (write), `relist_product` (write) |
| `ecs-mcp-variant-matrix-service` | SKU attribute variant explosion and materialization | `explode_variants` (read), `materialize_variants` (write) |
| `ecs-mcp-serial-imei-tracking-service` | Luhn-validated device IMEI and serial tracking | `ingest_imei` (write), `get_imei` (read) |
| `ecs-mcp-b2b-tiered-catalog-service` | B2B volume tier pricing and MOQ quotes | `b2b_quote` (read), `get_b2b_tiers` (read), `upsert_b2b_tiers` (write) |
| `ecs-mcp-component-bundle-service` | Bill-of-materials bundle definitions and pricing | `price_bundle` (read), `upsert_bundle` (write), `get_bundle` (read) |
| `ecs-mcp-cpq-rule-engine` | Configure-price-quote compatibility rules and evaluation | `evaluate_cpq` (read), `upsert_cpq_rules` (write), `get_cpq_rules` (read) |
| `ecs-mcp-dynamic-schema-engine` | JSON Schema Draft-07 category attribute management and validation | `validate_schema` (read), `list_schema_categories` (read), `upsert_schema_category` (write) |
| `ecs-mcp-offer-promotion-service` | Festival, seasonal, and coupon offer management | `create_offer` (write), `list_offers` (read), `cancel_offer` (write) |
| `ecs-mcp-temporal-activation-service` | Time-travel catalog and offer preview | `time_travel` (read) |
| `ecs-mcp-media-dam-service` | Digital asset metadata lookup and health checks | `health` (read), `get_media_asset` (read) |
| `ecs-mcp-bulk-catalog-import-service` | Bulk catalog CSV import job inspection and health checks | `health` (read), `get_import_job` (read) |
| `ecs-mcp-catalog-sync-publisher` | Transactional outbox catalog sync publisher | `health` (read) |
| `ecs-mcp-cart-service` | Redis-backed shopping cart items and priced cart totals | `get_cart` (read), `add_cart_item` (write), `update_cart_item` (write), `remove_cart_item` (write) |
| `ecs-mcp-checkout-service` | Checkout intent validation and COD ceiling checks | `create_checkout_intent` (write), `get_checkout_intent` (read) |
| `ecs-mcp-order-orchestrator` | Distributed checkout saga, order lifecycle, and merchandising recommendations | `place_order` (danger), `list_orders` (read), `get_order` (read), `dispatch_order` (danger), `cancel_order` (danger), `suggest_recommendations` (read) |
| `ecs-mcp-dynamic-price-engine` | Server-side real-time price and offer calculation | `calculate_price` (read) |
| `ecs-mcp-atp-inventory-service` | Available-to-promise Postgres stock locking, commit, and release | `lock_stock` (write), `unlock_stock` (write), `commit_stock` (write), `get_stock` (read) |
| `ecs-mcp-wms-fulfillment-service` | Warehouse pick, pack, ship, and cancel wave workflows | `create_wave` (write), `pick_wave` (write), `pack_wave` (write), `ship_wave` (write), `cancel_wave` (write) |
| `ecs-mcp-ondc-seller-gateway` | ONDC Beckn seller protocol endpoints | `beckn_search` (write), `beckn_select` (write), `beckn_init` (write), `beckn_confirm` (danger), `beckn_status` (write), `beckn_track` (write), `beckn_cancel` (danger) |
| `ecs-mcp-carrier-logistics-service` | Delhivery, Shiprocket, BlueDart, and lab carrier waybills and tracking | `check_serviceability` (read), `create_waybill` (danger), `get_shipment` (read) |
| `ecs-mcp-bopis-pickup-service` | Buy-online-pick-up-in-store hub reservations and collection | `reserve_pickup` (write), `mark_pickup_ready` (write), `collect_pickup` (write) |
| `ecs-mcp-ndr-returns-rma-service` | NDR delivery reattempt/RTO actions and Returns RMA workflow | `ndr_action` (danger), `create_return_rma` (write), `update_return_status` (danger) |
| `ecs-mcp-catalog-consumer-service` | OMS local catalog SKU replica health checks | `health` (read) |
| `ecs-mcp-gst-tax-engine` | Indian GST CGST/SGST vs IGST calculation and e-way bill checks | `compute_gst` (read), `split_inclusive_gst` (read), `eway_bill` (read) |
| `ecs-mcp-tcs-tds-compliance-engine` | Section 194-O TDS and GST Section 52 TCS tax computations | `compute_tcs_194o` (read), `compute_tds_194o` (read), `compute_gst_tcs_section52` (read) |
| `ecs-mcp-price-book-service` | SKU base price book lookup and updates | `get_price_book` (read), `upsert_price_book` (write) |
| `ecs-mcp-subscription-emi-service` | Reducing-balance and no-cost EMI affordability quotes | `emi_quote` (read) |
| `ecs-mcp-payment-gateway-service` | Payment authorization, capture, refund, BharatQR, and lab simulation | `create_bharat_qr` (write), `payment_status` (read), `authorize_payment` (write), `capture_payment` (danger), `void_payment` (danger), `refund_payment` (danger), `simulate_success` (danger) [LAB] |
| `ecs-mcp-payment-gateway-plugins` | Payment gateway provider adapter worker health checks | `health` (read) |
| `ecs-mcp-cod-remittance-reconcile-service` | Cash-on-Delivery carrier remittance matching | `match_cod` (read), `list_unmatched_cod` (read) |
| `ecs-mcp-webhook-reconciliation-service` | Signed payment gateway webhook verification and ingestion | `ingest_webhook` (write) |
| `ecs-mcp-invoice-service` | GST tax invoice issuance and OpenPDF rendering | `issue_invoice` (write), `get_invoice` (read), `get_invoice_pdf` (read) |
| `ecs-mcp-general-ledger-service` | GAAP double-entry ledger journal posting and trial balance | `post_journal` (danger), `list_journals` (read), `trial_balance` (read) |
| `ecs-mcp-dunning-service` | Invoice overdue dunning retry schedule | `dunning_schedule` (read) |
| `ecs-mcp-customer-360-service` | Customer mobile OTP, encrypted KYC profile, and PII lookup | `otp_start` (write), `otp_verify` (write), `upsert_profile` (danger), `get_profile` (read), `get_my_profile` (read), `get_tax_ids` (read) |
| `ecs-mcp-assisted-sales-service` | Assisted-sales WhatsApp paylinks and redemption | `create_paylink` (danger), `get_paylink` (read) |
| `ecs-mcp-account-hierarchy-service` | B2B organizational account hierarchy tree | `account_tree` (read), `create_account` (write) |
| `ecs-mcp-contact-address-service` | Pincode address autofill lookup | `autofill_address` (read) |
| `ecs-mcp-support-ticket-service` | Customer support tickets with SLA prioritization | `create_ticket` (write), `list_tickets` (read), `get_ticket` (read), `update_ticket_status` (write) |
| `ecs-mcp-loyalty-rewards-service` | Loyalty points ledger, campaigns, and point redemption | `get_loyalty` (read), `redeem_loyalty` (write) |
| `ecs-mcp-cart-abandonment-service` | DPDP-checked abandoned cart recovery triggers | `mark_abandoned` (write) |
| `ecs-mcp-dpdp-compliance-service` | DPDP Act 2023 consent ledger and erasure workflows | `record_consent` (write), `list_consents` (read), `withdraw_consent` (danger), `create_dpdp_request` (write), `list_dpdp_requests` (read), `anonymize_customer` (danger) |
| `ecs-mcp-ecommerce-storefront-portal` | Buyer storefront journeys via the API gateway | `search_store` (read), `check_edd` (read), `create_upi_qr` (write) |
| `ecs-mcp-master-admin-portal` | Super-admin DLQ and audit portal via gateway | `list_dlq` (read), `replay_dlq` (danger), `list_audit` (read) |
| `ecs-mcp-catalog-admin-studio` | Catalog studio operator tools via gateway | `list_products` (read), `ingest_imei` (write), `time_travel` (read) |
| `ecs-mcp-order-admin-portal` | OMS operations portal tools via gateway | `place_order` (danger), `create_wave` (write), `ndr_action` (danger) |
| `ecs-mcp-billing-admin-portal` | Finance and billing portal tools via gateway | `compute_gst` (read), `compute_tcs_194o` (read), `post_journal` (danger) |
| `ecs-mcp-crm-admin-portal` | CRM operations portal tools via gateway | `otp_start` (write), `create_ticket` (write), `account_tree` (read), `record_consent` (write) |

## Layout

- `src/ecs_mcp_core/` — shared async `EcsClient`, PII redaction, URL path sanitizer, money validator, and MCP confirmation runtime
- `src/ecs_mcps/` — generated per-app MCP modules plus `all_in_one.py`
- `tools/generate_mcps.py` — deterministic generator for all 54 app servers and `ecs-mcp-all`
- `tools/sync_from_openapi.py` — compares generated tool routes and parameters against `../enterprise-commerce-suite/docs/openapi/*.json`
- `tests/test_mcps.py` — end-to-end tests with `respx` and in-memory MCP transport

## Owner

- Name: Pawan Gunjkar
- Email: pawangunjkar@gmail.com
- GitHub: https://github.com/Pawangunjkar
- Visibility: public open source (MIT)
