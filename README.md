# Enterprise Commerce MCPs

[![M8ven Score](https://m8ven.ai/badge/mcp/pawangunjkar/enterprise-commerce-mcps)](https://m8ven.ai/mcp/pawangunjkar/enterprise-commerce-mcps)

Public open-source project owned by **Pawan Gunjkar** (`pawangunjkar@gmail.com` · [GitHub](https://github.com/Pawangunjkar)). MIT licensed. See `OWNER.md` and `LICENSE`.

Python **Model Context Protocol (MCP)** servers for the [Enterprise Commerce Suite](https://github.com/Pawangunjkar/enterprise-commerce-suite), an Indian commerce demo platform (catalogue, orders, GST billing, CRM, ONDC). There is one server per suite application, plus one combined server, `ecs-mcp-all`. The [LangGraph agents](https://github.com/Pawangunjkar/enterprise-commerce-agents) use the same servers.

The suite itself is a demo, not a finished product: its README has a status table that says which services store real data and which parts are lab-only.

**Need a server like this for your own system?** I build custom MCP servers at a fixed price: [see what I offer](https://payhip.com/pgdevtools/custom-mcp-servers).

---

## 🛡️ Safety Model (Read This First)

- **Nothing changes on the first call.** Every tool that writes, sends or moves money (`write` and `danger` below) has a `confirm` argument. Without `confirm=true` it makes no HTTP request and returns a preview with the method, the path and the masked body. Call it again with `confirm=true` only after the user approved the preview.
- **Read-only mode.** With `ECS_MCP_READ_ONLY=1`, every tool that is not `read` refuses to run, even with `confirm=true`. The example config starts this way.
- **The suite decides who may do what.** The servers send `ECS_BEARER_TOKEN` and nothing else that grants rights. The suite checks the roles in that token on every call. Run the suite with security on.
- **Personal data is masked** in results and previews: PAN `ABC****34F`, mobile `90******01`, GSTIN and Aadhaar. `ECS_MCP_UNMASK=1` turns this off and is meant for administrators only. OTPs, passwords and tokens stay masked even then.
- **Arguments are checked.** Path values cannot contain `/`, `..`, `?` or `#`. Money must be a string such as `"1999.00"`. A missing required argument is an error, not an empty value.
- **Errors are MCP errors** (`isError: true`) with a short message. Response bodies and stack traces of the suite are not passed on.
- **Lab only.** `simulate_success`, which marks a payment as received, exists only with `ECS_MCP_LAB=1`, and the suite offers it only under its `lab` profile.

---

## 📋 Requirements

- Python 3.11+ and [`uv`](https://docs.astral.sh/uv/) (or `pip`).
- A running suite whose API gateway you can reach, by default at `http://localhost:8080`.
- An access token from the suite's Keycloak. The suite's `docs/SECURITY.md` shows how to get one for a dev user.

---

## 📥 Installation & Client Configuration

This package is not on PyPI. Install it straight from GitHub.

### Run with `uvx` (recommended)

```bash
uvx --from git+https://github.com/Pawangunjkar/enterprise-commerce-mcps ecs-mcp-all
```

**Windows says "An Application Control policy has blocked this file"?** Smart App Control blocks the small `.exe` that `uvx` creates. Start the server through Python instead:

```bash
uvx --from git+https://github.com/Pawangunjkar/enterprise-commerce-mcps python -m ecs_mcps.all_in_one
```

### Or install with `pip`

```bash
pip install git+https://github.com/Pawangunjkar/enterprise-commerce-mcps
ecs-mcp-all
```

### Claude Code

```bash
claude mcp add enterprise-commerce -e ECS_GATEWAY_URL=http://localhost:8080 -e ECS_MCP_READ_ONLY=1 -- uvx --from git+https://github.com/Pawangunjkar/enterprise-commerce-mcps ecs-mcp-all
```

### Claude Desktop / Cursor / Antigravity (`mcpServers` JSON)

```json
{
  "mcpServers": {
    "enterprise-commerce": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/Pawangunjkar/enterprise-commerce-mcps", "ecs-mcp-all"],
      "env": {
        "ECS_GATEWAY_URL": "http://localhost:8080",
        "ECS_BEARER_TOKEN": "<token from Keycloak>",
        "ECS_MCP_READ_ONLY": "1",
        "ECS_MCP_APPS": "product-service,order-orchestrator,payment-gateway-service"
      }
    }
  }
}
```

`cursor-mcp.example.json` shows the combined server and a few single ones. To allow changes, set `ECS_MCP_READ_ONLY` to `0`; previews and `confirm` still apply.

The combined server with every app has many tools, more than most clients handle well. Pick the apps you need with `ECS_MCP_APPS`.

---

## ⚙️ Configuration

| Variable | Default | Purpose |
|---|---|---|
| `ECS_GATEWAY_URL` | `http://localhost:8080` | Address of the suite's API gateway. `ECS_SERVICE_URL` is an older name for it. |
| `ECS_BEARER_TOKEN` | – | Access token sent with every request. |
| `ECS_MCP_READ_ONLY` | `0` | `1` blocks every tool that is not `read`. |
| `ECS_MCP_APPS` | all | Comma-separated apps for `ecs-mcp-all`. |
| `ECS_MCP_LAB` | `0` | `1` offers `simulate_success`. |
| `ECS_MCP_UNMASK` | `0` | `1` shows PAN, GSTIN, mobile and Aadhaar in full. Administrators only. |
| `ECS_HTTP_TIMEOUT` | `20` | Read timeout in seconds; connecting may take 3 seconds. |
| `ECS_TENANT_ID` | `default` | Used only by a suite that runs in open lab mode; otherwise the tenant comes from the token. |
| `ECS_ONDC_KEY_ID`, `ECS_ONDC_PRIVATE_KEY` | – | Buyer-app key that signs the `beckn_*` tools. Without it they refuse to run. |

Every request carries an `X-Correlation-Id`. Every change carries an `Idempotency-Key`, made from the tool and its arguments, so repeating the same call within 24 hours does not do the work twice. Pass your own `idempotency_key` to repeat something on purpose.

---

## 🧰 Tools

`read` tools change nothing. `write` tools change data. `danger` tools move money, contact people, reveal personal data or cannot be undone.

<!-- tools:start (written by tools/generate_mcps.py) -->
54 servers, 161 tools.

| App (`ecs-mcp-<app>`) | Read | Write (preview, then confirm) | Danger (preview, then confirm) |
|---|---|---|---|
| `api-gateway` | `health`, `info` | – | – |
| `search-solr-indexer` | `search_products`, `autocomplete` | – | – |
| `pincode-master-service` | `get_pincode`, `serviceability` | – | – |
| `kafka-dlq-manager` | `list_dlq` | – | `replay`, `replay_dlq_batch`, `discard_dlq` |
| `mca-audit-trail-service` | `list_audit`, `verify_audit_chain` | `append_audit` | – |
| `notification-service` | `get_notification` | – | `send_notification` |
| `product-service` | `list_products`, `get_product` | `create_product`, `stage_product`, `relist_product` | `activate_product`, `retire_product` |
| `variant-matrix-service` | – | `explode_variants`, `materialize_variants` | – |
| `serial-imei-tracking-service` | `get_imei` | `ingest_imei` | – |
| `b2b-tiered-catalog-service` | `b2b_quote`, `get_b2b_tiers` | `upsert_b2b_tiers` | – |
| `component-bundle-service` | `price_bundle`, `get_bundle` | `upsert_bundle` | – |
| `cpq-rule-engine` | `evaluate_cpq`, `get_cpq_rules` | `upsert_cpq_rules` | – |
| `dynamic-schema-engine` | `validate_schema`, `list_schema_categories` | `upsert_schema_category` | – |
| `offer-promotion-service` | `list_offers` | `create_offer`, `cancel_offer` | – |
| `temporal-activation-service` | `time_travel` | – | – |
| `media-dam-service` | `health`, `get_media_asset` | – | – |
| `bulk-catalog-import-service` | `health`, `get_import_job` | – | – |
| `catalog-sync-publisher` | `health` | – | – |
| `cart-service` | `get_cart` | `add_cart_item`, `update_cart_item`, `remove_cart_item` | – |
| `checkout-service` | `get_checkout_intent` | `create_checkout_intent` | – |
| `order-orchestrator` | `list_orders`, `get_order`, `get_order_saga`, `suggest_recommendations` | – | `place_order`, `dispatch_order`, `cancel_order` |
| `dynamic-price-engine` | `calculate_price` | – | – |
| `atp-inventory-service` | `get_stock` | `lock_stock`, `unlock_stock` | `commit_stock` |
| `wms-fulfillment-service` | `list_waves_for_order` | `create_wave`, `pick_wave`, `pack_wave`, `ship_wave`, `cancel_wave` | – |
| `ondc-seller-gateway` | – | `beckn_search`, `beckn_select`, `beckn_init`, `beckn_status`, `beckn_track` | `beckn_confirm`, `beckn_cancel` |
| `carrier-logistics-service` | `check_serviceability`, `get_order_shipment`, `get_shipment` | – | `create_waybill` |
| `bopis-pickup-service` | – | `reserve_pickup`, `mark_pickup_ready`, `collect_pickup` | – |
| `ndr-returns-rma-service` | – | `create_return_rma` | `ndr_action`, `update_return_status` |
| `catalog-consumer-service` | `health` | – | – |
| `gst-tax-engine` | `compute_gst`, `split_inclusive_gst`, `eway_bill` | – | – |
| `tcs-tds-compliance-engine` | `compute_tcs_194o`, `compute_tds_194o`, `compute_gst_tcs_section52` | – | – |
| `price-book-service` | `get_price_book` | `upsert_price_book` | – |
| `subscription-emi-service` | `emi_quote` | – | – |
| `payment-gateway-service` | `payment_status`, `list_payments` | `create_bharat_qr` | `authorize_payment`, `capture_payment`, `void_payment`, `refund_payment`, `simulate_success` (lab) |
| `payment-gateway-plugins` | `health` | – | – |
| `cod-remittance-reconcile-service` | `list_unmatched_cod` | `match_cod` | – |
| `webhook-reconciliation-service` | – | – | `ingest_webhook` |
| `invoice-service` | `list_invoices`, `get_invoice`, `get_invoice_pdf` | – | `issue_invoice` |
| `general-ledger-service` | `list_journals`, `trial_balance` | – | `post_journal` |
| `dunning-service` | `dunning_schedule` | – | – |
| `customer-360-service` | `get_profile`, `get_my_profile` | `otp_start`, `otp_verify` | `upsert_profile`, `get_tax_ids` |
| `assisted-sales-service` | – | – | `create_paylink`, `get_paylink` |
| `account-hierarchy-service` | `account_tree` | `create_account` | – |
| `contact-address-service` | `autofill_address` | – | – |
| `support-ticket-service` | `list_tickets`, `get_ticket` | `create_ticket`, `update_ticket_status` | – |
| `loyalty-rewards-service` | `get_loyalty` | – | `redeem_loyalty` |
| `cart-abandonment-service` | – | `mark_abandoned` | – |
| `dpdp-compliance-service` | `list_consents`, `list_dpdp_requests` | `record_consent`, `create_dpdp_request` | `withdraw_consent`, `anonymize_customer` |
| `ecommerce-storefront-portal` | `search_store`, `check_edd` | `create_upi_qr` | – |
| `master-admin-portal` | `list_dlq`, `list_audit` | – | `replay_dlq` |
| `catalog-admin-studio` | `list_products`, `time_travel` | `ingest_imei` | – |
| `order-admin-portal` | – | `create_wave` | `place_order`, `ndr_action` |
| `billing-admin-portal` | `compute_gst`, `compute_tcs_194o` | – | `post_journal` |
| `crm-admin-portal` | `account_tree` | `otp_start`, `create_ticket`, `record_consent` | – |
<!-- tools:end -->

---

## 🧪 Development

The servers in `src/ecs_mcps/` are generated. Change `tools/generate_mcps.py`, never the generated files.

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -e ".[dev]"      # .venv/bin/python on macOS and Linux
python tools/generate_mcps.py                         # writes the servers, mcp-tools.json and the table above
python tools/sync_from_openapi.py                     # compares every tool with ../enterprise-commerce-suite/docs/openapi
ruff check .
pytest -q
```

No test needs a running suite. `mcp-tools.json` lists every tool with its arguments for other projects to check against.
