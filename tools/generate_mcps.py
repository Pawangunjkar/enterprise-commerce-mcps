from __future__ import annotations

import hashlib
import json
import keyword
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "ecs_mcps"


@dataclass(frozen=True)
class ParamSpec:
    name: str
    type: str  # "str" | "int" | "bool" | "money" | "dict" | "list_str" | "list_dict"
    required: bool
    description: str
    example: Any
    location: str = "auto"  # "auto" | "path" | "query" | "body" | "raw_body" | "local" (used by custom_body only)


@dataclass(frozen=True)
class ToolSpec:
    name: str
    method: str
    path: str
    params: tuple[ParamSpec, ...]
    summary: str
    kind: str  # "read" | "write" | "danger"
    idempotent: bool
    lab_only: bool = False
    openapi_param_aliases: tuple[tuple[str, str], ...] = ()
    custom_body: str = ""
    extra_call: str = ""  # extra keyword arguments for invoke_tool, used together with custom_body


@dataclass(frozen=True)
class AppSpec:
    module: str
    title: str
    summary: str
    tools: tuple[ToolSpec, ...] = field(default_factory=tuple)


def _p(
    name: str,
    type_: str,
    required: bool,
    description: str,
    example: Any,
    location: str = "auto",
) -> ParamSpec:
    return ParamSpec(name=name, type=type_, required=required, description=description, example=example, location=location)


# Common parameter specs reused cleanly
P_PAGE = _p("page", "int", False, "Zero-based page index.", 0, "query")
P_SIZE = _p("size", "int", False, "Number of records per page.", 20, "query")
P_PINCODE_PATH = _p("pincode", "str", True, "6-digit Indian postal pincode.", "560001", "path")
P_PINCODE_BODY = _p("pincode", "str", True, "6-digit Indian postal pincode.", "560001", "body")
P_ID_PATH = _p("id", "str", True, "Resource UUID identifier.", "00000000-0000-0000-0000-000000000001", "path")
P_SKU_BODY = _p("sku", "str", True, "Unique catalog SKU code.", "SKU-PHONE-001", "body")
P_REASON_QUERY = _p("reason", "str", False, "Audit reason for the action.", "Customer request", "query")

APPS: list[AppSpec] = [
    AppSpec(
        module="api_gateway",
        title="api-gateway",
        summary="Platform API Gateway health and info endpoints",
        tools=(
            ToolSpec("health", "GET", "/healthz", (), "Check whether the API gateway, Redis and Keycloak are up.", "read", True),
            ToolSpec("info", "GET", "/healthz", (), "Deprecated alias of health; build metadata is no longer public.", "read", True),
        ),
    ),
    AppSpec(
        module="search_solr_indexer",
        title="search-solr-indexer",
        summary="Product search with filters, and name autocomplete",
        tools=(
            ToolSpec(
                "search_products",
                "GET",
                "/api/v1/search/products",
                (
                    _p("q", "str", False, "Search keywords or Solr query text.", "wireless earbuds", "query"),
                    _p("brand", "str", False, "Filter by brand name.", "SoundLab", "query"),
                    _p("ram", "int", False, "Filter by RAM size in GB.", 8, "query"),
                    _p("color", "str", False, "Filter by product color.", "Black", "query"),
                    _p("minPrice", "money", False, "Minimum price in INR decimal string.", "1000.00", "query"),
                    _p("maxPrice", "money", False, "Maximum price in INR decimal string.", "50000.00", "query"),
                    _p("start", "int", False, "Zero-based result offset.", 0, "query"),
                    _p("rows", "int", False, "Maximum search hits to return (1..100).", 20, "query"),
                ),
                "Search indexed products with optional brand, attribute, and price filters.",
                "read",
                True,
            ),
            ToolSpec(
                "autocomplete",
                "GET",
                "/api/v1/search/autocomplete",
                (_p("q", "str", True, "Search prefix (at least 2 characters).", "mob", "query"),),
                "Suggest product names that start with the given text.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="pincode_master_service",
        title="pincode-master-service",
        summary="Indian pincode master, ODA detection, and EDD calculation",
        tools=(
            ToolSpec(
                "get_pincode",
                "GET",
                "/api/v1/pincodes/{pincode}",
                (P_PINCODE_PATH,),
                "Look up city, district, state code, and COD/ODA metadata for an Indian pincode.",
                "read",
                True,
            ),
            ToolSpec(
                "serviceability",
                "GET",
                "/api/v1/pincodes/{pincode}/serviceability",
                (
                    P_PINCODE_PATH,
                    _p("origin", "str", False, "Origin warehouse 6-digit pincode.", "110001", "query"),
                ),
                "Check delivery serviceability, ODA flag, and estimated delivery days between origin and destination.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="kafka_dlq_manager",
        title="kafka-dlq-manager",
        summary="Dead-letter queue inspection, replay, and discard operations",
        tools=(
            ToolSpec(
                "list_dlq",
                "GET",
                "/api/v1/dlq",
                (
                    _p("topic", "str", False, "Filter by original Kafka topic name.", "oms.order-placed", "query"),
                    _p("status", "str", False, "Filter by DLQ status (OPEN, REPLAYED, DISCARDED, REPLAY_FAILED).", "OPEN", "query"),
                    _p("from", "str", False, "ISO-8601 start timestamp filter.", "2026-01-01T00:00:00Z", "query"),
                    _p("to", "str", False, "ISO-8601 end timestamp filter.", "2026-12-31T23:59:59Z", "query"),
                    P_PAGE,
                    P_SIZE,
                ),
                "List captured Kafka dead-letter records for inspection and triage.",
                "read",
                True,
            ),
            ToolSpec(
                "replay",
                "POST",
                "/api/v1/dlq/{id}/replay",
                (P_ID_PATH,),
                "Replay a dead-letter Kafka record back to its original topic (requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "replay_dlq_batch",
                "POST",
                "/api/v1/dlq/replay-batch",
                (
                    _p("ids", "list_str", True, "List of DLQ UUIDs to replay (max 100).", ["00000000-0000-0000-0000-000000000001"], "body"),
                    _p("topic", "str", False, "Optional topic filter to verify matched records.", "oms.order-placed", "body"),
                ),
                "Replay a batch of dead-letter Kafka records (requires approval).",
                "danger",
                False,
            ),
            ToolSpec(
                "discard_dlq",
                "POST",
                "/api/v1/dlq/{id}/discard",
                (
                    P_ID_PATH,
                    _p("reason", "str", True, "Non-blank operational reason for discarding the DLQ record.", "Duplicate test message", "body"),
                ),
                "Permanently mark a dead-letter Kafka record as discarded (requires approval).",
                "danger",
                False,
            ),
        ),
    ),
    AppSpec(
        module="mca_audit_trail_service",
        title="mca-audit-trail-service",
        summary="MCA tamper-evident hash-chained audit trail",
        tools=(
            ToolSpec(
                "append_audit",
                "POST",
                "/api/v1/audit",
                (
                    _p("action", "str", True, "Audit action verb (e.g. UPDATE_PRICE, REPLAY).", "UPDATE_PRICE", "body"),
                    _p("resourceType", "str", True, "Resource category name.", "PRODUCT", "body"),
                    _p("resourceId", "str", True, "Identifier of the audited resource.", "SKU-1001", "body"),
                    _p("actor", "str", False, "Optional actor hint (overridden by verified JWT outside lab).", "admin-1", "body"),
                    _p("payload", "dict", False, "Optional JSON metadata payload for the audit entry.", {"field": "listPriceInr"}, "body"),
                ),
                "Append an immutable hash-chained record to the MCA audit log.",
                "write",
                False,
            ),
            ToolSpec(
                "list_audit",
                "GET",
                "/api/v1/audit",
                (
                    _p("resourceType", "str", False, "Filter by resource type.", "ORDER", "query"),
                    _p("resourceId", "str", False, "Filter by resource ID.", "ord-1", "query"),
                    _p("actor", "str", False, "Filter by actor identity.", "admin-1", "query"),
                    _p("from", "str", False, "ISO-8601 start timestamp.", "2026-01-01T00:00:00Z", "query"),
                    _p("to", "str", False, "ISO-8601 end timestamp.", "2026-12-31T23:59:59Z", "query"),
                    P_PAGE,
                    P_SIZE,
                ),
                "Query audit trail entries with optional resource, actor, and date filters.",
                "read",
                True,
            ),
            ToolSpec(
                "verify_audit_chain",
                "GET",
                "/api/v1/audit/verify",
                (
                    _p("from", "str", False, "ISO-8601 start timestamp.", "2026-01-01T00:00:00Z", "query"),
                    _p("to", "str", False, "ISO-8601 end timestamp.", "2026-12-31T23:59:59Z", "query"),
                ),
                "Verify SHA-256 hash-chain integrity across the tenant audit ledger.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="notification_service",
        title="notification-service",
        summary="WhatsApp, SMS, and email customer notifications",
        tools=(
            ToolSpec(
                "send_notification",
                "POST",
                "/api/v1/notifications",
                (
                    _p("channel", "str", True, "Delivery channel: SMS, WHATSAPP, or EMAIL.", "SMS", "body"),
                    _p("to", "str", True, "Recipient mobile number or email address.", "9000000001", "body"),
                    _p("template", "str", True, "Registered template code (e.g. ORDER_PLACED).", "ORDER_PLACED", "body"),
                    _p("params", "dict", False, "Template placeholder substitutions.", {"orderNumber": "ECS-1001"}, "body"),
                    _p("customerId", "str", False, "Customer UUID used to check DPDP marketing consent.", "00000000-0000-0000-0000-000000000010", "body"),
                ),
                "Send an SMS, WhatsApp, or email notification to a recipient (requires approval).",
                "danger",
                False,
            ),
            ToolSpec(
                "get_notification",
                "GET",
                "/api/v1/notifications/{id}",
                (P_ID_PATH,),
                "Fetch delivery status and masked metadata for a notification message ID.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="product_service",
        title="product-service",
        summary="SKU master catalog and product lifecycle management",
        tools=(
            ToolSpec(
                "list_products",
                "GET",
                "/api/v1/products",
                (
                    _p("sku", "str", False, "Filter by exact SKU code.", "SKU-PHONE-001", "query"),
                    _p("status", "str", False, "Filter by lifecycle status (DRAFT, STAGED, ACTIVE, RETIRED).", "ACTIVE", "query"),
                    _p("brand", "str", False, "Filter by brand name.", "SoundLab", "query"),
                    _p("category", "str", False, "Filter by category path prefix.", "electronics/audio", "query"),
                    _p("asOf", "str", False, "ISO-8601 effective timestamp filter.", "2026-06-01T00:00:00Z", "query"),
                    P_PAGE,
                    P_SIZE,
                    _p("sort", "str", False, "Sort field (updatedAt or name).", "updatedAt", "query"),
                ),
                "List catalog products with optional SKU, status, brand, category, and effective-date filters.",
                "read",
                True,
            ),
            ToolSpec(
                "get_product",
                "GET",
                "/api/v1/products/{id}",
                (P_ID_PATH,),
                "Fetch a single catalog product DTO by UUID.",
                "read",
                True,
            ),
            ToolSpec(
                "create_product",
                "POST",
                "/api/v1/products",
                (
                    P_SKU_BODY,
                    _p("name", "str", True, "Human-readable product title.", "Wireless Noise-Canceling Headphones", "body"),
                    _p("hsnCode", "str", False, "4, 6, or 8 digit HSN tax code.", "85183000", "body"),
                    _p("brand", "str", False, "Product brand.", "SoundLab", "body"),
                    _p("categoryPath", "str", False, "Category path in taxonomy.", "electronics/audio", "body"),
                    _p("listPriceInr", "money", False, "List price in INR decimal string.", "4999.00", "body"),
                    _p("gstSlab", "int", False, "GST tax slab percentage (0, 5, 12, 18, 28).", 18, "body"),
                    _p("publish", "bool", False, "Stage product for scheduled activation if true.", False, "body"),
                ),
                "Create or update a catalog product in DRAFT or STAGED state.",
                "write",
                False,
            ),
            ToolSpec(
                "activate_product",
                "PUT",
                "/api/v1/products/{id}/activate",
                (P_ID_PATH,),
                "Activate a DRAFT or STAGED product immediately (requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "retire_product",
                "PUT",
                "/api/v1/products/{id}/retire",
                (P_ID_PATH,),
                "Retire a catalog product from active selling (requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "stage_product",
                "PUT",
                "/api/v1/products/{id}/stage",
                (P_ID_PATH,),
                "Move a product into STAGED status awaiting activation.",
                "write",
                True,
            ),
            ToolSpec(
                "relist_product",
                "PUT",
                "/api/v1/products/{id}/relist",
                (P_ID_PATH,),
                "Relist a retired product back into DRAFT state.",
                "write",
                True,
            ),
        ),
    ),
    AppSpec(
        module="variant_matrix_service",
        title="variant-matrix-service",
        summary="SKU attribute variant explosion and materialization",
        tools=(
            ToolSpec(
                "explode_variants",
                "POST",
                "/api/v1/catalog/variants/explode",
                (
                    _p("baseSku", "str", True, "Parent base SKU prefix.", "SKU-TEE", "body"),
                    _p("axes", "list_dict", True, "Attribute axes list of {name, values}.", [{"name": "color", "values": ["Black", "Blue"]}], "body"),
                    _p("basePrice", "money", False, "Optional base price in INR decimal string.", "999.00", "body"),
                ),
                "Work out all variant SKUs of a base SKU and store them as a draft matrix (no products are created).",
                "write",
                True,
            ),
            ToolSpec(
                "materialize_variants",
                "POST",
                "/api/v1/catalog/variants/{baseSku}/materialize",
                (
                    _p("baseSku", "str", True, "Parent base SKU prefix.", "SKU-TEE", "path"),
                    _p("baseName", "str", False, "Base product title.", "Classic Cotton Tee", "body"),
                    _p("hsnCode", "str", False, "HSN tax code.", "6109", "body"),
                    _p("brand", "str", False, "Brand name.", "Nova", "body"),
                    _p("categoryPath", "str", False, "Category taxonomy path.", "apparel/tshirts", "body"),
                    _p("gstSlab", "int", False, "GST percentage slab (e.g. 5, 12, 18).", 12, "body"),
                    _p("matrix", "dict", False, "Variant matrix Request object with axes and basePrice.", {"axes": [{"name": "color", "values": ["Black"]}]}, "body"),
                ),
                "Persist and publish generated variant SKUs under a base SKU.",
                "write",
                False,
            ),
        ),
    ),
    AppSpec(
        module="serial_imei_tracking_service",
        title="serial-imei-tracking-service",
        summary="Luhn-validated device IMEI and serial tracking",
        tools=(
            ToolSpec(
                "ingest_imei",
                "POST",
                "/api/v1/imei/ingest",
                (
                    P_SKU_BODY,
                    _p("imei1", "str", True, "Primary 15-digit Luhn-valid IMEI.", "356938035643809", "body"),
                    _p("imei2", "str", False, "Optional secondary dual-SIM IMEI.", "356938035643817", "body"),
                    _p("serial", "str", False, "Manufacturer hardware serial number.", "SN-0001", "body"),
                ),
                "Register an electronics unit's IMEI and serial number against a SKU.",
                "write",
                False,
            ),
            ToolSpec(
                "get_imei",
                "GET",
                "/api/v1/imei/{imei}",
                (_p("imei", "str", True, "15-digit IMEI to look up.", "356938035643809", "path"),),
                "Look up lifecycle status and order linkage for a device IMEI.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="b2b_tiered_catalog_service",
        title="b2b-tiered-catalog-service",
        summary="B2B volume tier pricing and MOQ quotes",
        tools=(
            ToolSpec(
                "b2b_quote",
                "POST",
                "/api/v1/catalog/b2b/quote",
                (
                    P_SKU_BODY,
                    _p("qty", "int", True, "Requested order quantity.", 25, "body"),
                    _p("accountId", "str", False, "Optional B2B account UUID.", "00000000-0000-0000-0000-000000000010", "body"),
                    _p("moq", "int", False, "Lab-only override MOQ.", None, "body"),
                    _p("tiers", "list_dict", False, "Lab-only tier overrides.", None, "body"),
                ),
                "Compute volume-tiered unit price and MOQ eligibility for a B2B SKU.",
                "read",
                True,
            ),
            ToolSpec(
                "get_b2b_tiers",
                "GET",
                "/api/v1/catalog/b2b/tiers",
                (_p("sku", "str", True, "Catalog SKU code.", "SKU-PHONE-001", "query"),),
                "List configured B2B quantity discount tiers for a SKU.",
                "read",
                True,
            ),
            ToolSpec(
                "upsert_b2b_tiers",
                "POST",
                "/api/v1/catalog/b2b/tiers",
                (
                    P_SKU_BODY,
                    _p("moq", "int", True, "Minimum order quantity (at least 1).", 10, "body"),
                    _p("tiers", "list_dict", True, "Tiers as {minQty, unitPrice}; prices as decimal strings.", [{"minQty": 10, "unitPrice": "899.00"}], "body"),
                    _p("accountTier", "str", False, "Account tier the prices apply to; default STANDARD.", "GOLD", "body"),
                    _p("validFrom", "str", False, "ISO-8601 start of validity.", "2026-01-01T00:00:00Z", "body"),
                    _p("validTo", "str", False, "ISO-8601 end of validity.", "2026-12-31T23:59:59Z", "body"),
                ),
                "Create or update B2B volume pricing tiers for a SKU.",
                "write",
                False,
            ),
        ),
    ),
    AppSpec(
        module="component_bundle_service",
        title="component-bundle-service",
        summary="Bill-of-materials bundle definitions and pricing",
        tools=(
            ToolSpec(
                "price_bundle",
                "POST",
                "/api/v1/catalog/bundles/price",
                (
                    _p("bundleSku", "str", False, "Stored bundle SKU to price from catalog.", "BND-WFH-01", "body"),
                    _p("components", "list_dict", False, "Lab-only component price list.", None, "body"),
                    _p("bundleDiscountPct", "money", False, "Lab-only bundle discount percentage.", None, "body"),
                ),
                "Calculate combined component pricing and bundle discount without side effects.",
                "read",
                True,
            ),
            ToolSpec(
                "upsert_bundle",
                "POST",
                "/api/v1/catalog/bundles",
                (
                    _p("bundleSku", "str", True, "Bundle SKU identifier.", "BND-WFH-01", "body"),
                    _p("components", "list_dict", True, "Component items with sku and qty.", [{"sku": "SKU-MON-1", "qty": 1}], "body"),
                    _p("bundleDiscountPct", "money", False, "Bundle discount percentage (0..90).", "10.00", "body"),
                ),
                "Create or replace a BOM bundle definition and discount percentage.",
                "write",
                False,
            ),
            ToolSpec(
                "get_bundle",
                "GET",
                "/api/v1/catalog/bundles/{bundleSku}",
                (_p("bundleSku", "str", True, "Bundle SKU identifier.", "BND-WFH-01", "path"),),
                "Fetch a stored bundle definition and component breakdown.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="cpq_rule_engine",
        title="cpq-rule-engine",
        summary="Configure-price-quote compatibility rules and evaluation",
        tools=(
            ToolSpec(
                "evaluate_cpq",
                "POST",
                "/api/v1/catalog/cpq/evaluate",
                (
                    _p("parentSku", "str", True, "Parent configurable product SKU.", "SKU-LAPTOP-1", "body"),
                    _p("selected", "list_str", False, "Selected child option SKUs.", ["RAM-32G", "SSD-1TB"], "body"),
                    _p("rules", "list_dict", False, "Lab-only inline compatibility rules.", None, "body"),
                ),
                "Evaluate CPQ compatibility rules for a parent SKU and selected options.",
                "read",
                True,
            ),
            ToolSpec(
                "upsert_cpq_rules",
                "POST",
                "/api/v1/catalog/cpq/rules",
                (
                    _p("parentSku", "str", True, "Parent configurable SKU.", "SKU-LAPTOP-1", "body"),
                    _p("rules", "list_dict", True, "Compatibility rule entries (ALLOW/EXCLUDE).", [{"childSku": "RAM-32G", "ruleType": "ALLOW"}], "body"),
                ),
                "Store ALLOW or EXCLUDE compatibility rules for a parent SKU.",
                "write",
                False,
            ),
            ToolSpec(
                "get_cpq_rules",
                "GET",
                "/api/v1/catalog/cpq/rules/{parentSku}",
                (_p("parentSku", "str", True, "Parent configurable SKU.", "SKU-LAPTOP-1", "path"),),
                "List configured CPQ compatibility rules for a parent SKU.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="dynamic_schema_engine",
        title="dynamic-schema-engine",
        summary="JSON Schema Draft-07 category attribute management and validation",
        tools=(
            ToolSpec(
                "validate_schema",
                "POST",
                "/api/v1/catalog/schema/validate",
                (
                    _p("instance", "dict", True, "Attribute JSON document to validate.", {"ramGb": 16}, "body"),
                    _p("categoryPath", "str", False, "Stored category path whose schema applies.", "electronics/laptop", "body"),
                    _p("schema", "dict", False, "Lab-only inline JSON Schema.", None, "body"),
                ),
                "Validate product attributes against a stored category JSON Schema.",
                "read",
                True,
            ),
            ToolSpec(
                "list_schema_categories",
                "GET",
                "/api/v1/catalog/schema/categories",
                (_p("categoryPath", "str", True, "Category taxonomy path to fetch schema for.", "electronics/laptop", "query"),),
                "Fetch the registered JSON Schema for a catalog category path.",
                "read",
                True,
            ),
            ToolSpec(
                "upsert_schema_category",
                "POST",
                "/api/v1/catalog/schema/categories",
                (
                    _p("categoryPath", "str", True, "Category path identifier.", "electronics/laptop", "body"),
                    _p("schema", "dict", True, "JSON Schema Draft-07 object.", {"type": "object"}, "body"),
                ),
                "Register or update a JSON Schema for a catalog category path.",
                "write",
                False,
            ),
        ),
    ),
    AppSpec(
        module="offer_promotion_service",
        title="offer-promotion-service",
        summary="Festival, seasonal, and coupon offer management",
        tools=(
            ToolSpec(
                "create_offer",
                "POST",
                "/api/v1/offers",
                (
                    _p("offerCode", "str", True, "Unique promotional code.", "SAVE10", "body"),
                    _p("discountKind", "str", True, "Discount type: PERCENT or FLAT.", "PERCENT", "body"),
                    _p("discountValue", "money", True, "Discount percentage (<=90) or flat INR amount.", "10.00", "body"),
                    _p("offerType", "str", False, "Offer classification (COUPON, FESTIVAL).", "COUPON", "body"),
                    _p("validFrom", "str", False, "ISO-8601 activation start timestamp.", "2026-01-01T00:00:00Z", "body"),
                    _p("validTo", "str", False, "ISO-8601 expiration timestamp.", "2026-12-31T23:59:59Z", "body"),
                    _p("sku", "str", False, "Optional target SKU.", "SKU-PHONE-001", "body"),
                    _p("productId", "str", False, "Optional target product UUID.", None, "body"),
                    _p("categoryPath", "str", False, "Optional target category path.", "electronics", "body"),
                    _p("maxUses", "int", False, "Optional redemption cap.", 1000, "body"),
                ),
                "Create a promotional offer or coupon campaign.",
                "write",
                False,
            ),
            ToolSpec(
                "list_offers",
                "GET",
                "/api/v1/offers",
                (
                    _p("status", "str", False, "SCHEDULED, ACTIVE, EXPIRED or CANCELLED.", "ACTIVE", "query"),
                    _p("sku", "str", False, "Only offers limited to this SKU.", "SKU-PHONE-001", "query"),
                    _p("offerCode", "str", False, "Exact offer code.", "SAVE10", "query"),
                    _p("asOf", "str", False, "ISO-8601 time at which the offer must be valid.", "2026-06-01T00:00:00Z", "query"),
                    P_PAGE,
                    P_SIZE,
                ),
                "List promotional offers, newest first.",
                "read",
                True,
            ),
            ToolSpec(
                "cancel_offer",
                "PUT",
                "/api/v1/offers/{id}/cancel",
                (P_ID_PATH,),
                "Cancel an active or scheduled promotional offer.",
                "write",
                True,
            ),
        ),
    ),
    AppSpec(
        module="temporal_activation_service",
        title="temporal-activation-service",
        summary="Time-travel catalog and offer preview",
        tools=(
            ToolSpec(
                "time_travel",
                "GET",
                "/api/v1/catalog/time-travel",
                (_p("asOf", "str", True, "ISO-8601 point-in-time timestamp.", "2026-06-15T12:00:00Z", "query"),),
                "Preview active products, offers, and Solr filter state at a target timestamp.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="media_dam_service",
        title="media-dam-service",
        summary="Digital asset metadata lookup and health checks",
        tools=(
            ToolSpec("health", "GET", "/healthz", (), "Check the API gateway; media DAM has no public endpoint of its own to probe.", "read", True),
            ToolSpec(
                "get_media_asset",
                "GET",
                "/api/v1/catalog/media/{id}",
                (P_ID_PATH,),
                "Fetch uploaded media asset dimensions, MIME type, and pre-signed URLs.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="bulk_catalog_import_service",
        title="bulk-catalog-import-service",
        summary="Bulk catalog CSV import job inspection and health checks",
        tools=(
            ToolSpec("health", "GET", "/healthz", (), "Check the API gateway; bulk catalog import has no public endpoint of its own to probe.", "read", True),
            ToolSpec(
                "get_import_job",
                "GET",
                "/api/v1/catalog/imports/{jobId}",
                (_p("jobId", "str", True, "Bulk import job UUID.", "00000000-0000-0000-0000-000000000001", "path"),),
                "Inspect status, processed row counts, and validation errors for a bulk import job.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="catalog_sync_publisher",
        title="catalog-sync-publisher",
        summary="Transactional outbox catalog sync publisher",
        tools=(
            ToolSpec("health", "GET", "/healthz", (), "Check the API gateway; catalog sync publisher has no public endpoint of its own to probe.", "read", True),
        ),
    ),
    AppSpec(
        module="cart_service",
        title="cart-service",
        summary="Redis-backed shopping cart items and priced cart totals",
        tools=(
            ToolSpec(
                "get_cart",
                "GET",
                "/api/v1/carts/{cartId}",
                (_p("cartId", "str", True, "Cart identifier.", "cart-1001", "path"),),
                "Fetch cart items with server-computed effective pricing.",
                "read",
                True,
            ),
            ToolSpec(
                "add_cart_item",
                "POST",
                "/api/v1/carts/{cartId}/items",
                (
                    _p("cartId", "str", True, "Cart identifier.", "cart-1001", "path"),
                    P_SKU_BODY,
                    _p("qty", "int", True, "Quantity to add (1..99).", 1, "body"),
                ),
                "Add a SKU line to a shopping cart (pricing is resolved server-side).",
                "write",
                False,
            ),
            ToolSpec(
                "update_cart_item",
                "PUT",
                "/api/v1/carts/{cartId}/items/{sku}",
                (
                    _p("cartId", "str", True, "Cart identifier.", "cart-1001", "path"),
                    _p("sku", "str", True, "SKU code to update.", "SKU-PHONE-001", "path"),
                    _p("qty", "int", True, "New quantity, 0 to 99; 0 removes the line.", 2, "body"),
                ),
                "Update the quantity of an existing cart line item.",
                "write",
                True,
            ),
            ToolSpec(
                "remove_cart_item",
                "DELETE",
                "/api/v1/carts/{cartId}/items/{sku}",
                (
                    _p("cartId", "str", True, "Cart identifier.", "cart-1001", "path"),
                    _p("sku", "str", True, "SKU code to remove from the cart.", "SKU-PHONE-001", "path"),
                ),
                "Remove a SKU line from a shopping cart.",
                "write",
                True,
            ),
        ),
    ),
    AppSpec(
        module="checkout_service",
        title="checkout-service",
        summary="Checkout intent validation and COD ceiling checks",
        tools=(
            ToolSpec(
                "create_checkout_intent",
                "POST",
                "/api/v1/checkout/intent",
                (
                    _p("cartId", "str", True, "Shopping cart identifier.", "cart-1001", "body"),
                    P_PINCODE_BODY,
                    _p("paymentMode", "str", True, "Payment mode (UPI, CARD, NETBANKING, COD).", "UPI", "body"),
                    _p("gstin", "str", False, "Optional buyer B2B 15-character GSTIN.", "27ABCDE1234F1Z0", "body"),
                ),
                "Create a checkout intent after validating pincode and COD rules against cart totals.",
                "write",
                False,
            ),
            ToolSpec(
                "get_checkout_intent",
                "GET",
                "/api/v1/checkout/{checkoutId}",
                (_p("checkoutId", "str", True, "Checkout intent UUID.", "00000000-0000-0000-0000-000000000001", "path"),),
                "Retrieve an active checkout intent from Redis.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="order_orchestrator",
        title="order-orchestrator",
        summary="Distributed checkout saga, order lifecycle, and merchandising recommendations",
        tools=(
            ToolSpec(
                "place_order",
                "POST",
                "/api/v1/orders",
                (
                    _p("cartId", "str", True, "Cart identifier containing line items.", "cart-1001", "body"),
                    P_PINCODE_BODY,
                    _p("paymentMode", "str", True, "Payment mode (UPI, CARD, NETBANKING, COD).", "UPI", "body"),
                    _p("lines", "list_dict", False, "Optional explicit line items [{sku, qty}].", [{"sku": "SKU-PHONE-001", "qty": 1}], "body"),
                    _p("checkoutId", "str", False, "Optional checkout intent ID.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("addressLine", "str", False, "Delivery address, at most 512 characters.", "12 MG Road, Bengaluru", "body"),
                    _p("buyerGstin", "str", False, "Buyer GSTIN for a B2B tax invoice.", None, "body"),
                ),
                "Place an order through the checkout saga (the suite sets prices and taxes; requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "list_orders",
                "GET",
                "/api/v1/orders",
                (
                    _p("customer", "str", False, "'me' for the caller's own orders; 'all' for the whole tenant (OMS_ADMIN only).", "me", "query"),
                    P_PAGE,
                    P_SIZE,
                ),
                "List orders for the current buyer or admin view with pagination.",
                "read",
                True,
            ),
            ToolSpec(
                "get_order",
                "GET",
                "/api/v1/orders/{id}",
                (P_ID_PATH,),
                "Fetch a single order view with per-line tax breakdown.",
                "read",
                True,
            ),
            ToolSpec(
                "dispatch_order",
                "POST",
                "/api/v1/orders/{id}/dispatch",
                (P_ID_PATH,),
                "Dispatch an order: takes the stock out, captures the authorised payment and issues the invoice (requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "cancel_order",
                "POST",
                "/api/v1/orders/{id}/cancel",
                (
                    P_ID_PATH,
                    _p("reason", "str", False, "Optional cancellation reason.", "Customer cancelled before dispatch", "body"),
                ),
                "Cancel an un-dispatched order and compensate stock, payment, and WMS wave (requires approval).",
                "danger",
                True,
                custom_body="body = {'reason': reason} if reason is not None else None",
            ),
            ToolSpec(
                "get_order_saga",
                "GET",
                "/api/v1/orders/{id}/saga",
                (P_ID_PATH,),
                "Show each checkout step of an order and where it failed (OMS_ADMIN).",
                "read",
                True,
            ),
            ToolSpec(
                "suggest_recommendations",
                "POST",
                "/api/v1/recommendations",
                (
                    _p("skus", "list_str", True, "SKUs currently in cart.", ["SKU-PHONE-001"], "body"),
                    _p("customerId", "str", False, "Optional customer identifier.", "buyer-1", "body"),
                    _p("limit", "int", False, "Maximum suggestions (1..12).", 5, "body"),
                ),
                "Compute cross-sell and up-sell merchandising suggestions for cart SKUs.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="dynamic_price_engine",
        title="dynamic-price-engine",
        summary="Server-side real-time price and offer calculation",
        tools=(
            ToolSpec(
                "calculate_price",
                "POST",
                "/api/v1/prices/calculate",
                (
                    P_SKU_BODY,
                    _p("qty", "int", False, "Line quantity (1..99).", 1, "body"),
                    _p("offerCodes", "list_str", False, "Optional promotional coupon codes.", ["SAVE10"], "body"),
                    _p("redeemLoyalty", "bool", False, "Whether to apply eligible loyalty discount.", False, "body"),
                ),
                "Calculate effective unit and line price server-side from price book, offers, and loyalty.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="atp_inventory_service",
        title="atp-inventory-service",
        summary="Available-to-promise Postgres stock locking, commit, and release",
        tools=(
            ToolSpec(
                "lock_stock",
                "POST",
                "/api/v1/inventory/lock",
                (
                    P_SKU_BODY,
                    _p("orderId", "str", False, "Order UUID associated with the reservation.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("qty", "int", True, "Quantity to reserve (1..99).", 1, "body"),
                    _p("warehouse", "str", False, "Warehouse code.", "NDC-HR", "body"),
                    _p("holdMinutes", "int", False, "How long to hold the stock; default 15 minutes.", 15, "body"),
                ),
                "Reserve stock directly. Not needed before place_order, which reserves its own stock.",
                "write",
                False,
            ),
            ToolSpec(
                "unlock_stock",
                "POST",
                "/api/v1/inventory/unlock",
                (
                    _p("reservationId", "str", False, "Reservation to release.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("orderId", "str", False, "Release everything this order still holds.", None, "body"),
                ),
                "Release an existing inventory reservation back to available stock.",
                "write",
                True,
            ),
            ToolSpec(
                "commit_stock",
                "POST",
                "/api/v1/inventory/commit",
                (
                    _p("orderId", "str", False, "Commit every reservation of this order.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("reservationId", "str", False, "Commit one reservation.", None, "body"),
                ),
                "Take reserved stock out for good. dispatch_order does this itself.",
                "danger",
                True,
            ),
            ToolSpec(
                "get_stock",
                "GET",
                "/api/v1/inventory/stock/{sku}",
                (
                    _p("sku", "str", True, "Catalog SKU code.", "SKU-PHONE-001", "path"),
                    _p("warehouse", "str", False, "Warehouse code; default is the main warehouse.", "NDC-HR", "query"),
                ),
                "Check how many units of a SKU can still be promised.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="wms_fulfillment_service",
        title="wms-fulfillment-service",
        summary="Warehouse pick, pack, ship, and cancel wave workflows",
        tools=(
            ToolSpec(
                "create_wave",
                "POST",
                "/api/v1/wms/waves",
                (
                    _p("orderId", "str", True, "Order UUID the wave ships.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("lines", "list_dict", True, "Pick lines as {sku, bin, qty}.", [{"sku": "SKU-PHONE-001", "bin": "A-01", "qty": 1}], "body"),
                    _p("warehouse", "str", False, "Warehouse code.", "NDC-HR", "body"),
                    _p("originPincode", "str", False, "Warehouse pincode.", "122001", "body"),
                    _p("destinationPincode", "str", False, "Delivery pincode.", "560001", "body"),
                ),
                "Release a warehouse pick wave. place_order already creates one for its order.",
                "write",
                False,
            ),
            ToolSpec(
                "list_waves_for_order",
                "GET",
                "/api/v1/wms/waves",
                (_p("orderId", "str", True, "Order UUID.", "00000000-0000-0000-0000-000000000001", "query"),),
                "List the pick waves of an order and their status.",
                "read",
                True,
            ),
            ToolSpec(
                "pick_wave",
                "POST",
                "/api/v1/wms/waves/{waveId}/pick",
                (_p("waveId", "str", True, "WMS wave UUID.", "00000000-0000-0000-0000-000000000001", "path"),),
                "Mark a released WMS wave as PICKED.",
                "write",
                True,
            ),
            ToolSpec(
                "pack_wave",
                "POST",
                "/api/v1/wms/waves/{waveId}/pack",
                (_p("waveId", "str", True, "WMS wave UUID.", "00000000-0000-0000-0000-000000000001", "path"),),
                "Mark a picked WMS wave as PACKED.",
                "write",
                True,
            ),
            ToolSpec(
                "ship_wave",
                "POST",
                "/api/v1/wms/waves/{waveId}/ship",
                (
                    _p("waveId", "str", True, "WMS wave UUID.", "00000000-0000-0000-0000-000000000001", "path"),
                    _p("carrier", "str", False, "Carrier code.", "LAB", "body"),
                    _p("awb", "str", False, "AWB number from create_waybill.", "LAB-123456", "body"),
                    _p("originPincode", "str", False, "Warehouse pincode.", "122001", "body"),
                    _p("destinationPincode", "str", False, "Delivery pincode.", "560001", "body"),
                ),
                "Mark a packed WMS wave as SHIPPED. Payment capture starts from create_waybill or dispatch_order, not from here.",
                "write",
                True,
            ),
            ToolSpec(
                "cancel_wave",
                "POST",
                "/api/v1/wms/waves/{waveId}/cancel",
                (_p("waveId", "str", True, "WMS wave UUID.", "00000000-0000-0000-0000-000000000001", "path"),),
                "Cancel an unshipped WMS wave.",
                "write",
                True,
            ),
        ),
    ),
    AppSpec(
        module="ondc_seller_gateway",
        title="ondc-seller-gateway",
        summary="ONDC Beckn seller protocol endpoints",
        tools=(
            ToolSpec(
                "beckn_search",
                "POST",
                "/ondc/search",
                (_p("payload", "dict", True, "Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.", {"context": {"domain": "ONDC:RET10", "action": "search"}, "message": {}}, "local"),),
                "Send a signed Beckn search; the catalogue arrives at bap_uri as on_search.",
                "write",
                False,
                custom_body="body = payload",
                extra_call="beckn_signed=True",
            ),
            ToolSpec(
                "beckn_select",
                "POST",
                "/ondc/select",
                (_p("payload", "dict", True, "Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.", {"context": {"domain": "ONDC:RET10", "action": "select"}, "message": {}}, "local"),),
                "Ask for a quote for the given items; the answer arrives as on_select.",
                "write",
                False,
                custom_body="body = payload",
                extra_call="beckn_signed=True",
            ),
            ToolSpec(
                "beckn_init",
                "POST",
                "/ondc/init",
                (_p("payload", "dict", True, "Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.", {"context": {"domain": "ONDC:RET10", "action": "init"}, "message": {}}, "local"),),
                "Ask for a final quote with delivery details; the answer arrives as on_init.",
                "write",
                False,
                custom_body="body = payload",
                extra_call="beckn_signed=True",
            ),
            ToolSpec(
                "beckn_confirm",
                "POST",
                "/ondc/confirm",
                (_p("payload", "dict", True, "Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.", {"context": {"domain": "ONDC:RET10", "action": "confirm"}, "message": {}}, "local"),),
                "Place a real order for an ONDC buyer, cash on delivery only (requires approval).",
                "danger",
                True,
                custom_body="body = payload",
                extra_call="beckn_signed=True",
            ),
            ToolSpec(
                "beckn_status",
                "POST",
                "/ondc/status",
                (_p("payload", "dict", True, "Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.", {"context": {"domain": "ONDC:RET10", "action": "status"}, "message": {}}, "local"),),
                "Ask for the state of an ONDC order; the answer arrives as on_status.",
                "write",
                True,
                custom_body="body = payload",
                extra_call="beckn_signed=True",
            ),
            ToolSpec(
                "beckn_track",
                "POST",
                "/ondc/track",
                (_p("payload", "dict", True, "Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.", {"context": {"domain": "ONDC:RET10", "action": "track"}, "message": {}}, "local"),),
                "Ask for the courier tracking of an ONDC order; the answer arrives as on_track.",
                "write",
                True,
                custom_body="body = payload",
                extra_call="beckn_signed=True",
            ),
            ToolSpec(
                "beckn_cancel",
                "POST",
                "/ondc/cancel",
                (_p("payload", "dict", True, "Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.", {"context": {"domain": "ONDC:RET10", "action": "cancel"}, "message": {}}, "local"),),
                "Cancel an ONDC order that has not been dispatched (requires approval).",
                "danger",
                True,
                custom_body="body = payload",
                extra_call="beckn_signed=True",
            ),
        ),
    ),
    AppSpec(
        module="carrier_logistics_service",
        title="carrier-logistics-service",
        summary="Delhivery, Shiprocket, BlueDart, and lab carrier waybills & tracking",
        tools=(
            ToolSpec(
                "check_serviceability",
                "POST",
                "/api/v1/logistics/{carrier}/serviceability",
                (
                    _p("carrier", "str", True, "Carrier code (LAB, BLUEDART, DELHIVERY, SHIPROCKET).", "LAB", "path"),
                    _p("originPincode", "str", False, "Origin warehouse 6-digit pincode.", "110001", "body"),
                    _p("destinationPincode", "str", False, "Destination 6-digit pincode.", "560001", "body"),
                    _p("weightKg", "money", False, "Parcel weight in kg decimal string.", "1.50", "body"),
                    _p("declaredValueInr", "money", False, "Declared shipment value in INR decimal string.", "2500.00", "body"),
                    _p("cod", "bool", False, "Whether Cash-on-Delivery is requested.", False, "body"),
                ),
                "Check courier serviceability, ODA surcharge, and transit estimate for a carrier.",
                "read",
                True,
            ),
            ToolSpec(
                "create_waybill",
                "POST",
                "/api/v1/logistics/{carrier}/waybills",
                (
                    _p("carrier", "str", True, "Carrier code (LAB, BLUEDART, DELHIVERY, SHIPROCKET).", "LAB", "path"),
                    _p("orderId", "str", False, "Order UUID for shipment creation.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("consigneeName", "str", False, "Recipient full name.", "Asha Rao", "body"),
                    _p("consigneeMobile", "str", False, "Recipient 10-digit Indian mobile.", "9000000001", "body"),
                    _p("destinationPincode", "str", False, "Destination 6-digit pincode.", "560001", "body"),
                    _p("destinationAddress", "str", False, "Delivery street address.", "12 MG Road, Bengaluru", "body"),
                    _p("weightKg", "money", False, "Parcel weight in kg decimal string.", "1.20", "body"),
                    _p("collectableInr", "money", False, "COD collectable INR amount.", "0.00", "body"),
                    _p("cod", "bool", False, "Cash-on-Delivery flag.", False, "body"),
                ),
                "Generate an AWB waybill, shipping label PDF, and emit shipment-created (requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "get_order_shipment",
                "GET",
                "/api/v1/logistics/orders/{orderId}/shipment",
                (_p("orderId", "str", True, "Order UUID.", "00000000-0000-0000-0000-000000000001", "path"),),
                "Fetch the shipment of an order with its tracking events.",
                "read",
                True,
            ),
            ToolSpec(
                "get_shipment",
                "GET",
                "/api/v1/logistics/shipments/{awb}",
                (_p("awb", "str", True, "Carrier Air Waybill number.", "LAB-123456", "path"),),
                "Fetch shipment status and timeline events by AWB.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="bopis_pickup_service",
        title="bopis-pickup-service",
        summary="Buy-online-pick-up-in-store hub reservations and collection",
        tools=(
            ToolSpec(
                "reserve_pickup",
                "POST",
                "/api/v1/bopis/reservations",
                (
                    _p("orderId", "str", True, "Order UUID.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("hub", "str", True, "Pickup hub code.", "HUB-BLR-01", "body"),
                    P_SKU_BODY,
                    _p("qty", "int", True, "Quantity to hold at hub.", 1, "body"),
                    _p("recipientPhone", "str", False, "Optional pickup notification phone.", "9000000001", "body"),
                ),
                "Reserve inventory at a BOPIS pickup hub and generate a hashed pickup code.",
                "write",
                False,
            ),
            ToolSpec(
                "mark_pickup_ready",
                "POST",
                "/api/v1/bopis/reservations/{id}/ready",
                (P_ID_PATH,),
                "Mark a store pickup reservation as READY.",
                "write",
                True,
            ),
            ToolSpec(
                "collect_pickup",
                "POST",
                "/api/v1/bopis/reservations/{id}/collect",
                (
                    P_ID_PATH,
                    _p("code", "str", True, "6-digit pickup code the customer shows.", "123456", "body"),
                ),
                "Verify the customer pickup code and complete BOPIS order collection.",
                "write",
                False,
            ),
        ),
    ),
    AppSpec(
        module="ndr_returns_rma_service",
        title="ndr-returns-rma-service",
        summary="NDR delivery reattempt/RTO actions and Returns RMA workflow",
        tools=(
            ToolSpec(
                "ndr_action",
                "POST",
                "/api/v1/ndr/{awb}/action",
                (
                    _p("awb", "str", True, "Shipment Air Waybill.", "LAB-123456", "path"),
                    _p("action", "str", True, "REATTEMPT, CHANGE_ADDRESS, CHANGE_PHONE or RTO (RTO needs OMS_ADMIN and a reason).", "REATTEMPT", "query"),
                    _p("reason", "str", False, "Reason note (required for RTO).", "Customer unreachable", "query"),
                ),
                "Record an NDR resolution such as REATTEMPT or RTO (requires approval).",
                "danger",
                False,
            ),
            ToolSpec(
                "create_return_rma",
                "POST",
                "/api/v1/ndr/returns",
                (
                    _p("orderId", "str", True, "Delivered order UUID.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("sku", "str", True, "Returned SKU.", "SKU-PHONE-001", "body"),
                    _p("reason", "str", True, "Return reason description.", "Defective screen", "body"),
                    _p("refundAmountInr", "money", False, "Staff only: agree a smaller refund. The suite works out the amount that was paid.", None, "body"),
                    _p("qty", "int", False, "Quantity returned.", 1, "body"),
                    _p("imei", "str", False, "Optional 15-digit device IMEI.", "356938035643809", "body"),
                ),
                "Ask to return a delivered order line. Delivery date and refund come from the order, not from this call.",
                "write",
                False,
            ),
            ToolSpec(
                "update_return_status",
                "POST",
                "/api/v1/ndr/returns/{id}/status",
                (
                    P_ID_PATH,
                    _p("status", "str", True, "APPROVED, REJECTED, PICKUP_SCHEDULED, RECEIVED, QC_PASSED, QC_FAILED or REFUNDED.", "QC_PASSED", "body"),
                    _p("qcNotes", "str", False, "Warehouse QC inspection notes.", "Verified intact", "body"),
                ),
                "Advance Return RMA status; QC_PASSED triggers payment refund and ATP restock (requires approval).",
                "danger",
                False,
            ),
        ),
    ),
    AppSpec(
        module="catalog_consumer_service",
        title="catalog-consumer-service",
        summary="OMS local catalog SKU replica health checks",
        tools=(
            ToolSpec("health", "GET", "/healthz", (), "Check the API gateway; catalog consumer replica has no public endpoint of its own to probe.", "read", True),
        ),
    ),
    AppSpec(
        module="gst_tax_engine",
        title="gst-tax-engine",
        summary="Indian GST CGST/SGST vs IGST calculation and e-way bill checks",
        tools=(
            ToolSpec(
                "compute_gst",
                "POST",
                "/api/v1/gst/compute",
                (
                    _p("taxable", "money", False, "Tax-exclusive taxable amount in INR decimal string.", "1000.00", "body"),
                    _p("inclusiveAmount", "money", False, "Tax-inclusive amount in INR decimal string.", None, "body"),
                    _p("slab", "int", False, "GST slab percentage (0, 5, 12, 18, 28).", 18, "body"),
                    _p("originState", "str", False, "2-letter seller state code (e.g. HR, KA, TS).", "HR", "body"),
                    _p("destState", "str", False, "2-letter buyer state code (e.g. MH, DL).", "MH", "body"),
                    _p("hsn", "str", False, "Optional HSN code used to derive slab.", "8517", "body"),
                ),
                "Compute CGST/SGST or IGST tax split from taxable or inclusive INR amount.",
                "read",
                True,
            ),
            ToolSpec(
                "split_inclusive_gst",
                "POST",
                "/api/v1/gst/split-inclusive",
                (
                    _p("inclusiveAmount", "money", False, "Tax-inclusive gross INR amount.", "1180.00", "body"),
                    _p("slab", "int", False, "GST slab percentage.", 18, "body"),
                    _p("originState", "str", False, "2-letter origin state code.", "KA", "body"),
                    _p("destState", "str", False, "2-letter destination state code.", "KA", "body"),
                    _p("hsn", "str", False, "Optional HSN code.", "8517", "body"),
                ),
                "Back-calculate taxable value and GST components from a tax-inclusive gross total.",
                "read",
                True,
            ),
            ToolSpec(
                "eway_bill",
                "POST",
                "/api/v1/gst/eway-bill",
                (
                    _p("consignmentValue", "money", False, "Tax-inclusive consignment value in INR decimal string.", "55000.00", "body"),
                    _p("taxable", "money", False, "Taxable value if consignmentValue omitted.", None, "body"),
                    _p("slab", "int", False, "GST slab percentage.", 18, "body"),
                    _p("originState", "str", False, "2-letter origin state code.", "HR", "body"),
                    _p("destState", "str", False, "2-letter destination state code.", "MH", "body"),
                    _p("hsn", "str", False, "Optional HSN code.", "8517", "body"),
                ),
                "Determine whether an Indian GST e-way bill is required for the consignment.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="tcs_tds_compliance_engine",
        title="tcs-tds-compliance-engine",
        summary="Section 194-O TDS and GST Section 52 TCS tax computations",
        tools=(
            ToolSpec(
                "compute_tcs_194o",
                "POST",
                "/api/v1/tcs/194o",
                (
                    _p("gmv", "money", True, "Gross sales value of the seller in INR.", "10000.00", "body"),
                ),
                "Deprecated alias of compute_tds_194o.",
                "read",
                True,
            ),
            ToolSpec(
                "compute_tds_194o",
                "POST",
                "/api/v1/tds/194o",
                (
                    _p("gmv", "money", True, "Gross sales value of the seller in INR.", "10000.00", "body"),
                ),
                "Calculate income-tax TDS under section 194-O at the configured rate.",
                "read",
                True,
            ),
            ToolSpec(
                "compute_gst_tcs_section52",
                "POST",
                "/api/v1/tcs/gst-section52",
                (
                    _p("netTaxableValue", "money", True, "Net taxable supplies in INR.", "10000.00", "body"),
                    _p("originState", "str", False, "2-letter seller state code.", "HR", "body"),
                    _p("destState", "str", False, "2-letter buyer state code.", "MH", "body"),
                ),
                "Calculate GST TCS under section 52 at the configured rate, split CGST/SGST or IGST.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="price_book_service",
        title="price-book-service",
        summary="SKU base price book lookup and updates",
        tools=(
            ToolSpec(
                "get_price_book",
                "GET",
                "/api/v1/price-books/{sku}",
                (
                    _p("sku", "str", True, "Catalog SKU code.", "SKU-PHONE-001", "path"),
                    _p("channel", "str", False, "Sales channel (D2C, B2B).", "D2C", "query"),
                ),
                "Look up active MRP and effective price book entry for a SKU.",
                "read",
                True,
            ),
            ToolSpec(
                "upsert_price_book",
                "PUT",
                "/api/v1/price-books/{sku}",
                (
                    _p("sku", "str", True, "Catalog SKU code.", "SKU-PHONE-001", "path"),
                    _p("mrp", "money", True, "Maximum retail price in INR decimal string.", "19999.00", "body"),
                    _p("price", "money", True, "Selling price in INR decimal string.", "17999.00", "body"),
                    _p("channel", "str", False, "Sales channel (D2C, B2B).", "D2C", "body"),
                ),
                "Create or update a SKU price book entry for a sales channel.",
                "write",
                True,
            ),
        ),
    ),
    AppSpec(
        module="subscription_emi_service",
        title="subscription-emi-service",
        summary="Reducing-balance and no-cost EMI affordability quotes",
        tools=(
            ToolSpec(
                "emi_quote",
                "GET",
                "/api/v1/emi/quote",
                (
                    _p("principal", "money", True, "Loan principal in INR decimal string.", "24999.00", "query"),
                    _p("months", "int", True, "Tenure in months (e.g. 3, 6, 9, 12).", 6, "query"),
                    _p("noCostOffer", "bool", False, "Whether a merchant-funded no-cost offer applies.", False, "query"),
                ),
                "Calculate monthly EMI, interest, and total payable for a tenure.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="payment_gateway_service",
        title="payment-gateway-service",
        summary="Payment authorization, capture, refund, BharatQR, and lab simulation",
        tools=(
            ToolSpec(
                "create_bharat_qr",
                "POST",
                "/api/v1/payments/upi/bharat-qr",
                (_p("orderId", "str", True, "Order UUID for which BharatQR is generated.", "00000000-0000-0000-0000-000000000001", "body"),),
                "Generate a dynamic UPI BharatQR URI and intents for an existing order.",
                "write",
                False,
            ),
            ToolSpec(
                "payment_status",
                "GET",
                "/api/v1/payments/{txnId}/status",
                (_p("txnId", "str", True, "Payment transaction UUID or reference.", "00000000-0000-0000-0000-000000000001", "path"),),
                "Check current authorization/capture/refund status for a payment transaction.",
                "read",
                True,
            ),
            ToolSpec(
                "list_payments",
                "GET",
                "/api/v1/payments",
                (
                    _p("orderId", "str", False, "Only payments of this order.", "00000000-0000-0000-0000-000000000001", "query"),
                    _p("status", "str", False, "CREATED, PENDING, AUTHORIZED, CAPTURED, FAILED, CANCELLED, REFUNDED or PARTIALLY_REFUNDED.", "CAPTURED", "query"),
                    P_PAGE,
                    P_SIZE,
                ),
                "List payments with captured and refunded amounts (BILLING_ADMIN).",
                "read",
                True,
            ),
            ToolSpec(
                "authorize_payment",
                "POST",
                "/api/v1/payments/authorize",
                (
                    _p("orderId", "str", True, "Order UUID.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("amount", "money", True, "Authorization amount in INR decimal string.", "1999.00", "body"),
                    _p("mode", "str", False, "Payment mode (UPI, CARD, NETBANKING).", "UPI", "body"),
                    _p("customerId", "str", False, "Buyer the payment belongs to.", None, "body"),
                ),
                "Hold an amount on the buyer's payment method (SERVICE role; place_order does this itself).",
                "danger",
                True,
            ),
            ToolSpec(
                "capture_payment",
                "POST",
                "/api/v1/payments/{id}/capture",
                (
                    P_ID_PATH,
                    _p("amount", "money", False, "Optional capture INR amount (defaults to authorized total).", "1999.00", "body"),
                ),
                "Capture funds on an authorized payment transaction (requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "void_payment",
                "POST",
                "/api/v1/payments/{id}/void",
                (P_ID_PATH,),
                "Void an authorized un-captured payment (requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "refund_payment",
                "POST",
                "/api/v1/payments/{id}/refund",
                (
                    P_ID_PATH,
                    _p("amount", "money", True, "Refund INR decimal amount (required).", "1999.00", "body"),
                    _p("reason", "str", False, "Refund reason note.", "Order returned", "body"),
                ),
                "Issue a full or partial refund on a captured payment (requires approval).",
                "danger",
                False,
            ),
            ToolSpec(
                "simulate_success",
                "POST",
                "/api/v1/payments/{txnId}/simulate-success",
                (_p("txnId", "str", True, "Payment transaction ID or reference.", "00000000-0000-0000-0000-000000000001", "path"),),
                "Simulate payment capture in lab mode only (only with ECS_MCP_LAB=1; requires approval).",
                "danger",
                True,
                lab_only=True,
            ),
        ),
    ),
    AppSpec(
        module="payment_gateway_plugins",
        title="payment-gateway-plugins",
        summary="Payment gateway provider adapter worker health checks",
        tools=(
            ToolSpec("health", "GET", "/healthz", (), "Check the API gateway; payment gateway plugins has no public endpoint of its own to probe.", "read", True),
        ),
    ),
    AppSpec(
        module="cod_remittance_reconcile_service",
        title="cod-remittance-reconcile-service",
        summary="Cash-on-Delivery carrier remittance matching",
        tools=(
            ToolSpec(
                "match_cod",
                "POST",
                "/api/v1/cod/match",
                (
                    _p("awb", "str", True, "Courier Air Waybill number.", "LAB-123456", "body"),
                    _p("carrierAmount", "money", True, "COD amount reported collected by courier in INR.", "2499.00", "body"),
                    _p("bankAmount", "money", True, "Bank settlement amount in INR.", "2499.00", "body"),
                ),
                "Compare the cash a courier collected with the bank credit, and store the result.",
                "write",
                False,
            ),
            ToolSpec(
                "list_unmatched_cod",
                "GET",
                "/api/v1/cod/unmatched",
                (),
                "List COD reconciliations with mismatched carrier vs bank settlement amounts.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="webhook_reconciliation_service",
        title="webhook-reconciliation-service",
        summary="Signed payment gateway webhook verification and ingestion",
        tools=(
            ToolSpec(
                "ingest_webhook",
                "POST",
                "/api/v1/payments/webhooks/{provider}",
                (
                    _p("provider", "str", True, "razorpay or phonepe.", "razorpay", "path"),
                    _p("rawBody", "str", True, "The callback body exactly as the provider sent it; the signature covers every byte.", '{"event":"payment.captured"}', "local"),
                    _p("signature", "str", True, "Value of X-Razorpay-Signature or X-VERIFY.", "3f1c...", "local"),
                ),
                "Deliver a provider callback again, for example one that was missed. The suite checks the signature.",
                "danger",
                True,
                custom_body="header = 'X-VERIFY' if provider.lower() == 'phonepe' else 'X-Razorpay-Signature'",
                extra_call="content=rawBody, headers={header: signature}",
            ),
        ),
    ),
    AppSpec(
        module="invoice_service",
        title="invoice-service",
        summary="GST tax invoice issuance and OpenPDF rendering",
        tools=(
            ToolSpec(
                "issue_invoice",
                "POST",
                "/api/v1/invoices",
                (
                    _p("orderId", "str", True, "Order UUID.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("orderNumber", "str", False, "Human order number.", "ECS-2026-0001", "body"),
                    _p("sellerGstin", "str", False, "15-char seller GSTIN.", "27ABCDE1234F1Z0", "body"),
                    _p("buyerGstin", "str", False, "Optional 15-char buyer B2B GSTIN.", None, "body"),
                    _p("placeOfSupply", "str", False, "2-letter state code of supply.", "MH", "body"),
                    _p("taxable", "money", False, "Total taxable INR amount for single-line invoice.", "1000.00", "body"),
                    _p("slab", "int", False, "GST slab percentage.", 18, "body"),
                    _p("originState", "str", False, "Seller 2-letter state code.", "HR", "body"),
                    _p("destState", "str", False, "Buyer 2-letter state code.", "MH", "body"),
                    _p("hsn", "str", False, "HSN code for a single-line invoice.", "8517", "body"),
                    _p("lines", "list_dict", False, "Lines as {sku, hsn, qty, unitGross, slab}.", None, "body"),
                    _p("customerId", "str", False, "Buyer who may read the invoice.", None, "body"),
                ),
                "Issue the GST invoice of an order (SERVICE role; dispatch_order does this itself).",
                "danger",
                True,
            ),
            ToolSpec(
                "list_invoices",
                "GET",
                "/api/v1/invoices",
                (P_PAGE, P_SIZE),
                "List issued GST invoices, newest first (BILLING_ADMIN).",
                "read",
                True,
            ),
            ToolSpec(
                "get_invoice",
                "GET",
                "/api/v1/invoices/{id}",
                (P_ID_PATH,),
                "Fetch GST invoice view and itemized tax totals by UUID.",
                "read",
                True,
            ),
            ToolSpec(
                "get_invoice_pdf",
                "GET",
                "/api/v1/invoices/{id}/pdf",
                (P_ID_PATH,),
                "Check that the PDF of an invoice can be produced; returns its type and size, not the file.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="general_ledger_service",
        title="general-ledger-service",
        summary="Double-entry journals and trial balance",
        tools=(
            ToolSpec(
                "post_journal",
                "POST",
                "/api/v1/ledger/journals",
                (
                    _p("entries", "list_dict", True, "Lines as {account, dc, amount}; dc is D or C, and debits must equal credits.", [{"account": "BANK", "dc": "D", "amount": "100.00"}, {"account": "GATEWAY_CLEARING", "dc": "C", "amount": "100.00"}], "body"),
                    _p("refType", "str", False, "Kind of source document.", "MANUAL", "body"),
                    _p("refId", "str", False, "Source document id.", "ADJ-1", "body"),
                    _p("narration", "str", False, "Why the entry is made.", "Gateway settlement", "body"),
                    _p("journalDate", "str", False, "Date as YYYY-MM-DD; default today.", "2026-04-30", "body"),
                ),
                "Post a balanced double-entry accounting journal (requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "list_journals",
                "GET",
                "/api/v1/ledger/journals",
                (
                    _p("from", "str", False, "Start date YYYY-MM-DD.", "2026-01-01", "query"),
                    _p("to", "str", False, "End date YYYY-MM-DD.", "2026-12-31", "query"),
                    _p("refType", "str", False, "Reference document type.", "INVOICE", "query"),
                    _p("refId", "str", False, "Reference document ID.", "INV-1", "query"),
                ),
                "List posted accounting journals with optional date and reference filters.",
                "read",
                True,
            ),
            ToolSpec(
                "trial_balance",
                "GET",
                "/api/v1/ledger/trial-balance",
                (_p("asOf", "str", False, "Balance cutoff date YYYY-MM-DD.", "2026-12-31", "query"),),
                "Compute the double-entry ledger trial balance.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="dunning_service",
        title="dunning-service",
        summary="Retry schedule for failed subscription payments",
        tools=(
            ToolSpec("dunning_schedule", "GET", "/api/v1/dunning/schedule", (), "Show when a failed subscription payment is retried.", "read", True),
        ),
    ),
    AppSpec(
        module="customer_360_service",
        title="customer-360-service",
        summary="Customer mobile OTP, encrypted KYC profile, and PII lookup",
        tools=(
            ToolSpec(
                "otp_start",
                "POST",
                "/api/v1/customers/otp/start",
                (_p("mobile", "str", True, "10-digit Indian mobile number.", "9000000001", "body"),),
                "Generate and send a 6-digit login/verification OTP (rate limited).",
                "write",
                False,
            ),
            ToolSpec(
                "otp_verify",
                "POST",
                "/api/v1/customers/otp/verify",
                (
                    _p("mobile", "str", True, "10-digit Indian mobile number.", "9000000001", "body"),
                    _p("otp", "str", True, "6-digit OTP code supplied by the customer.", "000000", "body"),
                ),
                "Verify a mobile OTP challenge and create or fetch customer identity.",
                "write",
                False,
            ),
            ToolSpec(
                "upsert_profile",
                "PUT",
                "/api/v1/customers/{mobile}",
                (
                    _p("mobile", "str", True, "Customer UUID or 10-digit mobile identifier.", "9000000001", "path"),
                    _p("pan", "str", False, "10-character Indian PAN.", "ABCDE1234F", "body"),
                    _p("gstin", "str", False, "15-character Indian GSTIN matching PAN.", "27ABCDE1234F1Z0", "body"),
                    _p("name", "str", False, "Customer full name.", "Asha Rao", "body"),
                    _p("email", "str", False, "Customer email address.", "asha@example.com", "body"),
                ),
                "Update customer KYC profile including PAN and GSTIN (requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "get_profile",
                "GET",
                "/api/v1/customers/{mobile}",
                (
                    _p("customer_id", "str", False, "Preferred customer UUID identifier.", "00000000-0000-0000-0000-000000000001", "path"),
                    _p("mobile", "str", False, "Deprecated alias for customer_id (10-digit mobile).", "9000000001", "path"),
                ),
                "Fetch the masked profile of a customer. Prefer customer_id; mobile is deprecated because it ends up in access logs.",
                "read",
                True,
                openapi_param_aliases=(("customer_id", "mobile"),),
                custom_body=(
                    "target = customer_id if customer_id is not None else mobile\n"
                    "if target is None or not str(target).strip():\n"
                    "    raise ValueError(\"Missing required 'customer_id' argument\")\n"
                    "route = client.path(\"/api/v1/customers/{mobile}\", mobile=target)"
                ),
            ),
            ToolSpec(
                "get_my_profile",
                "GET",
                "/api/v1/customers/me",
                (),
                "Fetch the authenticated caller's own masked customer profile.",
                "read",
                True,
            ),
            ToolSpec(
                "get_tax_ids",
                "GET",
                "/api/v1/customers/{id}/tax-ids",
                (
                    P_ID_PATH,
                    _p("reveal", "bool", False, "Reveal unmasked PAN/GSTIN (CRM_ADMIN with audit reason).", False, "query"),
                    P_REASON_QUERY,
                ),
                "Show masked tax ids, or with reveal=true and a reason the full ones (CRM_ADMIN; written to the audit trail).",
                "danger",
                False,
            ),
        ),
    ),
    AppSpec(
        module="assisted_sales_service",
        title="assisted-sales-service",
        summary="Assisted-sales WhatsApp paylinks and redemption",
        tools=(
            ToolSpec(
                "create_paylink",
                "POST",
                "/api/v1/assisted-sales/paylinks",
                (
                    _p("orderId", "str", True, "Existing order UUID.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("mobile", "str", False, "Optional buyer 10-digit mobile.", "9000000001", "body"),
                    _p("channel", "str", False, "Dispatch channel (WHATSAPP, SMS).", "WHATSAPP", "body"),
                ),
                "Create a hashed single-use payment link for an assisted sale (requires approval).",
                "danger",
                False,
            ),
            ToolSpec(
                "get_paylink",
                "GET",
                "/api/v1/assisted-sales/paylinks/{token}",
                (_p("token", "str", True, "Single-use paylink token.", "tok-sample-1", "path"),),
                "Open a payment link. This uses it up: the customer can no longer open it afterwards.",
                "danger",
                False,
            ),
        ),
    ),
    AppSpec(
        module="account_hierarchy_service",
        title="account-hierarchy-service",
        summary="B2B organizational account hierarchy tree",
        tools=(
            ToolSpec(
                "account_tree",
                "GET",
                "/api/v1/accounts/tree",
                (_p("root", "str", False, "Optional root B2B account UUID.", "00000000-0000-0000-0000-000000000001", "query"),),
                "Return the hierarchical B2B buyer account tree.",
                "read",
                True,
            ),
            ToolSpec(
                "create_account",
                "POST",
                "/api/v1/accounts",
                (
                    _p("name", "str", True, "B2B legal entity name.", "Example Retail", "body"),
                    _p("parentId", "str", False, "Optional parent B2B account UUID.", None, "body"),
                    _p("gstin", "str", False, "Optional 15-character GSTIN.", "27ABCDE1234F1Z0", "body"),
                    _p("accountTier", "str", False, "Account tier, for example STANDARD or GOLD.", "GOLD", "body"),
                    _p("creditLimitInr", "money", False, "Approved credit limit in INR decimal string.", "500000.00", "body"),
                ),
                "Create a B2B organization node in the account hierarchy.",
                "write",
                False,
            ),
        ),
    ),
    AppSpec(
        module="contact_address_service",
        title="contact-address-service",
        summary="Pincode address autofill lookup",
        tools=(
            ToolSpec(
                "autofill_address",
                "GET",
                "/api/v1/addresses/autofill",
                (_p("pincode", "str", True, "6-digit Indian postal pincode.", "560001", "query"),),
                "Resolve city, district, and state code for checkout address autofill.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="support_ticket_service",
        title="support-ticket-service",
        summary="Customer support tickets with SLA prioritization",
        tools=(
            ToolSpec(
                "create_ticket",
                "POST",
                "/api/v1/tickets",
                (
                    _p("subject", "str", True, "Short summary.", "Order delayed", "body"),
                    _p("description", "str", False, "What happened.", "Expected on Monday", "body"),
                    _p("orderId", "str", False, "Order UUID; its value helps to set the priority.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("customerId", "str", False, "Staff only: the customer the ticket is for.", None, "body"),
                    _p("priority", "str", False, "Suggested priority; the suite decides.", "P2", "body"),
                ),
                "Open a customer support ticket with automatic SLA deadline calculation.",
                "write",
                False,
            ),
            ToolSpec(
                "list_tickets",
                "GET",
                "/api/v1/tickets",
                (
                    _p("customerId", "str", False, "Filter by customer UUID or identifier.", None, "query"),
                ),
                "List support tickets optionally filtered by customer.",
                "read",
                True,
            ),
            ToolSpec(
                "get_ticket",
                "GET",
                "/api/v1/tickets/{id}",
                (P_ID_PATH,),
                "Fetch details and SLA status for a support ticket by UUID.",
                "read",
                True,
            ),
            ToolSpec(
                "update_ticket_status",
                "PATCH",
                "/api/v1/tickets/{id}/status",
                (
                    P_ID_PATH,
                    _p("status", "str", True, "OPEN, IN_PROGRESS, RESOLVED or CLOSED.", "RESOLVED", "body"),
                ),
                "Update the status of an existing support ticket.",
                "write",
                True,
            ),
        ),
    ),
    AppSpec(
        module="loyalty_rewards_service",
        title="loyalty-rewards-service",
        summary="Loyalty points ledger, campaigns, and point redemption",
        tools=(
            ToolSpec(
                "get_loyalty",
                "GET",
                "/api/v1/loyalty/{customerId}",
                (
                    _p("customerId", "str", True, "Customer identifier.", "00000000-0000-0000-0000-000000000001", "path"),
                    _p("festivalMultiplier", "money", False, "Lab-only multiplier override.", None, "query"),
                ),
                "Look up customer loyalty point balance, tier, and active campaign multiplier.",
                "read",
                True,
            ),
            ToolSpec(
                "redeem_loyalty",
                "POST",
                "/api/v1/loyalty/{customerId}/redeem",
                (
                    _p("customerId", "str", True, "Customer identifier.", "00000000-0000-0000-0000-000000000001", "path"),
                    _p("points", "int", True, "Positive loyalty points to redeem.", 100, "body"),
                    _p("orderId", "str", False, "Order UUID receiving the redemption discount.", "00000000-0000-0000-0000-000000000001", "body"),
                ),
                "Spend loyalty points of a customer on an order.",
                "danger",
                True,
            ),
        ),
    ),
    AppSpec(
        module="cart_abandonment_service",
        title="cart-abandonment-service",
        summary="DPDP-checked abandoned cart recovery triggers",
        tools=(
            ToolSpec(
                "mark_abandoned",
                "POST",
                "/api/v1/carts/abandonment",
                (
                    _p("cartId", "str", True, "Abandoned shopping cart identifier.", "cart-1001", "body"),
                    _p("customerId", "str", False, "Optional customer UUID for marketing consent check.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("channel", "str", False, "WHATSAPP or SMS.", "WHATSAPP", "body"),
                ),
                "Trigger abandoned-cart recovery outreach after verifying DPDP marketing consent.",
                "write",
                False,
            ),
        ),
    ),
    AppSpec(
        module="dpdp_compliance_service",
        title="dpdp-compliance-service",
        summary="DPDP Act 2023 consent ledger and erasure workflows",
        tools=(
            ToolSpec(
                "record_consent",
                "POST",
                "/api/v1/dpdp/consent",
                (
                    _p("purpose", "str", True, "ORDER_FULFILMENT, MARKETING_SMS, MARKETING_WHATSAPP or ANALYTICS.", "MARKETING_WHATSAPP", "body"),
                    _p("principalId", "str", False, "Customer UUID (CRM_ADMIN); default is the caller.", None, "body"),
                    _p("noticeVersion", "str", False, "Version of the privacy notice shown.", "v1.0", "body"),
                    _p("channel", "str", False, "Where consent was given.", "WEB", "body"),
                ),
                "Record granted data-principal DPDP consent for a processing purpose.",
                "write",
                False,
            ),
            ToolSpec(
                "list_consents",
                "GET",
                "/api/v1/dpdp/consent",
                (_p("principalId", "str", False, "Optional customer UUID (CRM_ADMIN).", None, "query"),),
                "List recorded DPDP consents for a data principal.",
                "read",
                True,
            ),
            ToolSpec(
                "withdraw_consent",
                "DELETE",
                "/api/v1/dpdp/consent/{purpose}",
                (
                    _p("purpose", "str", True, "Purpose code to withdraw.", "MARKETING_WHATSAPP", "path"),
                    _p("principalId", "str", False, "Optional customer UUID (CRM_ADMIN).", None, "query"),
                ),
                "Withdraw DPDP consent for a processing purpose (requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "create_dpdp_request",
                "POST",
                "/api/v1/dpdp/requests",
                (
                    _p("requestType", "str", True, "Request type: ACCESS, CORRECTION, or ERASURE.", "ACCESS", "body"),
                    _p("details", "str", False, "Request details.", "Export my stored order records", "body"),
                    _p("reason", "str", False, "Supporting reason.", "DPDP rights request", "body"),
                ),
                "Submit a formal DPDP Act data-principal request (ACCESS, CORRECTION, ERASURE).",
                "write",
                False,
            ),
            ToolSpec(
                "list_dpdp_requests",
                "GET",
                "/api/v1/dpdp/requests",
                (),
                "List all submitted DPDP Act data-principal requests.",
                "read",
                True,
            ),
            ToolSpec(
                "anonymize_customer",
                "POST",
                "/api/v1/dpdp/anonymize/{customerId}",
                (
                    _p("customerId", "str", True, "Customer identifier or UUID to anonymize.", "00000000-0000-0000-0000-000000000001", "path"),
                    _p("reason", "str", True, "Mandatory legal/audit reason for erasure.", "DPDP erasure request #42", "query"),
                ),
                "Permanently withdraw consents and anonymize customer PII (requires approval).",
                "danger",
                False,
            ),
        ),
    ),
    # 6 Web portals via API Gateway
    AppSpec(
        module="ecommerce_storefront_portal",
        title="ecommerce-storefront-portal",
        summary="Buyer storefront journeys via the API gateway",
        tools=(
            ToolSpec(
                "search_store",
                "GET",
                "/api/v1/search/products",
                (
                    _p("q", "str", False, "Storefront search query text.", "phone", "query"),
                    _p("brand", "str", False, "Optional brand filter.", None, "query"),
                    _p("start", "int", False, "Pagination offset.", 0, "query"),
                    _p("rows", "int", False, "Page size (1..100).", 20, "query"),
                ),
                "Search public storefront catalog products via the API gateway.",
                "read",
                True,
            ),
            ToolSpec(
                "check_edd",
                "GET",
                "/api/v1/pincodes/{pincode}/serviceability",
                (
                    P_PINCODE_PATH,
                    _p("origin", "str", False, "Optional origin warehouse pincode.", "110001", "query"),
                ),
                "Check delivery serviceability and EDD for a buyer pincode.",
                "read",
                True,
            ),
            ToolSpec(
                "create_upi_qr",
                "POST",
                "/api/v1/payments/upi/bharat-qr",
                (_p("orderId", "str", True, "Order UUID to generate BharatQR for.", "00000000-0000-0000-0000-000000000001", "body"),),
                "Generate a dynamic UPI BharatQR payment prompt for a storefront order.",
                "write",
                False,
            ),
        ),
    ),
    AppSpec(
        module="master_admin_portal",
        title="master-admin-portal",
        summary="Super-admin DLQ and audit portal via gateway",
        tools=(
            ToolSpec(
                "list_dlq",
                "GET",
                "/api/v1/dlq",
                (
                    _p("status", "str", False, "Filter DLQ status.", "OPEN", "query"),
                    P_PAGE,
                    P_SIZE,
                ),
                "List Kafka dead-letter queue entries from the super-admin console.",
                "read",
                True,
            ),
            ToolSpec(
                "replay_dlq",
                "POST",
                "/api/v1/dlq/{id}/replay",
                (P_ID_PATH,),
                "Replay a dead-letter Kafka record from the super-admin console (requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "list_audit",
                "GET",
                "/api/v1/audit",
                (
                    _p("resourceType", "str", False, "Filter by audited resource type.", "ORDER", "query"),
                    P_PAGE,
                    P_SIZE,
                ),
                "List MCA audit trail entries from the super-admin console.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="catalog_admin_studio",
        title="catalog-admin-studio",
        summary="Catalog studio operator tools via gateway",
        tools=(
            ToolSpec(
                "list_products",
                "GET",
                "/api/v1/products",
                (P_PAGE, P_SIZE),
                "Browse catalog products in Catalog Admin Studio.",
                "read",
                True,
            ),
            ToolSpec(
                "ingest_imei",
                "POST",
                "/api/v1/imei/ingest",
                (
                    P_SKU_BODY,
                    _p("imei1", "str", True, "Primary 15-digit IMEI.", "356938035643809", "body"),
                    _p("imei2", "str", False, "Optional dual-SIM IMEI.", None, "body"),
                    _p("serial", "str", False, "Optional device serial.", None, "body"),
                ),
                "Register an electronics IMEI/serial from Catalog Admin Studio.",
                "write",
                False,
            ),
            ToolSpec(
                "time_travel",
                "GET",
                "/api/v1/catalog/time-travel",
                (_p("asOf", "str", True, "ISO-8601 timestamp to preview.", "2026-06-15T12:00:00Z", "query"),),
                "Preview active catalog and offers at a point in time.",
                "read",
                True,
            ),
        ),
    ),
    AppSpec(
        module="order_admin_portal",
        title="order-admin-portal",
        summary="OMS operations portal tools via gateway",
        tools=(
            ToolSpec(
                "place_order",
                "POST",
                "/api/v1/orders",
                (
                    _p("cartId", "str", True, "Cart identifier.", "cart-1001", "body"),
                    P_PINCODE_BODY,
                    _p("paymentMode", "str", True, "Payment mode (UPI, CARD, NETBANKING, COD).", "UPI", "body"),
                    _p("lines", "list_dict", False, "Optional explicit line items [{sku, qty}].", None, "body"),
                    _p("checkoutId", "str", False, "Optional checkout intent ID.", None, "body"),
                    _p("addressLine", "str", False, "Delivery address, at most 512 characters.", "12 MG Road, Bengaluru", "body"),
                    _p("buyerGstin", "str", False, "Buyer GSTIN for a B2B tax invoice.", None, "body"),
                ),
                "Place an order via OMS Admin Portal (requires approval).",
                "danger",
                True,
            ),
            ToolSpec(
                "create_wave",
                "POST",
                "/api/v1/wms/waves",
                (
                    _p("orderId", "str", True, "Order UUID the wave ships.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("lines", "list_dict", True, "Pick lines as {sku, bin, qty}.", [{"sku": "SKU-PHONE-001", "bin": "A-01", "qty": 1}], "body"),
                    _p("warehouse", "str", False, "Warehouse code.", "NDC-HR", "body"),
                    _p("originPincode", "str", False, "Warehouse pincode.", "122001", "body"),
                    _p("destinationPincode", "str", False, "Delivery pincode.", "560001", "body"),
                ),
                "Create a warehouse pick wave from the OMS console.",
                "write",
                False,
            ),
            ToolSpec(
                "ndr_action",
                "POST",
                "/api/v1/ndr/{awb}/action",
                (
                    _p("awb", "str", True, "Shipment Air Waybill.", "LAB-123456", "path"),
                    _p("action", "str", True, "REATTEMPT, CHANGE_ADDRESS, CHANGE_PHONE or RTO (RTO needs OMS_ADMIN and a reason).", "REATTEMPT", "query"),
                    _p("reason", "str", False, "Reason note (required for RTO).", None, "query"),
                ),
                "Execute an NDR action on a stuck shipment (requires approval).",
                "danger",
                False,
            ),
        ),
    ),
    AppSpec(
        module="billing_admin_portal",
        title="billing-admin-portal",
        summary="Finance and billing portal tools via gateway",
        tools=(
            ToolSpec(
                "compute_gst",
                "POST",
                "/api/v1/gst/compute",
                (
                    _p("taxable", "money", False, "Taxable amount in INR decimal string.", "1000.00", "body"),
                    _p("inclusiveAmount", "money", False, "Tax-inclusive gross INR string.", None, "body"),
                    _p("slab", "int", False, "GST slab percentage.", 18, "body"),
                    _p("originState", "str", False, "Seller 2-letter state code.", "HR", "body"),
                    _p("destState", "str", False, "Buyer 2-letter state code.", "MH", "body"),
                    _p("hsn", "str", False, "Optional HSN code.", "8517", "body"),
                ),
                "Compute GST tax breakdown from Billing Admin Portal.",
                "read",
                True,
            ),
            ToolSpec(
                "compute_tcs_194o",
                "POST",
                "/api/v1/tcs/194o",
                (
                    _p("gmv", "money", True, "Gross sales value of the seller in INR.", "10000.00", "body"),
                ),
                "Compute Section 194-O tax withholding from Billing Admin Portal.",
                "read",
                True,
            ),
            ToolSpec(
                "post_journal",
                "POST",
                "/api/v1/ledger/journals",
                (
                    _p("entries", "list_dict", True, "Lines as {account, dc, amount}; dc is D or C, and debits must equal credits.", [{"account": "BANK", "dc": "D", "amount": "100.00"}, {"account": "GATEWAY_CLEARING", "dc": "C", "amount": "100.00"}], "body"),
                    _p("refType", "str", False, "Kind of source document.", "MANUAL", "body"),
                    _p("refId", "str", False, "Source document id.", "ADJ-1", "body"),
                    _p("narration", "str", False, "Why the entry is made.", "Gateway settlement", "body"),
                    _p("journalDate", "str", False, "Date as YYYY-MM-DD; default today.", "2026-04-30", "body"),
                ),
                "Post an accounting journal entry from Billing Admin Portal (requires approval).",
                "danger",
                True,
            ),
        ),
    ),
    AppSpec(
        module="crm_admin_portal",
        title="crm-admin-portal",
        summary="CRM operations portal tools via gateway",
        tools=(
            ToolSpec(
                "otp_start",
                "POST",
                "/api/v1/customers/otp/start",
                (_p("mobile", "str", True, "10-digit Indian mobile number.", "9000000001", "body"),),
                "Start customer mobile OTP verification from CRM Admin Portal.",
                "write",
                False,
            ),
            ToolSpec(
                "create_ticket",
                "POST",
                "/api/v1/tickets",
                (
                    _p("subject", "str", True, "Short summary.", "Order delayed", "body"),
                    _p("description", "str", False, "What happened.", "Expected on Monday", "body"),
                    _p("orderId", "str", False, "Order UUID; its value helps to set the priority.", "00000000-0000-0000-0000-000000000001", "body"),
                    _p("customerId", "str", False, "Staff only: the customer the ticket is for.", None, "body"),
                    _p("priority", "str", False, "Suggested priority; the suite decides.", "P2", "body"),
                ),
                "Open a customer support ticket from CRM Admin Portal.",
                "write",
                False,
            ),
            ToolSpec(
                "account_tree",
                "GET",
                "/api/v1/accounts/tree",
                (_p("root", "str", False, "Optional root B2B account UUID.", None, "query"),),
                "Inspect the B2B account hierarchy tree from CRM Admin Portal.",
                "read",
                True,
            ),
            ToolSpec(
                "record_consent",
                "POST",
                "/api/v1/dpdp/consent",
                (
                    _p("purpose", "str", True, "ORDER_FULFILMENT, MARKETING_SMS, MARKETING_WHATSAPP or ANALYTICS.", "MARKETING_WHATSAPP", "body"),
                    _p("principalId", "str", False, "Customer UUID (CRM_ADMIN); default is the caller.", None, "body"),
                    _p("noticeVersion", "str", False, "Version of the privacy notice shown.", "v1.0", "body"),
                    _p("channel", "str", False, "Where consent was given.", "WEB", "body"),
                ),
                "Record DPDP data-principal consent from CRM Admin Portal.",
                "write",
                False,
            ),
        ),
    ),
]

TYPE_MAP = {
    "str": "str",
    "int": "int",
    "bool": "bool",
    "money": "str",
    "dict": "dict[str, Any]",
    "list_str": "list[str]",
    "list_dict": "list[dict[str, Any]]",
}


def short_prefix(module: str, tool_name: str) -> str:
    candidate = f"{module}__{tool_name}"
    if len(candidate) <= 60:
        return module
    digest = hashlib.sha1(module.encode("utf-8")).hexdigest()[:4]
    keep = max(8, 60 - len(tool_name) - 7)
    return f"{module[:keep]}_{digest}"


def _py_name(name: str) -> str:
    return f"{name}_" if keyword.iskeyword(name) else name


def _render_param(p: ParamSpec) -> str:
    base_py = TYPE_MAP[p.type]
    ann_type = base_py if p.required else f"{base_py} | None"
    example_repr = repr(p.example) if p.example is not None else "None"
    field_args = f"description={p.description!r}, examples=[{example_repr}]" if p.example is not None else f"description={p.description!r}"
    default_part = "" if p.required else " = None"
    return f"{_py_name(p.name)}: Annotated[{ann_type}, Field({field_args})]{default_part}"


def _render_tool_fn(tool: ToolSpec, fn_name: str | None = None, indent_prefix: str = "") -> str:
    actual_fn = fn_name or tool.name
    path_vars = {p.name for p in tool.params if "{" + p.name + "}" in tool.path}
    ordered_params = sorted(tool.params, key=lambda p: 0 if p.required else 1)

    sig_parts = [_render_param(p) for p in ordered_params]
    if tool.method.upper() != "GET":
        sig_parts.append(
            "idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None"
        )
    if tool.kind != "read":
        sig_parts.append(
            "confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user "
            "approved that preview.')] = False"
        )

    lines: list[str] = []
    if tool.lab_only:
        lines.append('if os.environ.get("ECS_MCP_LAB") == "1":')
        pad = "    "
    else:
        pad = ""

    lines.append(
        f'{pad}@mcp.tool(name={actual_fn!r}, description={tool.summary!r}, annotations=tool_annotations({tool.kind!r}, {tool.idempotent!r}))'
    )
    sig_str = ", ".join(sig_parts)
    lines.append(f"{pad}async def {actual_fn}({sig_str}) -> Any:")
    lines.append(f'{pad}    """{tool.summary}"""')

    # Money validations
    for p in ordered_params:
        if p.type == "money":
            lines.append(f"{pad}    validate_money({_py_name(p.name)}, {p.name!r})")

    # Build route
    route_expr = repr(tool.path)
    if tool.custom_body:
        for cb_line in tool.custom_body.splitlines():
            lines.append(f"{pad}    {cb_line}")
        if "route =" not in tool.custom_body:
            if path_vars:
                kv = ", ".join(f"{v}={_py_name(v)}" for v in sorted(path_vars))
                lines.append(f"{pad}    route = client.path({tool.path!r}, {kv})")
            else:
                lines.append(f"{pad}    route = {route_expr}")
    else:
        if path_vars:
            kv = ", ".join(f"{v}={_py_name(v)}" for v in sorted(path_vars))
            lines.append(f"{pad}    route = client.path({tool.path!r}, {kv})")
        else:
            lines.append(f"{pad}    route = {route_expr}")

    # Build query/body dicts
    query_params = [p for p in ordered_params if p.location == "query" or (p.location == "auto" and tool.method == "GET" and p.name not in path_vars)]
    raw_params = [p for p in ordered_params if p.location == "raw_body"]
    local_params = [p for p in ordered_params if p.location == "local"]
    body_params = [
        p for p in ordered_params if p.name not in path_vars and p not in query_params + raw_params + local_params
    ]

    call_args = [
        "client",
        f"tool_name={actual_fn!r}",
        f"kind={tool.kind!r}",
        f"method={tool.method!r}",
        "route=route",
    ]
    if query_params:
        q_dict = ", ".join(f"{p.name!r}: {_py_name(p.name)}" for p in query_params)
        call_args.append(f"params={{{q_dict}}}")
    if "body =" in tool.custom_body:
        call_args.append("json=body")
    elif raw_params:
        call_args.append(f"json={_py_name(raw_params[0].name)}")
    elif body_params:
        b_dict = ", ".join(f"{p.name!r}: {_py_name(p.name)}" for p in body_params)
        call_args.append(f"json={{{b_dict}}}")

    if tool.method.upper() != "GET":
        call_args.append("idempotency_key=idempotency_key")
    if tool.kind != "read":
        call_args.append("confirm=confirm")
    if tool.extra_call:
        call_args.append(tool.extra_call)

    call_str = ", ".join(call_args)
    lines.append(f"{pad}    return await invoke_tool({call_str})")

    return "\n".join(indent_prefix + line if line else "" for line in lines)


def render_module(app: AppSpec) -> str:
    needs_os = any(t.lab_only for t in app.tools)
    needs_money = any(p.type == "money" for t in app.tools for p in t.params) or any(
        "validate_money" in t.custom_body for t in app.tools
    )
    needs_field = any(t.params or t.method.upper() != "GET" or t.kind == "danger" for t in app.tools)
    core_imports = ["EcsClient", "create_mcp_server", "invoke_tool", "tool_annotations"]
    if needs_money:
        core_imports.append("validate_money")
    os_import = "import os\n" if needs_os else ""
    typing_import = "from typing import Annotated, Any" if needs_field else "from typing import Any"
    pydantic_import = "\nfrom pydantic import Field\n" if needs_field else ""
    tools_code = "\n\n\n".join(_render_tool_fn(t) for t in app.tools)

    return f'''"""MCP server for {app.title}."""

from __future__ import annotations

{os_import}{typing_import}
{pydantic_import}
from ecs_mcp_core import {", ".join(sorted(core_imports))}

client = EcsClient()
mcp = create_mcp_server({app.title!r}, client, {app.summary!r})


{tools_code}


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
'''


def render_all_in_one(apps: list[AppSpec]) -> str:
    blocks: list[str] = []
    for app in apps:
        blocks.append(f'    if selected is None or {app.title!r} in selected or {app.module!r} in selected:')
        for tool in app.tools:
            prefix = short_prefix(app.module, tool.name)
            prefixed_name = f"{prefix}__{tool.name}"
            blocks.append(_render_tool_fn(tool, fn_name=prefixed_name, indent_prefix="        "))
            blocks.append("")

    body = "\n".join(blocks).rstrip()
    return f'''"""Combined MCP server exposing all Enterprise Commerce Suite tools."""

from __future__ import annotations

import os
from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money


def _parse_selected(apps_filter: str | None) -> set[str] | None:
    raw = apps_filter if apps_filter is not None else os.environ.get("ECS_MCP_APPS", "")
    items = {{part.strip() for part in raw.split(",") if part.strip()}}
    return items or None


def build_server(apps_filter: str | None = None, http_client: EcsClient | None = None):
    client = http_client or EcsClient()
    mcp = create_mcp_server(
        "enterprise-commerce",
        client,
        "Every tool of the Enterprise Commerce Suite, named <app>__<tool>. A normal purchase is: search_products, "
        "calculate_price, add_cart_item, create_checkout_intent, place_order, then create_bharat_qr",
    )
    selected = _parse_selected(apps_filter)

{body}

    return mcp


def main() -> None:
    build_server().run(transport="stdio")


if __name__ == "__main__":
    main()
'''


TABLE_START = "<!-- tools:start (written by tools/generate_mcps.py) -->"
TABLE_END = "<!-- tools:end -->"


def render_manifest(apps: list[AppSpec]) -> str:
    """Machine-readable tool list for other repositories, such as the agents' scenario checks."""
    data = {
        app.title: {
            tool.name: {
                "kind": tool.kind,
                "labOnly": tool.lab_only,
                "method": tool.method,
                "path": tool.path,
                "params": {p.name: {"type": p.type, "required": p.required} for p in tool.params},
            }
            for tool in app.tools
        }
        for app in apps
    }
    return json.dumps(data, indent=2) + "\n"


def render_tool_table(apps: list[AppSpec]) -> str:
    rows = ["| App (`ecs-mcp-<app>`) | Read | Write (preview, then confirm) | Danger (preview, then confirm) |", "|---|---|---|---|"]
    for app in apps:
        cells = []
        for kind in ("read", "write", "danger"):
            names = [f"`{t.name}`" + (" (lab)" if t.lab_only else "") for t in app.tools if t.kind == kind]
            cells.append(", ".join(names) or "–")
        rows.append(f"| `{app.title}` | " + " | ".join(cells) + " |")
    total = sum(len(a.tools) for a in apps)
    return f"{len(apps)} servers, {total} tools.\n\n" + "\n".join(rows)


def replace_tool_table(readme: str, apps: list[AppSpec]) -> str:
    start, end = readme.index(TABLE_START), readme.index(TABLE_END)
    return readme[:start] + TABLE_START + "\n" + render_tool_table(apps) + "\n" + readme[end:]


def main() -> None:
    SRC.mkdir(parents=True, exist_ok=True)
    (SRC / "__init__.py").write_text("", encoding="utf-8")
    scripts: list[tuple[str, str]] = []
    names: list[str] = []
    for app in APPS:
        out_path = SRC / f"{app.module}.py"
        out_path.write_text(render_module(app), encoding="utf-8")
        scripts.append((f"ecs-mcp-{app.title}", f"ecs_mcps.{app.module}:main"))
        names.append(app.title)

    (SRC / "all_in_one.py").write_text(render_all_in_one(APPS), encoding="utf-8")
    scripts.append(("ecs-mcp-all", "ecs_mcps.all_in_one:main"))

    (ROOT / "mcp-tools.json").write_text(render_manifest(APPS), encoding="utf-8")
    readme = ROOT / "README.md"
    readme.write_text(replace_tool_table(readme.read_text(encoding="utf-8"), APPS), encoding="utf-8")

    toml_scripts = "\n".join(f'{s} = "{t}"' for s, t in scripts)
    (ROOT / "scripts.generated.toml").write_text(toml_scripts + "\n", encoding="utf-8")
    (ROOT / "mcp-servers.txt").write_text("\n".join(names) + "\n", encoding="utf-8")
    tool_count = sum(len(app.tools) for app in APPS)
    print(f"generated {len(APPS)} MCP servers + all_in_one ({tool_count} tools)")


if __name__ == "__main__":
    main()
