"""Combined MCP server exposing all Enterprise Commerce Suite tools."""

from __future__ import annotations

import os
from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money


def _parse_selected(apps_filter: str | None) -> set[str] | None:
    raw = apps_filter if apps_filter is not None else os.environ.get("ECS_MCP_APPS", "")
    items = {part.strip() for part in raw.split(",") if part.strip()}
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

    if selected is None or 'api-gateway' in selected or 'api_gateway' in selected:
        @mcp.tool(name='api_gateway__health', description='Check whether the API gateway, Redis and Keycloak are up.', annotations=tool_annotations('read', True))
        async def api_gateway__health() -> Any:
            """Check whether the API gateway, Redis and Keycloak are up."""
            route = '/healthz'
            return await invoke_tool(client, tool_name='api_gateway__health', kind='read', method='GET', route=route)

        @mcp.tool(name='api_gateway__info', description='Deprecated alias of health; build metadata is no longer public.', annotations=tool_annotations('read', True))
        async def api_gateway__info() -> Any:
            """Deprecated alias of health; build metadata is no longer public."""
            route = '/healthz'
            return await invoke_tool(client, tool_name='api_gateway__info', kind='read', method='GET', route=route)

    if selected is None or 'search-solr-indexer' in selected or 'search_solr_indexer' in selected:
        @mcp.tool(name='search_solr_indexer__search_products', description='Search indexed products with optional brand, attribute, and price filters.', annotations=tool_annotations('read', True))
        async def search_solr_indexer__search_products(q: Annotated[str | None, Field(description='Search keywords or Solr query text.', examples=['wireless earbuds'])] = None, brand: Annotated[str | None, Field(description='Filter by brand name.', examples=['SoundLab'])] = None, ram: Annotated[int | None, Field(description='Filter by RAM size in GB.', examples=[8])] = None, color: Annotated[str | None, Field(description='Filter by product color.', examples=['Black'])] = None, minPrice: Annotated[str | None, Field(description='Minimum price in INR decimal string.', examples=['1000.00'])] = None, maxPrice: Annotated[str | None, Field(description='Maximum price in INR decimal string.', examples=['50000.00'])] = None, start: Annotated[int | None, Field(description='Zero-based result offset.', examples=[0])] = None, rows: Annotated[int | None, Field(description='Maximum search hits to return (1..100).', examples=[20])] = None) -> Any:
            """Search indexed products with optional brand, attribute, and price filters."""
            validate_money(minPrice, 'minPrice')
            validate_money(maxPrice, 'maxPrice')
            route = '/api/v1/search/products'
            return await invoke_tool(client, tool_name='search_solr_indexer__search_products', kind='read', method='GET', route=route, params={'q': q, 'brand': brand, 'ram': ram, 'color': color, 'minPrice': minPrice, 'maxPrice': maxPrice, 'start': start, 'rows': rows})

        @mcp.tool(name='search_solr_indexer__autocomplete', description='Suggest product names that start with the given text.', annotations=tool_annotations('read', True))
        async def search_solr_indexer__autocomplete(q: Annotated[str, Field(description='Search prefix (at least 2 characters).', examples=['mob'])]) -> Any:
            """Suggest product names that start with the given text."""
            route = '/api/v1/search/autocomplete'
            return await invoke_tool(client, tool_name='search_solr_indexer__autocomplete', kind='read', method='GET', route=route, params={'q': q})

    if selected is None or 'pincode-master-service' in selected or 'pincode_master_service' in selected:
        @mcp.tool(name='pincode_master_service__get_pincode', description='Look up city, district, state code, and COD/ODA metadata for an Indian pincode.', annotations=tool_annotations('read', True))
        async def pincode_master_service__get_pincode(pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])]) -> Any:
            """Look up city, district, state code, and COD/ODA metadata for an Indian pincode."""
            route = client.path('/api/v1/pincodes/{pincode}', pincode=pincode)
            return await invoke_tool(client, tool_name='pincode_master_service__get_pincode', kind='read', method='GET', route=route)

        @mcp.tool(name='pincode_master_service__serviceability', description='Check delivery serviceability, ODA flag, and estimated delivery days between origin and destination.', annotations=tool_annotations('read', True))
        async def pincode_master_service__serviceability(pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])], origin: Annotated[str | None, Field(description='Origin warehouse 6-digit pincode.', examples=['110001'])] = None) -> Any:
            """Check delivery serviceability, ODA flag, and estimated delivery days between origin and destination."""
            route = client.path('/api/v1/pincodes/{pincode}/serviceability', pincode=pincode)
            return await invoke_tool(client, tool_name='pincode_master_service__serviceability', kind='read', method='GET', route=route, params={'origin': origin})

    if selected is None or 'kafka-dlq-manager' in selected or 'kafka_dlq_manager' in selected:
        @mcp.tool(name='kafka_dlq_manager__list_dlq', description='List captured Kafka dead-letter records for inspection and triage.', annotations=tool_annotations('read', True))
        async def kafka_dlq_manager__list_dlq(topic: Annotated[str | None, Field(description='Filter by original Kafka topic name.', examples=['oms.order-placed'])] = None, status: Annotated[str | None, Field(description='Filter by DLQ status (OPEN, REPLAYED, DISCARDED, REPLAY_FAILED).', examples=['OPEN'])] = None, from_: Annotated[str | None, Field(description='ISO-8601 start timestamp filter.', examples=['2026-01-01T00:00:00Z'])] = None, to: Annotated[str | None, Field(description='ISO-8601 end timestamp filter.', examples=['2026-12-31T23:59:59Z'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
            """List captured Kafka dead-letter records for inspection and triage."""
            route = '/api/v1/dlq'
            return await invoke_tool(client, tool_name='kafka_dlq_manager__list_dlq', kind='read', method='GET', route=route, params={'topic': topic, 'status': status, 'from': from_, 'to': to, 'page': page, 'size': size})

        @mcp.tool(name='kafka_dlq_manager__replay', description='Replay a dead-letter Kafka record back to its original topic (requires approval).', annotations=tool_annotations('danger', True))
        async def kafka_dlq_manager__replay(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Replay a dead-letter Kafka record back to its original topic (requires approval)."""
            route = client.path('/api/v1/dlq/{id}/replay', id=id)
            return await invoke_tool(client, tool_name='kafka_dlq_manager__replay', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='kafka_dlq_manager__replay_dlq_batch', description='Replay a batch of dead-letter Kafka records (requires approval).', annotations=tool_annotations('danger', False))
        async def kafka_dlq_manager__replay_dlq_batch(ids: Annotated[list[str], Field(description='List of DLQ UUIDs to replay (max 100).', examples=[['00000000-0000-0000-0000-000000000001']])], topic: Annotated[str | None, Field(description='Optional topic filter to verify matched records.', examples=['oms.order-placed'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Replay a batch of dead-letter Kafka records (requires approval)."""
            route = '/api/v1/dlq/replay-batch'
            return await invoke_tool(client, tool_name='kafka_dlq_manager__replay_dlq_batch', kind='danger', method='POST', route=route, json={'ids': ids, 'topic': topic}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='kafka_dlq_manager__discard_dlq', description='Permanently mark a dead-letter Kafka record as discarded (requires approval).', annotations=tool_annotations('danger', False))
        async def kafka_dlq_manager__discard_dlq(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], reason: Annotated[str, Field(description='Non-blank operational reason for discarding the DLQ record.', examples=['Duplicate test message'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Permanently mark a dead-letter Kafka record as discarded (requires approval)."""
            route = client.path('/api/v1/dlq/{id}/discard', id=id)
            return await invoke_tool(client, tool_name='kafka_dlq_manager__discard_dlq', kind='danger', method='POST', route=route, json={'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'mca-audit-trail-service' in selected or 'mca_audit_trail_service' in selected:
        @mcp.tool(name='mca_audit_trail_service__append_audit', description='Append an immutable hash-chained record to the MCA audit log.', annotations=tool_annotations('write', False))
        async def mca_audit_trail_service__append_audit(action: Annotated[str, Field(description='Audit action verb (e.g. UPDATE_PRICE, REPLAY).', examples=['UPDATE_PRICE'])], resourceType: Annotated[str, Field(description='Resource category name.', examples=['PRODUCT'])], resourceId: Annotated[str, Field(description='Identifier of the audited resource.', examples=['SKU-1001'])], actor: Annotated[str | None, Field(description='Optional actor hint (overridden by verified JWT outside lab).', examples=['admin-1'])] = None, payload: Annotated[dict[str, Any] | None, Field(description='Optional JSON metadata payload for the audit entry.', examples=[{'field': 'listPriceInr'}])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Append an immutable hash-chained record to the MCA audit log."""
            route = '/api/v1/audit'
            return await invoke_tool(client, tool_name='mca_audit_trail_service__append_audit', kind='write', method='POST', route=route, json={'action': action, 'resourceType': resourceType, 'resourceId': resourceId, 'actor': actor, 'payload': payload}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='mca_audit_trail_service__list_audit', description='Query audit trail entries with optional resource, actor, and date filters.', annotations=tool_annotations('read', True))
        async def mca_audit_trail_service__list_audit(resourceType: Annotated[str | None, Field(description='Filter by resource type.', examples=['ORDER'])] = None, resourceId: Annotated[str | None, Field(description='Filter by resource ID.', examples=['ord-1'])] = None, actor: Annotated[str | None, Field(description='Filter by actor identity.', examples=['admin-1'])] = None, from_: Annotated[str | None, Field(description='ISO-8601 start timestamp.', examples=['2026-01-01T00:00:00Z'])] = None, to: Annotated[str | None, Field(description='ISO-8601 end timestamp.', examples=['2026-12-31T23:59:59Z'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
            """Query audit trail entries with optional resource, actor, and date filters."""
            route = '/api/v1/audit'
            return await invoke_tool(client, tool_name='mca_audit_trail_service__list_audit', kind='read', method='GET', route=route, params={'resourceType': resourceType, 'resourceId': resourceId, 'actor': actor, 'from': from_, 'to': to, 'page': page, 'size': size})

        @mcp.tool(name='mca_audit_trail_service__verify_audit_chain', description='Verify SHA-256 hash-chain integrity across the tenant audit ledger.', annotations=tool_annotations('read', True))
        async def mca_audit_trail_service__verify_audit_chain(from_: Annotated[str | None, Field(description='ISO-8601 start timestamp.', examples=['2026-01-01T00:00:00Z'])] = None, to: Annotated[str | None, Field(description='ISO-8601 end timestamp.', examples=['2026-12-31T23:59:59Z'])] = None) -> Any:
            """Verify SHA-256 hash-chain integrity across the tenant audit ledger."""
            route = '/api/v1/audit/verify'
            return await invoke_tool(client, tool_name='mca_audit_trail_service__verify_audit_chain', kind='read', method='GET', route=route, params={'from': from_, 'to': to})

    if selected is None or 'notification-service' in selected or 'notification_service' in selected:
        @mcp.tool(name='notification_service__send_notification', description='Send an SMS, WhatsApp, or email notification to a recipient (requires approval).', annotations=tool_annotations('danger', False))
        async def notification_service__send_notification(channel: Annotated[str, Field(description='Delivery channel: SMS, WHATSAPP, or EMAIL.', examples=['SMS'])], to: Annotated[str, Field(description='Recipient mobile number or email address.', examples=['9000000001'])], template: Annotated[str, Field(description='Registered template code (e.g. ORDER_PLACED).', examples=['ORDER_PLACED'])], params: Annotated[dict[str, Any] | None, Field(description='Template placeholder substitutions.', examples=[{'orderNumber': 'ECS-1001'}])] = None, customerId: Annotated[str | None, Field(description='Customer UUID used to check DPDP marketing consent.', examples=['00000000-0000-0000-0000-000000000010'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Send an SMS, WhatsApp, or email notification to a recipient (requires approval)."""
            route = '/api/v1/notifications'
            return await invoke_tool(client, tool_name='notification_service__send_notification', kind='danger', method='POST', route=route, json={'channel': channel, 'to': to, 'template': template, 'params': params, 'customerId': customerId}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='notification_service__get_notification', description='Fetch delivery status and masked metadata for a notification message ID.', annotations=tool_annotations('read', True))
        async def notification_service__get_notification(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """Fetch delivery status and masked metadata for a notification message ID."""
            route = client.path('/api/v1/notifications/{id}', id=id)
            return await invoke_tool(client, tool_name='notification_service__get_notification', kind='read', method='GET', route=route)

    if selected is None or 'product-service' in selected or 'product_service' in selected:
        @mcp.tool(name='product_service__list_products', description='List catalog products with optional SKU, status, brand, category, and effective-date filters.', annotations=tool_annotations('read', True))
        async def product_service__list_products(sku: Annotated[str | None, Field(description='Filter by exact SKU code.', examples=['SKU-PHONE-001'])] = None, status: Annotated[str | None, Field(description='Filter by lifecycle status (DRAFT, STAGED, ACTIVE, RETIRED).', examples=['ACTIVE'])] = None, brand: Annotated[str | None, Field(description='Filter by brand name.', examples=['SoundLab'])] = None, category: Annotated[str | None, Field(description='Filter by category path prefix.', examples=['electronics/audio'])] = None, asOf: Annotated[str | None, Field(description='ISO-8601 effective timestamp filter.', examples=['2026-06-01T00:00:00Z'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None, sort: Annotated[str | None, Field(description='Sort field (updatedAt or name).', examples=['updatedAt'])] = None) -> Any:
            """List catalog products with optional SKU, status, brand, category, and effective-date filters."""
            route = '/api/v1/products'
            return await invoke_tool(client, tool_name='product_service__list_products', kind='read', method='GET', route=route, params={'sku': sku, 'status': status, 'brand': brand, 'category': category, 'asOf': asOf, 'page': page, 'size': size, 'sort': sort})

        @mcp.tool(name='product_service__get_product', description='Fetch a single catalog product DTO by UUID.', annotations=tool_annotations('read', True))
        async def product_service__get_product(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """Fetch a single catalog product DTO by UUID."""
            route = client.path('/api/v1/products/{id}', id=id)
            return await invoke_tool(client, tool_name='product_service__get_product', kind='read', method='GET', route=route)

        @mcp.tool(name='product_service__create_product', description='Create or update a catalog product in DRAFT or STAGED state.', annotations=tool_annotations('write', False))
        async def product_service__create_product(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], name: Annotated[str, Field(description='Human-readable product title.', examples=['Wireless Noise-Canceling Headphones'])], hsnCode: Annotated[str | None, Field(description='4, 6, or 8 digit HSN tax code.', examples=['85183000'])] = None, brand: Annotated[str | None, Field(description='Product brand.', examples=['SoundLab'])] = None, categoryPath: Annotated[str | None, Field(description='Category path in taxonomy.', examples=['electronics/audio'])] = None, listPriceInr: Annotated[str | None, Field(description='List price in INR decimal string.', examples=['4999.00'])] = None, gstSlab: Annotated[int | None, Field(description='GST tax slab percentage (0, 5, 12, 18, 28).', examples=[18])] = None, publish: Annotated[bool | None, Field(description='Stage product for scheduled activation if true.', examples=[False])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Create or update a catalog product in DRAFT or STAGED state."""
            validate_money(listPriceInr, 'listPriceInr')
            route = '/api/v1/products'
            return await invoke_tool(client, tool_name='product_service__create_product', kind='write', method='POST', route=route, json={'sku': sku, 'name': name, 'hsnCode': hsnCode, 'brand': brand, 'categoryPath': categoryPath, 'listPriceInr': listPriceInr, 'gstSlab': gstSlab, 'publish': publish}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='product_service__activate_product', description='Activate a DRAFT or STAGED product immediately (requires approval).', annotations=tool_annotations('danger', True))
        async def product_service__activate_product(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Activate a DRAFT or STAGED product immediately (requires approval)."""
            route = client.path('/api/v1/products/{id}/activate', id=id)
            return await invoke_tool(client, tool_name='product_service__activate_product', kind='danger', method='PUT', route=route, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='product_service__retire_product', description='Retire a catalog product from active selling (requires approval).', annotations=tool_annotations('danger', True))
        async def product_service__retire_product(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Retire a catalog product from active selling (requires approval)."""
            route = client.path('/api/v1/products/{id}/retire', id=id)
            return await invoke_tool(client, tool_name='product_service__retire_product', kind='danger', method='PUT', route=route, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='product_service__stage_product', description='Move a product into STAGED status awaiting activation.', annotations=tool_annotations('write', True))
        async def product_service__stage_product(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Move a product into STAGED status awaiting activation."""
            route = client.path('/api/v1/products/{id}/stage', id=id)
            return await invoke_tool(client, tool_name='product_service__stage_product', kind='write', method='PUT', route=route, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='product_service__relist_product', description='Relist a retired product back into DRAFT state.', annotations=tool_annotations('write', True))
        async def product_service__relist_product(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Relist a retired product back into DRAFT state."""
            route = client.path('/api/v1/products/{id}/relist', id=id)
            return await invoke_tool(client, tool_name='product_service__relist_product', kind='write', method='PUT', route=route, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'variant-matrix-service' in selected or 'variant_matrix_service' in selected:
        @mcp.tool(name='variant_matrix_service__explode_variants', description='Work out all variant SKUs of a base SKU and store them as a draft matrix (no products are created).', annotations=tool_annotations('write', True))
        async def variant_matrix_service__explode_variants(baseSku: Annotated[str, Field(description='Parent base SKU prefix.', examples=['SKU-TEE'])], axes: Annotated[list[dict[str, Any]], Field(description='Attribute axes list of {name, values}.', examples=[[{'name': 'color', 'values': ['Black', 'Blue']}]])], basePrice: Annotated[str | None, Field(description='Optional base price in INR decimal string.', examples=['999.00'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Work out all variant SKUs of a base SKU and store them as a draft matrix (no products are created)."""
            validate_money(basePrice, 'basePrice')
            route = '/api/v1/catalog/variants/explode'
            return await invoke_tool(client, tool_name='variant_matrix_service__explode_variants', kind='write', method='POST', route=route, json={'baseSku': baseSku, 'axes': axes, 'basePrice': basePrice}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='variant_matrix_service__materialize_variants', description='Persist and publish generated variant SKUs under a base SKU.', annotations=tool_annotations('write', False))
        async def variant_matrix_service__materialize_variants(baseSku: Annotated[str, Field(description='Parent base SKU prefix.', examples=['SKU-TEE'])], baseName: Annotated[str | None, Field(description='Base product title.', examples=['Classic Cotton Tee'])] = None, hsnCode: Annotated[str | None, Field(description='HSN tax code.', examples=['6109'])] = None, brand: Annotated[str | None, Field(description='Brand name.', examples=['Nova'])] = None, categoryPath: Annotated[str | None, Field(description='Category taxonomy path.', examples=['apparel/tshirts'])] = None, gstSlab: Annotated[int | None, Field(description='GST percentage slab (e.g. 5, 12, 18).', examples=[12])] = None, matrix: Annotated[dict[str, Any] | None, Field(description='Variant matrix Request object with axes and basePrice.', examples=[{'axes': [{'name': 'color', 'values': ['Black']}]}])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Persist and publish generated variant SKUs under a base SKU."""
            route = client.path('/api/v1/catalog/variants/{baseSku}/materialize', baseSku=baseSku)
            return await invoke_tool(client, tool_name='variant_matrix_service__materialize_variants', kind='write', method='POST', route=route, json={'baseName': baseName, 'hsnCode': hsnCode, 'brand': brand, 'categoryPath': categoryPath, 'gstSlab': gstSlab, 'matrix': matrix}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'serial-imei-tracking-service' in selected or 'serial_imei_tracking_service' in selected:
        @mcp.tool(name='serial_imei_tracking_service__ingest_imei', description="Register an electronics unit's IMEI and serial number against a SKU.", annotations=tool_annotations('write', False))
        async def serial_imei_tracking_service__ingest_imei(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], imei1: Annotated[str, Field(description='Primary 15-digit Luhn-valid IMEI.', examples=['356938035643809'])], imei2: Annotated[str | None, Field(description='Optional secondary dual-SIM IMEI.', examples=['356938035643817'])] = None, serial: Annotated[str | None, Field(description='Manufacturer hardware serial number.', examples=['SN-0001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Register an electronics unit's IMEI and serial number against a SKU."""
            route = '/api/v1/imei/ingest'
            return await invoke_tool(client, tool_name='serial_imei_tracking_service__ingest_imei', kind='write', method='POST', route=route, json={'sku': sku, 'imei1': imei1, 'imei2': imei2, 'serial': serial}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='serial_imei_tracking_service__get_imei', description='Look up lifecycle status and order linkage for a device IMEI.', annotations=tool_annotations('read', True))
        async def serial_imei_tracking_service__get_imei(imei: Annotated[str, Field(description='15-digit IMEI to look up.', examples=['356938035643809'])]) -> Any:
            """Look up lifecycle status and order linkage for a device IMEI."""
            route = client.path('/api/v1/imei/{imei}', imei=imei)
            return await invoke_tool(client, tool_name='serial_imei_tracking_service__get_imei', kind='read', method='GET', route=route)

    if selected is None or 'b2b-tiered-catalog-service' in selected or 'b2b_tiered_catalog_service' in selected:
        @mcp.tool(name='b2b_tiered_catalog_service__b2b_quote', description='Compute volume-tiered unit price and MOQ eligibility for a B2B SKU.', annotations=tool_annotations('read', True))
        async def b2b_tiered_catalog_service__b2b_quote(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], qty: Annotated[int, Field(description='Requested order quantity.', examples=[25])], accountId: Annotated[str | None, Field(description='Optional B2B account UUID.', examples=['00000000-0000-0000-0000-000000000010'])] = None, moq: Annotated[int | None, Field(description='Lab-only override MOQ.')] = None, tiers: Annotated[list[dict[str, Any]] | None, Field(description='Lab-only tier overrides.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Compute volume-tiered unit price and MOQ eligibility for a B2B SKU."""
            route = '/api/v1/catalog/b2b/quote'
            return await invoke_tool(client, tool_name='b2b_tiered_catalog_service__b2b_quote', kind='read', method='POST', route=route, json={'sku': sku, 'qty': qty, 'accountId': accountId, 'moq': moq, 'tiers': tiers}, idempotency_key=idempotency_key)

        @mcp.tool(name='b2b_tiered_catalog_service__get_b2b_tiers', description='List configured B2B quantity discount tiers for a SKU.', annotations=tool_annotations('read', True))
        async def b2b_tiered_catalog_service__get_b2b_tiers(sku: Annotated[str, Field(description='Catalog SKU code.', examples=['SKU-PHONE-001'])]) -> Any:
            """List configured B2B quantity discount tiers for a SKU."""
            route = '/api/v1/catalog/b2b/tiers'
            return await invoke_tool(client, tool_name='b2b_tiered_catalog_service__get_b2b_tiers', kind='read', method='GET', route=route, params={'sku': sku})

        @mcp.tool(name='b2b_tiered_catalog_service__upsert_b2b_tiers', description='Create or update B2B volume pricing tiers for a SKU.', annotations=tool_annotations('write', False))
        async def b2b_tiered_catalog_service__upsert_b2b_tiers(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], moq: Annotated[int, Field(description='Minimum order quantity (at least 1).', examples=[10])], tiers: Annotated[list[dict[str, Any]], Field(description='Tiers as {minQty, unitPrice}; prices as decimal strings.', examples=[[{'minQty': 10, 'unitPrice': '899.00'}]])], accountTier: Annotated[str | None, Field(description='Account tier the prices apply to; default STANDARD.', examples=['GOLD'])] = None, validFrom: Annotated[str | None, Field(description='ISO-8601 start of validity.', examples=['2026-01-01T00:00:00Z'])] = None, validTo: Annotated[str | None, Field(description='ISO-8601 end of validity.', examples=['2026-12-31T23:59:59Z'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Create or update B2B volume pricing tiers for a SKU."""
            route = '/api/v1/catalog/b2b/tiers'
            return await invoke_tool(client, tool_name='b2b_tiered_catalog_service__upsert_b2b_tiers', kind='write', method='POST', route=route, json={'sku': sku, 'moq': moq, 'tiers': tiers, 'accountTier': accountTier, 'validFrom': validFrom, 'validTo': validTo}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'component-bundle-service' in selected or 'component_bundle_service' in selected:
        @mcp.tool(name='component_bundle_service__price_bundle', description='Calculate combined component pricing and bundle discount without side effects.', annotations=tool_annotations('read', True))
        async def component_bundle_service__price_bundle(bundleSku: Annotated[str | None, Field(description='Stored bundle SKU to price from catalog.', examples=['BND-WFH-01'])] = None, components: Annotated[list[dict[str, Any]] | None, Field(description='Lab-only component price list.')] = None, bundleDiscountPct: Annotated[str | None, Field(description='Lab-only bundle discount percentage.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Calculate combined component pricing and bundle discount without side effects."""
            validate_money(bundleDiscountPct, 'bundleDiscountPct')
            route = '/api/v1/catalog/bundles/price'
            return await invoke_tool(client, tool_name='component_bundle_service__price_bundle', kind='read', method='POST', route=route, json={'bundleSku': bundleSku, 'components': components, 'bundleDiscountPct': bundleDiscountPct}, idempotency_key=idempotency_key)

        @mcp.tool(name='component_bundle_service__upsert_bundle', description='Create or replace a BOM bundle definition and discount percentage.', annotations=tool_annotations('write', False))
        async def component_bundle_service__upsert_bundle(bundleSku: Annotated[str, Field(description='Bundle SKU identifier.', examples=['BND-WFH-01'])], components: Annotated[list[dict[str, Any]], Field(description='Component items with sku and qty.', examples=[[{'sku': 'SKU-MON-1', 'qty': 1}]])], bundleDiscountPct: Annotated[str | None, Field(description='Bundle discount percentage (0..90).', examples=['10.00'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Create or replace a BOM bundle definition and discount percentage."""
            validate_money(bundleDiscountPct, 'bundleDiscountPct')
            route = '/api/v1/catalog/bundles'
            return await invoke_tool(client, tool_name='component_bundle_service__upsert_bundle', kind='write', method='POST', route=route, json={'bundleSku': bundleSku, 'components': components, 'bundleDiscountPct': bundleDiscountPct}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='component_bundle_service__get_bundle', description='Fetch a stored bundle definition and component breakdown.', annotations=tool_annotations('read', True))
        async def component_bundle_service__get_bundle(bundleSku: Annotated[str, Field(description='Bundle SKU identifier.', examples=['BND-WFH-01'])]) -> Any:
            """Fetch a stored bundle definition and component breakdown."""
            route = client.path('/api/v1/catalog/bundles/{bundleSku}', bundleSku=bundleSku)
            return await invoke_tool(client, tool_name='component_bundle_service__get_bundle', kind='read', method='GET', route=route)

    if selected is None or 'cpq-rule-engine' in selected or 'cpq_rule_engine' in selected:
        @mcp.tool(name='cpq_rule_engine__evaluate_cpq', description='Evaluate CPQ compatibility rules for a parent SKU and selected options.', annotations=tool_annotations('read', True))
        async def cpq_rule_engine__evaluate_cpq(parentSku: Annotated[str, Field(description='Parent configurable product SKU.', examples=['SKU-LAPTOP-1'])], selected: Annotated[list[str] | None, Field(description='Selected child option SKUs.', examples=[['RAM-32G', 'SSD-1TB']])] = None, rules: Annotated[list[dict[str, Any]] | None, Field(description='Lab-only inline compatibility rules.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Evaluate CPQ compatibility rules for a parent SKU and selected options."""
            route = '/api/v1/catalog/cpq/evaluate'
            return await invoke_tool(client, tool_name='cpq_rule_engine__evaluate_cpq', kind='read', method='POST', route=route, json={'parentSku': parentSku, 'selected': selected, 'rules': rules}, idempotency_key=idempotency_key)

        @mcp.tool(name='cpq_rule_engine__upsert_cpq_rules', description='Store ALLOW or EXCLUDE compatibility rules for a parent SKU.', annotations=tool_annotations('write', False))
        async def cpq_rule_engine__upsert_cpq_rules(parentSku: Annotated[str, Field(description='Parent configurable SKU.', examples=['SKU-LAPTOP-1'])], rules: Annotated[list[dict[str, Any]], Field(description='Compatibility rule entries (ALLOW/EXCLUDE).', examples=[[{'childSku': 'RAM-32G', 'ruleType': 'ALLOW'}]])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Store ALLOW or EXCLUDE compatibility rules for a parent SKU."""
            route = '/api/v1/catalog/cpq/rules'
            return await invoke_tool(client, tool_name='cpq_rule_engine__upsert_cpq_rules', kind='write', method='POST', route=route, json={'parentSku': parentSku, 'rules': rules}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='cpq_rule_engine__get_cpq_rules', description='List configured CPQ compatibility rules for a parent SKU.', annotations=tool_annotations('read', True))
        async def cpq_rule_engine__get_cpq_rules(parentSku: Annotated[str, Field(description='Parent configurable SKU.', examples=['SKU-LAPTOP-1'])]) -> Any:
            """List configured CPQ compatibility rules for a parent SKU."""
            route = client.path('/api/v1/catalog/cpq/rules/{parentSku}', parentSku=parentSku)
            return await invoke_tool(client, tool_name='cpq_rule_engine__get_cpq_rules', kind='read', method='GET', route=route)

    if selected is None or 'dynamic-schema-engine' in selected or 'dynamic_schema_engine' in selected:
        @mcp.tool(name='dynamic_schema_engine__validate_schema', description='Validate product attributes against a stored category JSON Schema.', annotations=tool_annotations('read', True))
        async def dynamic_schema_engine__validate_schema(instance: Annotated[dict[str, Any], Field(description='Attribute JSON document to validate.', examples=[{'ramGb': 16}])], categoryPath: Annotated[str | None, Field(description='Stored category path whose schema applies.', examples=['electronics/laptop'])] = None, schema: Annotated[dict[str, Any] | None, Field(description='Lab-only inline JSON Schema.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Validate product attributes against a stored category JSON Schema."""
            route = '/api/v1/catalog/schema/validate'
            return await invoke_tool(client, tool_name='dynamic_schema_engine__validate_schema', kind='read', method='POST', route=route, json={'instance': instance, 'categoryPath': categoryPath, 'schema': schema}, idempotency_key=idempotency_key)

        @mcp.tool(name='dynamic_schema_engine__list_schema_categories', description='Fetch the registered JSON Schema for a catalog category path.', annotations=tool_annotations('read', True))
        async def dynamic_schema_engine__list_schema_categories(categoryPath: Annotated[str, Field(description='Category taxonomy path to fetch schema for.', examples=['electronics/laptop'])]) -> Any:
            """Fetch the registered JSON Schema for a catalog category path."""
            route = '/api/v1/catalog/schema/categories'
            return await invoke_tool(client, tool_name='dynamic_schema_engine__list_schema_categories', kind='read', method='GET', route=route, params={'categoryPath': categoryPath})

        @mcp.tool(name='dynamic_schema_engine__upsert_schema_category', description='Register or update a JSON Schema for a catalog category path.', annotations=tool_annotations('write', False))
        async def dynamic_schema_engine__upsert_schema_category(categoryPath: Annotated[str, Field(description='Category path identifier.', examples=['electronics/laptop'])], schema: Annotated[dict[str, Any], Field(description='JSON Schema Draft-07 object.', examples=[{'type': 'object'}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Register or update a JSON Schema for a catalog category path."""
            route = '/api/v1/catalog/schema/categories'
            return await invoke_tool(client, tool_name='dynamic_schema_engine__upsert_schema_category', kind='write', method='POST', route=route, json={'categoryPath': categoryPath, 'schema': schema}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'offer-promotion-service' in selected or 'offer_promotion_service' in selected:
        @mcp.tool(name='offer_promotion_service__create_offer', description='Create a promotional offer or coupon campaign.', annotations=tool_annotations('write', False))
        async def offer_promotion_service__create_offer(offerCode: Annotated[str, Field(description='Unique promotional code.', examples=['SAVE10'])], discountKind: Annotated[str, Field(description='Discount type: PERCENT or FLAT.', examples=['PERCENT'])], discountValue: Annotated[str, Field(description='Discount percentage (<=90) or flat INR amount.', examples=['10.00'])], offerType: Annotated[str | None, Field(description='Offer classification (COUPON, FESTIVAL).', examples=['COUPON'])] = None, validFrom: Annotated[str | None, Field(description='ISO-8601 activation start timestamp.', examples=['2026-01-01T00:00:00Z'])] = None, validTo: Annotated[str | None, Field(description='ISO-8601 expiration timestamp.', examples=['2026-12-31T23:59:59Z'])] = None, sku: Annotated[str | None, Field(description='Optional target SKU.', examples=['SKU-PHONE-001'])] = None, productId: Annotated[str | None, Field(description='Optional target product UUID.')] = None, categoryPath: Annotated[str | None, Field(description='Optional target category path.', examples=['electronics'])] = None, maxUses: Annotated[int | None, Field(description='Optional redemption cap.', examples=[1000])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Create a promotional offer or coupon campaign."""
            validate_money(discountValue, 'discountValue')
            route = '/api/v1/offers'
            return await invoke_tool(client, tool_name='offer_promotion_service__create_offer', kind='write', method='POST', route=route, json={'offerCode': offerCode, 'discountKind': discountKind, 'discountValue': discountValue, 'offerType': offerType, 'validFrom': validFrom, 'validTo': validTo, 'sku': sku, 'productId': productId, 'categoryPath': categoryPath, 'maxUses': maxUses}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='offer_promotion_service__list_offers', description='List promotional offers, newest first.', annotations=tool_annotations('read', True))
        async def offer_promotion_service__list_offers(status: Annotated[str | None, Field(description='SCHEDULED, ACTIVE, EXPIRED or CANCELLED.', examples=['ACTIVE'])] = None, sku: Annotated[str | None, Field(description='Only offers limited to this SKU.', examples=['SKU-PHONE-001'])] = None, offerCode: Annotated[str | None, Field(description='Exact offer code.', examples=['SAVE10'])] = None, asOf: Annotated[str | None, Field(description='ISO-8601 time at which the offer must be valid.', examples=['2026-06-01T00:00:00Z'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
            """List promotional offers, newest first."""
            route = '/api/v1/offers'
            return await invoke_tool(client, tool_name='offer_promotion_service__list_offers', kind='read', method='GET', route=route, params={'status': status, 'sku': sku, 'offerCode': offerCode, 'asOf': asOf, 'page': page, 'size': size})

        @mcp.tool(name='offer_promotion_service__cancel_offer', description='Cancel an active or scheduled promotional offer.', annotations=tool_annotations('write', True))
        async def offer_promotion_service__cancel_offer(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Cancel an active or scheduled promotional offer."""
            route = client.path('/api/v1/offers/{id}/cancel', id=id)
            return await invoke_tool(client, tool_name='offer_promotion_service__cancel_offer', kind='write', method='PUT', route=route, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'temporal-activation-service' in selected or 'temporal_activation_service' in selected:
        @mcp.tool(name='temporal_activation_service__time_travel', description='Preview active products, offers, and Solr filter state at a target timestamp.', annotations=tool_annotations('read', True))
        async def temporal_activation_service__time_travel(asOf: Annotated[str, Field(description='ISO-8601 point-in-time timestamp.', examples=['2026-06-15T12:00:00Z'])]) -> Any:
            """Preview active products, offers, and Solr filter state at a target timestamp."""
            route = '/api/v1/catalog/time-travel'
            return await invoke_tool(client, tool_name='temporal_activation_service__time_travel', kind='read', method='GET', route=route, params={'asOf': asOf})

    if selected is None or 'media-dam-service' in selected or 'media_dam_service' in selected:
        @mcp.tool(name='media_dam_service__health', description='Check the API gateway; media DAM has no public endpoint of its own to probe.', annotations=tool_annotations('read', True))
        async def media_dam_service__health() -> Any:
            """Check the API gateway; media DAM has no public endpoint of its own to probe."""
            route = '/healthz'
            return await invoke_tool(client, tool_name='media_dam_service__health', kind='read', method='GET', route=route)

        @mcp.tool(name='media_dam_service__get_media_asset', description='Fetch uploaded media asset dimensions, MIME type, and pre-signed URLs.', annotations=tool_annotations('read', True))
        async def media_dam_service__get_media_asset(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """Fetch uploaded media asset dimensions, MIME type, and pre-signed URLs."""
            route = client.path('/api/v1/catalog/media/{id}', id=id)
            return await invoke_tool(client, tool_name='media_dam_service__get_media_asset', kind='read', method='GET', route=route)

    if selected is None or 'bulk-catalog-import-service' in selected or 'bulk_catalog_import_service' in selected:
        @mcp.tool(name='bulk_catalog_import_service__health', description='Check the API gateway; bulk catalog import has no public endpoint of its own to probe.', annotations=tool_annotations('read', True))
        async def bulk_catalog_import_service__health() -> Any:
            """Check the API gateway; bulk catalog import has no public endpoint of its own to probe."""
            route = '/healthz'
            return await invoke_tool(client, tool_name='bulk_catalog_import_service__health', kind='read', method='GET', route=route)

        @mcp.tool(name='bulk_catalog_import_service__get_import_job', description='Inspect status, processed row counts, and validation errors for a bulk import job.', annotations=tool_annotations('read', True))
        async def bulk_catalog_import_service__get_import_job(jobId: Annotated[str, Field(description='Bulk import job UUID.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """Inspect status, processed row counts, and validation errors for a bulk import job."""
            route = client.path('/api/v1/catalog/imports/{jobId}', jobId=jobId)
            return await invoke_tool(client, tool_name='bulk_catalog_import_service__get_import_job', kind='read', method='GET', route=route)

    if selected is None or 'catalog-sync-publisher' in selected or 'catalog_sync_publisher' in selected:
        @mcp.tool(name='catalog_sync_publisher__health', description='Check the API gateway; catalog sync publisher has no public endpoint of its own to probe.', annotations=tool_annotations('read', True))
        async def catalog_sync_publisher__health() -> Any:
            """Check the API gateway; catalog sync publisher has no public endpoint of its own to probe."""
            route = '/healthz'
            return await invoke_tool(client, tool_name='catalog_sync_publisher__health', kind='read', method='GET', route=route)

    if selected is None or 'cart-service' in selected or 'cart_service' in selected:
        @mcp.tool(name='cart_service__get_cart', description='Fetch cart items with server-computed effective pricing.', annotations=tool_annotations('read', True))
        async def cart_service__get_cart(cartId: Annotated[str, Field(description='Cart identifier.', examples=['cart-1001'])]) -> Any:
            """Fetch cart items with server-computed effective pricing."""
            route = client.path('/api/v1/carts/{cartId}', cartId=cartId)
            return await invoke_tool(client, tool_name='cart_service__get_cart', kind='read', method='GET', route=route)

        @mcp.tool(name='cart_service__add_cart_item', description='Add a SKU line to a shopping cart (pricing is resolved server-side).', annotations=tool_annotations('write', False))
        async def cart_service__add_cart_item(cartId: Annotated[str, Field(description='Cart identifier.', examples=['cart-1001'])], sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], qty: Annotated[int, Field(description='Quantity to add (1..99).', examples=[1])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Add a SKU line to a shopping cart (pricing is resolved server-side)."""
            route = client.path('/api/v1/carts/{cartId}/items', cartId=cartId)
            return await invoke_tool(client, tool_name='cart_service__add_cart_item', kind='write', method='POST', route=route, json={'sku': sku, 'qty': qty}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='cart_service__update_cart_item', description='Update the quantity of an existing cart line item.', annotations=tool_annotations('write', True))
        async def cart_service__update_cart_item(cartId: Annotated[str, Field(description='Cart identifier.', examples=['cart-1001'])], sku: Annotated[str, Field(description='SKU code to update.', examples=['SKU-PHONE-001'])], qty: Annotated[int, Field(description='New quantity, 0 to 99; 0 removes the line.', examples=[2])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Update the quantity of an existing cart line item."""
            route = client.path('/api/v1/carts/{cartId}/items/{sku}', cartId=cartId, sku=sku)
            return await invoke_tool(client, tool_name='cart_service__update_cart_item', kind='write', method='PUT', route=route, json={'qty': qty}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='cart_service__remove_cart_item', description='Remove a SKU line from a shopping cart.', annotations=tool_annotations('write', True))
        async def cart_service__remove_cart_item(cartId: Annotated[str, Field(description='Cart identifier.', examples=['cart-1001'])], sku: Annotated[str, Field(description='SKU code to remove from the cart.', examples=['SKU-PHONE-001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Remove a SKU line from a shopping cart."""
            route = client.path('/api/v1/carts/{cartId}/items/{sku}', cartId=cartId, sku=sku)
            return await invoke_tool(client, tool_name='cart_service__remove_cart_item', kind='write', method='DELETE', route=route, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'checkout-service' in selected or 'checkout_service' in selected:
        @mcp.tool(name='checkout_service__create_checkout_intent', description='Create a checkout intent after validating pincode and COD rules against cart totals.', annotations=tool_annotations('write', False))
        async def checkout_service__create_checkout_intent(cartId: Annotated[str, Field(description='Shopping cart identifier.', examples=['cart-1001'])], pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])], paymentMode: Annotated[str, Field(description='Payment mode (UPI, CARD, NETBANKING, COD).', examples=['UPI'])], gstin: Annotated[str | None, Field(description='Optional buyer B2B 15-character GSTIN.', examples=['27ABCDE1234F1Z0'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Create a checkout intent after validating pincode and COD rules against cart totals."""
            route = '/api/v1/checkout/intent'
            return await invoke_tool(client, tool_name='checkout_service__create_checkout_intent', kind='write', method='POST', route=route, json={'cartId': cartId, 'pincode': pincode, 'paymentMode': paymentMode, 'gstin': gstin}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='checkout_service__get_checkout_intent', description='Retrieve an active checkout intent from Redis.', annotations=tool_annotations('read', True))
        async def checkout_service__get_checkout_intent(checkoutId: Annotated[str, Field(description='Checkout intent UUID.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """Retrieve an active checkout intent from Redis."""
            route = client.path('/api/v1/checkout/{checkoutId}', checkoutId=checkoutId)
            return await invoke_tool(client, tool_name='checkout_service__get_checkout_intent', kind='read', method='GET', route=route)

    if selected is None or 'order-orchestrator' in selected or 'order_orchestrator' in selected:
        @mcp.tool(name='order_orchestrator__place_order', description='Place an order through the checkout saga (the suite sets prices and taxes; requires approval).', annotations=tool_annotations('danger', True))
        async def order_orchestrator__place_order(cartId: Annotated[str, Field(description='Cart identifier containing line items.', examples=['cart-1001'])], pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])], paymentMode: Annotated[str, Field(description='Payment mode (UPI, CARD, NETBANKING, COD).', examples=['UPI'])], lines: Annotated[list[dict[str, Any]] | None, Field(description='Optional explicit line items [{sku, qty}].', examples=[[{'sku': 'SKU-PHONE-001', 'qty': 1}]])] = None, checkoutId: Annotated[str | None, Field(description='Optional checkout intent ID.', examples=['00000000-0000-0000-0000-000000000001'])] = None, addressLine: Annotated[str | None, Field(description='Delivery address, at most 512 characters.', examples=['12 MG Road, Bengaluru'])] = None, buyerGstin: Annotated[str | None, Field(description='Buyer GSTIN for a B2B tax invoice.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Place an order through the checkout saga (the suite sets prices and taxes; requires approval)."""
            route = '/api/v1/orders'
            return await invoke_tool(client, tool_name='order_orchestrator__place_order', kind='danger', method='POST', route=route, json={'cartId': cartId, 'pincode': pincode, 'paymentMode': paymentMode, 'lines': lines, 'checkoutId': checkoutId, 'addressLine': addressLine, 'buyerGstin': buyerGstin}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='order_orchestrator__list_orders', description='List orders for the current buyer or admin view with pagination.', annotations=tool_annotations('read', True))
        async def order_orchestrator__list_orders(customer: Annotated[str | None, Field(description="'me' for the caller's own orders; 'all' for the whole tenant (OMS_ADMIN only).", examples=['me'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
            """List orders for the current buyer or admin view with pagination."""
            route = '/api/v1/orders'
            return await invoke_tool(client, tool_name='order_orchestrator__list_orders', kind='read', method='GET', route=route, params={'customer': customer, 'page': page, 'size': size})

        @mcp.tool(name='order_orchestrator__get_order', description='Fetch a single order view with per-line tax breakdown.', annotations=tool_annotations('read', True))
        async def order_orchestrator__get_order(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """Fetch a single order view with per-line tax breakdown."""
            route = client.path('/api/v1/orders/{id}', id=id)
            return await invoke_tool(client, tool_name='order_orchestrator__get_order', kind='read', method='GET', route=route)

        @mcp.tool(name='order_orchestrator__dispatch_order', description='Dispatch an order: takes the stock out, captures the authorised payment and issues the invoice (requires approval).', annotations=tool_annotations('danger', True))
        async def order_orchestrator__dispatch_order(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Dispatch an order: takes the stock out, captures the authorised payment and issues the invoice (requires approval)."""
            route = client.path('/api/v1/orders/{id}/dispatch', id=id)
            return await invoke_tool(client, tool_name='order_orchestrator__dispatch_order', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='order_orchestrator__cancel_order', description='Cancel an un-dispatched order and compensate stock, payment, and WMS wave (requires approval).', annotations=tool_annotations('danger', True))
        async def order_orchestrator__cancel_order(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], reason: Annotated[str | None, Field(description='Optional cancellation reason.', examples=['Customer cancelled before dispatch'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Cancel an un-dispatched order and compensate stock, payment, and WMS wave (requires approval)."""
            body = {'reason': reason} if reason is not None else None
            route = client.path('/api/v1/orders/{id}/cancel', id=id)
            return await invoke_tool(client, tool_name='order_orchestrator__cancel_order', kind='danger', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='order_orchestrator__get_order_saga', description='Show each checkout step of an order and where it failed (OMS_ADMIN).', annotations=tool_annotations('read', True))
        async def order_orchestrator__get_order_saga(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """Show each checkout step of an order and where it failed (OMS_ADMIN)."""
            route = client.path('/api/v1/orders/{id}/saga', id=id)
            return await invoke_tool(client, tool_name='order_orchestrator__get_order_saga', kind='read', method='GET', route=route)

        @mcp.tool(name='order_orchestrator__suggest_recommendations', description='Compute cross-sell and up-sell merchandising suggestions for cart SKUs.', annotations=tool_annotations('read', True))
        async def order_orchestrator__suggest_recommendations(skus: Annotated[list[str], Field(description='SKUs currently in cart.', examples=[['SKU-PHONE-001']])], customerId: Annotated[str | None, Field(description='Optional customer identifier.', examples=['buyer-1'])] = None, limit: Annotated[int | None, Field(description='Maximum suggestions (1..12).', examples=[5])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Compute cross-sell and up-sell merchandising suggestions for cart SKUs."""
            route = '/api/v1/recommendations'
            return await invoke_tool(client, tool_name='order_orchestrator__suggest_recommendations', kind='read', method='POST', route=route, json={'skus': skus, 'customerId': customerId, 'limit': limit}, idempotency_key=idempotency_key)

    if selected is None or 'dynamic-price-engine' in selected or 'dynamic_price_engine' in selected:
        @mcp.tool(name='dynamic_price_engine__calculate_price', description='Calculate effective unit and line price server-side from price book, offers, and loyalty.', annotations=tool_annotations('read', True))
        async def dynamic_price_engine__calculate_price(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], qty: Annotated[int | None, Field(description='Line quantity (1..99).', examples=[1])] = None, offerCodes: Annotated[list[str] | None, Field(description='Optional promotional coupon codes.', examples=[['SAVE10']])] = None, redeemLoyalty: Annotated[bool | None, Field(description='Whether to apply eligible loyalty discount.', examples=[False])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Calculate effective unit and line price server-side from price book, offers, and loyalty."""
            route = '/api/v1/prices/calculate'
            return await invoke_tool(client, tool_name='dynamic_price_engine__calculate_price', kind='read', method='POST', route=route, json={'sku': sku, 'qty': qty, 'offerCodes': offerCodes, 'redeemLoyalty': redeemLoyalty}, idempotency_key=idempotency_key)

    if selected is None or 'atp-inventory-service' in selected or 'atp_inventory_service' in selected:
        @mcp.tool(name='atp_inventory_service__lock_stock', description='Reserve stock directly. Not needed before place_order, which reserves its own stock.', annotations=tool_annotations('write', False))
        async def atp_inventory_service__lock_stock(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], qty: Annotated[int, Field(description='Quantity to reserve (1..99).', examples=[1])], orderId: Annotated[str | None, Field(description='Order UUID associated with the reservation.', examples=['00000000-0000-0000-0000-000000000001'])] = None, warehouse: Annotated[str | None, Field(description='Warehouse code.', examples=['NDC-HR'])] = None, holdMinutes: Annotated[int | None, Field(description='How long to hold the stock; default 15 minutes.', examples=[15])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Reserve stock directly. Not needed before place_order, which reserves its own stock."""
            route = '/api/v1/inventory/lock'
            return await invoke_tool(client, tool_name='atp_inventory_service__lock_stock', kind='write', method='POST', route=route, json={'sku': sku, 'qty': qty, 'orderId': orderId, 'warehouse': warehouse, 'holdMinutes': holdMinutes}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='atp_inventory_service__unlock_stock', description='Release an existing inventory reservation back to available stock.', annotations=tool_annotations('write', True))
        async def atp_inventory_service__unlock_stock(reservationId: Annotated[str | None, Field(description='Reservation to release.', examples=['00000000-0000-0000-0000-000000000001'])] = None, orderId: Annotated[str | None, Field(description='Release everything this order still holds.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Release an existing inventory reservation back to available stock."""
            route = '/api/v1/inventory/unlock'
            return await invoke_tool(client, tool_name='atp_inventory_service__unlock_stock', kind='write', method='POST', route=route, json={'reservationId': reservationId, 'orderId': orderId}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='atp_inventory_service__commit_stock', description='Take reserved stock out for good. dispatch_order does this itself.', annotations=tool_annotations('danger', True))
        async def atp_inventory_service__commit_stock(orderId: Annotated[str | None, Field(description='Commit every reservation of this order.', examples=['00000000-0000-0000-0000-000000000001'])] = None, reservationId: Annotated[str | None, Field(description='Commit one reservation.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Take reserved stock out for good. dispatch_order does this itself."""
            route = '/api/v1/inventory/commit'
            return await invoke_tool(client, tool_name='atp_inventory_service__commit_stock', kind='danger', method='POST', route=route, json={'orderId': orderId, 'reservationId': reservationId}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='atp_inventory_service__get_stock', description='Check how many units of a SKU can still be promised.', annotations=tool_annotations('read', True))
        async def atp_inventory_service__get_stock(sku: Annotated[str, Field(description='Catalog SKU code.', examples=['SKU-PHONE-001'])], warehouse: Annotated[str | None, Field(description='Warehouse code; default is the main warehouse.', examples=['NDC-HR'])] = None) -> Any:
            """Check how many units of a SKU can still be promised."""
            route = client.path('/api/v1/inventory/stock/{sku}', sku=sku)
            return await invoke_tool(client, tool_name='atp_inventory_service__get_stock', kind='read', method='GET', route=route, params={'warehouse': warehouse})

    if selected is None or 'wms-fulfillment-service' in selected or 'wms_fulfillment_service' in selected:
        @mcp.tool(name='wms_fulfillment_service__create_wave', description='Release a warehouse pick wave. place_order already creates one for its order.', annotations=tool_annotations('write', False))
        async def wms_fulfillment_service__create_wave(orderId: Annotated[str, Field(description='Order UUID the wave ships.', examples=['00000000-0000-0000-0000-000000000001'])], lines: Annotated[list[dict[str, Any]], Field(description='Pick lines as {sku, bin, qty}.', examples=[[{'sku': 'SKU-PHONE-001', 'bin': 'A-01', 'qty': 1}]])], warehouse: Annotated[str | None, Field(description='Warehouse code.', examples=['NDC-HR'])] = None, originPincode: Annotated[str | None, Field(description='Warehouse pincode.', examples=['122001'])] = None, destinationPincode: Annotated[str | None, Field(description='Delivery pincode.', examples=['560001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Release a warehouse pick wave. place_order already creates one for its order."""
            route = '/api/v1/wms/waves'
            return await invoke_tool(client, tool_name='wms_fulfillment_service__create_wave', kind='write', method='POST', route=route, json={'orderId': orderId, 'lines': lines, 'warehouse': warehouse, 'originPincode': originPincode, 'destinationPincode': destinationPincode}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='wms_fulfillment_service__list_waves_for_order', description='List the pick waves of an order and their status.', annotations=tool_annotations('read', True))
        async def wms_fulfillment_service__list_waves_for_order(orderId: Annotated[str, Field(description='Order UUID.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """List the pick waves of an order and their status."""
            route = '/api/v1/wms/waves'
            return await invoke_tool(client, tool_name='wms_fulfillment_service__list_waves_for_order', kind='read', method='GET', route=route, params={'orderId': orderId})

        @mcp.tool(name='wms_fulfillment_service__pick_wave', description='Mark a released WMS wave as PICKED.', annotations=tool_annotations('write', True))
        async def wms_fulfillment_service__pick_wave(waveId: Annotated[str, Field(description='WMS wave UUID.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Mark a released WMS wave as PICKED."""
            route = client.path('/api/v1/wms/waves/{waveId}/pick', waveId=waveId)
            return await invoke_tool(client, tool_name='wms_fulfillment_service__pick_wave', kind='write', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='wms_fulfillment_service__pack_wave', description='Mark a picked WMS wave as PACKED.', annotations=tool_annotations('write', True))
        async def wms_fulfillment_service__pack_wave(waveId: Annotated[str, Field(description='WMS wave UUID.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Mark a picked WMS wave as PACKED."""
            route = client.path('/api/v1/wms/waves/{waveId}/pack', waveId=waveId)
            return await invoke_tool(client, tool_name='wms_fulfillment_service__pack_wave', kind='write', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='wms_fulfillment_service__ship_wave', description='Mark a packed WMS wave as SHIPPED. Payment capture starts from create_waybill or dispatch_order, not from here.', annotations=tool_annotations('write', True))
        async def wms_fulfillment_service__ship_wave(waveId: Annotated[str, Field(description='WMS wave UUID.', examples=['00000000-0000-0000-0000-000000000001'])], carrier: Annotated[str | None, Field(description='Carrier code.', examples=['LAB'])] = None, awb: Annotated[str | None, Field(description='AWB number from create_waybill.', examples=['LAB-123456'])] = None, originPincode: Annotated[str | None, Field(description='Warehouse pincode.', examples=['122001'])] = None, destinationPincode: Annotated[str | None, Field(description='Delivery pincode.', examples=['560001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Mark a packed WMS wave as SHIPPED. Payment capture starts from create_waybill or dispatch_order, not from here."""
            route = client.path('/api/v1/wms/waves/{waveId}/ship', waveId=waveId)
            return await invoke_tool(client, tool_name='wms_fulfillment_service__ship_wave', kind='write', method='POST', route=route, json={'carrier': carrier, 'awb': awb, 'originPincode': originPincode, 'destinationPincode': destinationPincode}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='wms_fulfillment_service__cancel_wave', description='Cancel an unshipped WMS wave.', annotations=tool_annotations('write', True))
        async def wms_fulfillment_service__cancel_wave(waveId: Annotated[str, Field(description='WMS wave UUID.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Cancel an unshipped WMS wave."""
            route = client.path('/api/v1/wms/waves/{waveId}/cancel', waveId=waveId)
            return await invoke_tool(client, tool_name='wms_fulfillment_service__cancel_wave', kind='write', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'ondc-seller-gateway' in selected or 'ondc_seller_gateway' in selected:
        @mcp.tool(name='ondc_seller_gateway__beckn_search', description='Send a signed Beckn search; the catalogue arrives at bap_uri as on_search.', annotations=tool_annotations('write', False))
        async def ondc_seller_gateway__beckn_search(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'search'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Send a signed Beckn search; the catalogue arrives at bap_uri as on_search."""
            body = payload
            route = '/ondc/search'
            return await invoke_tool(client, tool_name='ondc_seller_gateway__beckn_search', kind='write', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)

        @mcp.tool(name='ondc_seller_gateway__beckn_select', description='Ask for a quote for the given items; the answer arrives as on_select.', annotations=tool_annotations('write', False))
        async def ondc_seller_gateway__beckn_select(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'select'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Ask for a quote for the given items; the answer arrives as on_select."""
            body = payload
            route = '/ondc/select'
            return await invoke_tool(client, tool_name='ondc_seller_gateway__beckn_select', kind='write', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)

        @mcp.tool(name='ondc_seller_gateway__beckn_init', description='Ask for a final quote with delivery details; the answer arrives as on_init.', annotations=tool_annotations('write', False))
        async def ondc_seller_gateway__beckn_init(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'init'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Ask for a final quote with delivery details; the answer arrives as on_init."""
            body = payload
            route = '/ondc/init'
            return await invoke_tool(client, tool_name='ondc_seller_gateway__beckn_init', kind='write', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)

        @mcp.tool(name='ondc_seller_gateway__beckn_confirm', description='Place a real order for an ONDC buyer, cash on delivery only (requires approval).', annotations=tool_annotations('danger', True))
        async def ondc_seller_gateway__beckn_confirm(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'confirm'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Place a real order for an ONDC buyer, cash on delivery only (requires approval)."""
            body = payload
            route = '/ondc/confirm'
            return await invoke_tool(client, tool_name='ondc_seller_gateway__beckn_confirm', kind='danger', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)

        @mcp.tool(name='ondc_seller_gateway__beckn_status', description='Ask for the state of an ONDC order; the answer arrives as on_status.', annotations=tool_annotations('write', True))
        async def ondc_seller_gateway__beckn_status(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'status'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Ask for the state of an ONDC order; the answer arrives as on_status."""
            body = payload
            route = '/ondc/status'
            return await invoke_tool(client, tool_name='ondc_seller_gateway__beckn_status', kind='write', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)

        @mcp.tool(name='ondc_seller_gateway__beckn_track', description='Ask for the courier tracking of an ONDC order; the answer arrives as on_track.', annotations=tool_annotations('write', True))
        async def ondc_seller_gateway__beckn_track(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'track'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Ask for the courier tracking of an ONDC order; the answer arrives as on_track."""
            body = payload
            route = '/ondc/track'
            return await invoke_tool(client, tool_name='ondc_seller_gateway__beckn_track', kind='write', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)

        @mcp.tool(name='ondc_seller_gateway__beckn_cancel', description='Cancel an ONDC order that has not been dispatched (requires approval).', annotations=tool_annotations('danger', True))
        async def ondc_seller_gateway__beckn_cancel(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'cancel'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Cancel an ONDC order that has not been dispatched (requires approval)."""
            body = payload
            route = '/ondc/cancel'
            return await invoke_tool(client, tool_name='ondc_seller_gateway__beckn_cancel', kind='danger', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)

    if selected is None or 'carrier-logistics-service' in selected or 'carrier_logistics_service' in selected:
        @mcp.tool(name='carrier_logistics_service__check_serviceability', description='Check courier serviceability, ODA surcharge, and transit estimate for a carrier.', annotations=tool_annotations('read', True))
        async def carrier_logistics_service__check_serviceability(carrier: Annotated[str, Field(description='Carrier code (LAB, BLUEDART, DELHIVERY, SHIPROCKET).', examples=['LAB'])], originPincode: Annotated[str | None, Field(description='Origin warehouse 6-digit pincode.', examples=['110001'])] = None, destinationPincode: Annotated[str | None, Field(description='Destination 6-digit pincode.', examples=['560001'])] = None, weightKg: Annotated[str | None, Field(description='Parcel weight in kg decimal string.', examples=['1.50'])] = None, declaredValueInr: Annotated[str | None, Field(description='Declared shipment value in INR decimal string.', examples=['2500.00'])] = None, cod: Annotated[bool | None, Field(description='Whether Cash-on-Delivery is requested.', examples=[False])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Check courier serviceability, ODA surcharge, and transit estimate for a carrier."""
            validate_money(weightKg, 'weightKg')
            validate_money(declaredValueInr, 'declaredValueInr')
            route = client.path('/api/v1/logistics/{carrier}/serviceability', carrier=carrier)
            return await invoke_tool(client, tool_name='carrier_logistics_service__check_serviceability', kind='read', method='POST', route=route, json={'originPincode': originPincode, 'destinationPincode': destinationPincode, 'weightKg': weightKg, 'declaredValueInr': declaredValueInr, 'cod': cod}, idempotency_key=idempotency_key)

        @mcp.tool(name='carrier_logistics_service__create_waybill', description='Generate an AWB waybill, shipping label PDF, and emit shipment-created (requires approval).', annotations=tool_annotations('danger', True))
        async def carrier_logistics_service__create_waybill(carrier: Annotated[str, Field(description='Carrier code (LAB, BLUEDART, DELHIVERY, SHIPROCKET).', examples=['LAB'])], orderId: Annotated[str | None, Field(description='Order UUID for shipment creation.', examples=['00000000-0000-0000-0000-000000000001'])] = None, consigneeName: Annotated[str | None, Field(description='Recipient full name.', examples=['Asha Rao'])] = None, consigneeMobile: Annotated[str | None, Field(description='Recipient 10-digit Indian mobile.', examples=['9000000001'])] = None, destinationPincode: Annotated[str | None, Field(description='Destination 6-digit pincode.', examples=['560001'])] = None, destinationAddress: Annotated[str | None, Field(description='Delivery street address.', examples=['12 MG Road, Bengaluru'])] = None, weightKg: Annotated[str | None, Field(description='Parcel weight in kg decimal string.', examples=['1.20'])] = None, collectableInr: Annotated[str | None, Field(description='COD collectable INR amount.', examples=['0.00'])] = None, cod: Annotated[bool | None, Field(description='Cash-on-Delivery flag.', examples=[False])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Generate an AWB waybill, shipping label PDF, and emit shipment-created (requires approval)."""
            validate_money(weightKg, 'weightKg')
            validate_money(collectableInr, 'collectableInr')
            route = client.path('/api/v1/logistics/{carrier}/waybills', carrier=carrier)
            return await invoke_tool(client, tool_name='carrier_logistics_service__create_waybill', kind='danger', method='POST', route=route, json={'orderId': orderId, 'consigneeName': consigneeName, 'consigneeMobile': consigneeMobile, 'destinationPincode': destinationPincode, 'destinationAddress': destinationAddress, 'weightKg': weightKg, 'collectableInr': collectableInr, 'cod': cod}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='carrier_logistics_service__get_order_shipment', description='Fetch the shipment of an order with its tracking events.', annotations=tool_annotations('read', True))
        async def carrier_logistics_service__get_order_shipment(orderId: Annotated[str, Field(description='Order UUID.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """Fetch the shipment of an order with its tracking events."""
            route = client.path('/api/v1/logistics/orders/{orderId}/shipment', orderId=orderId)
            return await invoke_tool(client, tool_name='carrier_logistics_service__get_order_shipment', kind='read', method='GET', route=route)

        @mcp.tool(name='carrier_logistics_service__get_shipment', description='Fetch shipment status and timeline events by AWB.', annotations=tool_annotations('read', True))
        async def carrier_logistics_service__get_shipment(awb: Annotated[str, Field(description='Carrier Air Waybill number.', examples=['LAB-123456'])]) -> Any:
            """Fetch shipment status and timeline events by AWB."""
            route = client.path('/api/v1/logistics/shipments/{awb}', awb=awb)
            return await invoke_tool(client, tool_name='carrier_logistics_service__get_shipment', kind='read', method='GET', route=route)

    if selected is None or 'bopis-pickup-service' in selected or 'bopis_pickup_service' in selected:
        @mcp.tool(name='bopis_pickup_service__reserve_pickup', description='Reserve inventory at a BOPIS pickup hub and generate a hashed pickup code.', annotations=tool_annotations('write', False))
        async def bopis_pickup_service__reserve_pickup(orderId: Annotated[str, Field(description='Order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], hub: Annotated[str, Field(description='Pickup hub code.', examples=['HUB-BLR-01'])], sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], qty: Annotated[int, Field(description='Quantity to hold at hub.', examples=[1])], recipientPhone: Annotated[str | None, Field(description='Optional pickup notification phone.', examples=['9000000001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Reserve inventory at a BOPIS pickup hub and generate a hashed pickup code."""
            route = '/api/v1/bopis/reservations'
            return await invoke_tool(client, tool_name='bopis_pickup_service__reserve_pickup', kind='write', method='POST', route=route, json={'orderId': orderId, 'hub': hub, 'sku': sku, 'qty': qty, 'recipientPhone': recipientPhone}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='bopis_pickup_service__mark_pickup_ready', description='Mark a store pickup reservation as READY.', annotations=tool_annotations('write', True))
        async def bopis_pickup_service__mark_pickup_ready(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Mark a store pickup reservation as READY."""
            route = client.path('/api/v1/bopis/reservations/{id}/ready', id=id)
            return await invoke_tool(client, tool_name='bopis_pickup_service__mark_pickup_ready', kind='write', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='bopis_pickup_service__collect_pickup', description='Verify the customer pickup code and complete BOPIS order collection.', annotations=tool_annotations('write', False))
        async def bopis_pickup_service__collect_pickup(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], code: Annotated[str, Field(description='6-digit pickup code the customer shows.', examples=['123456'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Verify the customer pickup code and complete BOPIS order collection."""
            route = client.path('/api/v1/bopis/reservations/{id}/collect', id=id)
            return await invoke_tool(client, tool_name='bopis_pickup_service__collect_pickup', kind='write', method='POST', route=route, json={'code': code}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'ndr-returns-rma-service' in selected or 'ndr_returns_rma_service' in selected:
        @mcp.tool(name='ndr_returns_rma_service__ndr_action', description='Record an NDR resolution such as REATTEMPT or RTO (requires approval).', annotations=tool_annotations('danger', False))
        async def ndr_returns_rma_service__ndr_action(awb: Annotated[str, Field(description='Shipment Air Waybill.', examples=['LAB-123456'])], action: Annotated[str, Field(description='REATTEMPT, CHANGE_ADDRESS, CHANGE_PHONE or RTO (RTO needs OMS_ADMIN and a reason).', examples=['REATTEMPT'])], reason: Annotated[str | None, Field(description='Reason note (required for RTO).', examples=['Customer unreachable'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Record an NDR resolution such as REATTEMPT or RTO (requires approval)."""
            route = client.path('/api/v1/ndr/{awb}/action', awb=awb)
            return await invoke_tool(client, tool_name='ndr_returns_rma_service__ndr_action', kind='danger', method='POST', route=route, params={'action': action, 'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='ndr_returns_rma_service__create_return_rma', description='Ask to return a delivered order line. Delivery date and refund come from the order, not from this call.', annotations=tool_annotations('write', False))
        async def ndr_returns_rma_service__create_return_rma(orderId: Annotated[str, Field(description='Delivered order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], sku: Annotated[str, Field(description='Returned SKU.', examples=['SKU-PHONE-001'])], reason: Annotated[str, Field(description='Return reason description.', examples=['Defective screen'])], refundAmountInr: Annotated[str | None, Field(description='Staff only: agree a smaller refund. The suite works out the amount that was paid.')] = None, qty: Annotated[int | None, Field(description='Quantity returned.', examples=[1])] = None, imei: Annotated[str | None, Field(description='Optional 15-digit device IMEI.', examples=['356938035643809'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Ask to return a delivered order line. Delivery date and refund come from the order, not from this call."""
            validate_money(refundAmountInr, 'refundAmountInr')
            route = '/api/v1/ndr/returns'
            return await invoke_tool(client, tool_name='ndr_returns_rma_service__create_return_rma', kind='write', method='POST', route=route, json={'orderId': orderId, 'sku': sku, 'reason': reason, 'refundAmountInr': refundAmountInr, 'qty': qty, 'imei': imei}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='ndr_returns_rma_service__update_return_status', description='Advance Return RMA status; QC_PASSED triggers payment refund and ATP restock (requires approval).', annotations=tool_annotations('danger', False))
        async def ndr_returns_rma_service__update_return_status(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], status: Annotated[str, Field(description='APPROVED, REJECTED, PICKUP_SCHEDULED, RECEIVED, QC_PASSED, QC_FAILED or REFUNDED.', examples=['QC_PASSED'])], qcNotes: Annotated[str | None, Field(description='Warehouse QC inspection notes.', examples=['Verified intact'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Advance Return RMA status; QC_PASSED triggers payment refund and ATP restock (requires approval)."""
            route = client.path('/api/v1/ndr/returns/{id}/status', id=id)
            return await invoke_tool(client, tool_name='ndr_returns_rma_service__update_return_status', kind='danger', method='POST', route=route, json={'status': status, 'qcNotes': qcNotes}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'catalog-consumer-service' in selected or 'catalog_consumer_service' in selected:
        @mcp.tool(name='catalog_consumer_service__health', description='Check the API gateway; catalog consumer replica has no public endpoint of its own to probe.', annotations=tool_annotations('read', True))
        async def catalog_consumer_service__health() -> Any:
            """Check the API gateway; catalog consumer replica has no public endpoint of its own to probe."""
            route = '/healthz'
            return await invoke_tool(client, tool_name='catalog_consumer_service__health', kind='read', method='GET', route=route)

    if selected is None or 'gst-tax-engine' in selected or 'gst_tax_engine' in selected:
        @mcp.tool(name='gst_tax_engine__compute_gst', description='Compute CGST/SGST or IGST tax split from taxable or inclusive INR amount.', annotations=tool_annotations('read', True))
        async def gst_tax_engine__compute_gst(taxable: Annotated[str | None, Field(description='Tax-exclusive taxable amount in INR decimal string.', examples=['1000.00'])] = None, inclusiveAmount: Annotated[str | None, Field(description='Tax-inclusive amount in INR decimal string.')] = None, slab: Annotated[int | None, Field(description='GST slab percentage (0, 5, 12, 18, 28).', examples=[18])] = None, originState: Annotated[str | None, Field(description='2-letter seller state code (e.g. HR, KA, TS).', examples=['HR'])] = None, destState: Annotated[str | None, Field(description='2-letter buyer state code (e.g. MH, DL).', examples=['MH'])] = None, hsn: Annotated[str | None, Field(description='Optional HSN code used to derive slab.', examples=['8517'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Compute CGST/SGST or IGST tax split from taxable or inclusive INR amount."""
            validate_money(taxable, 'taxable')
            validate_money(inclusiveAmount, 'inclusiveAmount')
            route = '/api/v1/gst/compute'
            return await invoke_tool(client, tool_name='gst_tax_engine__compute_gst', kind='read', method='POST', route=route, json={'taxable': taxable, 'inclusiveAmount': inclusiveAmount, 'slab': slab, 'originState': originState, 'destState': destState, 'hsn': hsn}, idempotency_key=idempotency_key)

        @mcp.tool(name='gst_tax_engine__split_inclusive_gst', description='Back-calculate taxable value and GST components from a tax-inclusive gross total.', annotations=tool_annotations('read', True))
        async def gst_tax_engine__split_inclusive_gst(inclusiveAmount: Annotated[str | None, Field(description='Tax-inclusive gross INR amount.', examples=['1180.00'])] = None, slab: Annotated[int | None, Field(description='GST slab percentage.', examples=[18])] = None, originState: Annotated[str | None, Field(description='2-letter origin state code.', examples=['KA'])] = None, destState: Annotated[str | None, Field(description='2-letter destination state code.', examples=['KA'])] = None, hsn: Annotated[str | None, Field(description='Optional HSN code.', examples=['8517'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Back-calculate taxable value and GST components from a tax-inclusive gross total."""
            validate_money(inclusiveAmount, 'inclusiveAmount')
            route = '/api/v1/gst/split-inclusive'
            return await invoke_tool(client, tool_name='gst_tax_engine__split_inclusive_gst', kind='read', method='POST', route=route, json={'inclusiveAmount': inclusiveAmount, 'slab': slab, 'originState': originState, 'destState': destState, 'hsn': hsn}, idempotency_key=idempotency_key)

        @mcp.tool(name='gst_tax_engine__eway_bill', description='Determine whether an Indian GST e-way bill is required for the consignment.', annotations=tool_annotations('read', True))
        async def gst_tax_engine__eway_bill(consignmentValue: Annotated[str | None, Field(description='Tax-inclusive consignment value in INR decimal string.', examples=['55000.00'])] = None, taxable: Annotated[str | None, Field(description='Taxable value if consignmentValue omitted.')] = None, slab: Annotated[int | None, Field(description='GST slab percentage.', examples=[18])] = None, originState: Annotated[str | None, Field(description='2-letter origin state code.', examples=['HR'])] = None, destState: Annotated[str | None, Field(description='2-letter destination state code.', examples=['MH'])] = None, hsn: Annotated[str | None, Field(description='Optional HSN code.', examples=['8517'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Determine whether an Indian GST e-way bill is required for the consignment."""
            validate_money(consignmentValue, 'consignmentValue')
            validate_money(taxable, 'taxable')
            route = '/api/v1/gst/eway-bill'
            return await invoke_tool(client, tool_name='gst_tax_engine__eway_bill', kind='read', method='POST', route=route, json={'consignmentValue': consignmentValue, 'taxable': taxable, 'slab': slab, 'originState': originState, 'destState': destState, 'hsn': hsn}, idempotency_key=idempotency_key)

    if selected is None or 'tcs-tds-compliance-engine' in selected or 'tcs_tds_compliance_engine' in selected:
        @mcp.tool(name='tcs_tds_compliance_engine__compute_tcs_194o', description='Deprecated alias of compute_tds_194o.', annotations=tool_annotations('read', True))
        async def tcs_tds_compliance_engine__compute_tcs_194o(gmv: Annotated[str, Field(description='Gross sales value of the seller in INR.', examples=['10000.00'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Deprecated alias of compute_tds_194o."""
            validate_money(gmv, 'gmv')
            route = '/api/v1/tcs/194o'
            return await invoke_tool(client, tool_name='tcs_tds_compliance_engine__compute_tcs_194o', kind='read', method='POST', route=route, json={'gmv': gmv}, idempotency_key=idempotency_key)

        @mcp.tool(name='tcs_tds_compliance_engine__compute_tds_194o', description='Calculate income-tax TDS under section 194-O at the configured rate.', annotations=tool_annotations('read', True))
        async def tcs_tds_compliance_engine__compute_tds_194o(gmv: Annotated[str, Field(description='Gross sales value of the seller in INR.', examples=['10000.00'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Calculate income-tax TDS under section 194-O at the configured rate."""
            validate_money(gmv, 'gmv')
            route = '/api/v1/tds/194o'
            return await invoke_tool(client, tool_name='tcs_tds_compliance_engine__compute_tds_194o', kind='read', method='POST', route=route, json={'gmv': gmv}, idempotency_key=idempotency_key)

        @mcp.tool(name='tcs_tds_compliance_engine__compute_gst_tcs_section52', description='Calculate GST TCS under section 52 at the configured rate, split CGST/SGST or IGST.', annotations=tool_annotations('read', True))
        async def tcs_tds_compliance_engine__compute_gst_tcs_section52(netTaxableValue: Annotated[str, Field(description='Net taxable supplies in INR.', examples=['10000.00'])], originState: Annotated[str | None, Field(description='2-letter seller state code.', examples=['HR'])] = None, destState: Annotated[str | None, Field(description='2-letter buyer state code.', examples=['MH'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Calculate GST TCS under section 52 at the configured rate, split CGST/SGST or IGST."""
            validate_money(netTaxableValue, 'netTaxableValue')
            route = '/api/v1/tcs/gst-section52'
            return await invoke_tool(client, tool_name='tcs_tds_compliance_engine__compute_gst_tcs_section52', kind='read', method='POST', route=route, json={'netTaxableValue': netTaxableValue, 'originState': originState, 'destState': destState}, idempotency_key=idempotency_key)

    if selected is None or 'price-book-service' in selected or 'price_book_service' in selected:
        @mcp.tool(name='price_book_service__get_price_book', description='Look up active MRP and effective price book entry for a SKU.', annotations=tool_annotations('read', True))
        async def price_book_service__get_price_book(sku: Annotated[str, Field(description='Catalog SKU code.', examples=['SKU-PHONE-001'])], channel: Annotated[str | None, Field(description='Sales channel (D2C, B2B).', examples=['D2C'])] = None) -> Any:
            """Look up active MRP and effective price book entry for a SKU."""
            route = client.path('/api/v1/price-books/{sku}', sku=sku)
            return await invoke_tool(client, tool_name='price_book_service__get_price_book', kind='read', method='GET', route=route, params={'channel': channel})

        @mcp.tool(name='price_book_service__upsert_price_book', description='Create or update a SKU price book entry for a sales channel.', annotations=tool_annotations('write', True))
        async def price_book_service__upsert_price_book(sku: Annotated[str, Field(description='Catalog SKU code.', examples=['SKU-PHONE-001'])], mrp: Annotated[str, Field(description='Maximum retail price in INR decimal string.', examples=['19999.00'])], price: Annotated[str, Field(description='Selling price in INR decimal string.', examples=['17999.00'])], channel: Annotated[str | None, Field(description='Sales channel (D2C, B2B).', examples=['D2C'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Create or update a SKU price book entry for a sales channel."""
            validate_money(mrp, 'mrp')
            validate_money(price, 'price')
            route = client.path('/api/v1/price-books/{sku}', sku=sku)
            return await invoke_tool(client, tool_name='price_book_service__upsert_price_book', kind='write', method='PUT', route=route, json={'mrp': mrp, 'price': price, 'channel': channel}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'subscription-emi-service' in selected or 'subscription_emi_service' in selected:
        @mcp.tool(name='subscription_emi_service__emi_quote', description='Calculate monthly EMI, interest, and total payable for a tenure.', annotations=tool_annotations('read', True))
        async def subscription_emi_service__emi_quote(principal: Annotated[str, Field(description='Loan principal in INR decimal string.', examples=['24999.00'])], months: Annotated[int, Field(description='Tenure in months (e.g. 3, 6, 9, 12).', examples=[6])], noCostOffer: Annotated[bool | None, Field(description='Whether a merchant-funded no-cost offer applies.', examples=[False])] = None) -> Any:
            """Calculate monthly EMI, interest, and total payable for a tenure."""
            validate_money(principal, 'principal')
            route = '/api/v1/emi/quote'
            return await invoke_tool(client, tool_name='subscription_emi_service__emi_quote', kind='read', method='GET', route=route, params={'principal': principal, 'months': months, 'noCostOffer': noCostOffer})

    if selected is None or 'payment-gateway-service' in selected or 'payment_gateway_service' in selected:
        @mcp.tool(name='payment_gateway_service__create_bharat_qr', description='Generate a dynamic UPI BharatQR URI and intents for an existing order.', annotations=tool_annotations('write', False))
        async def payment_gateway_service__create_bharat_qr(orderId: Annotated[str, Field(description='Order UUID for which BharatQR is generated.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Generate a dynamic UPI BharatQR URI and intents for an existing order."""
            route = '/api/v1/payments/upi/bharat-qr'
            return await invoke_tool(client, tool_name='payment_gateway_service__create_bharat_qr', kind='write', method='POST', route=route, json={'orderId': orderId}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='payment_gateway_service__payment_status', description='Check current authorization/capture/refund status for a payment transaction.', annotations=tool_annotations('read', True))
        async def payment_gateway_service__payment_status(txnId: Annotated[str, Field(description='Payment transaction UUID or reference.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """Check current authorization/capture/refund status for a payment transaction."""
            route = client.path('/api/v1/payments/{txnId}/status', txnId=txnId)
            return await invoke_tool(client, tool_name='payment_gateway_service__payment_status', kind='read', method='GET', route=route)

        @mcp.tool(name='payment_gateway_service__list_payments', description='List payments with captured and refunded amounts (BILLING_ADMIN).', annotations=tool_annotations('read', True))
        async def payment_gateway_service__list_payments(orderId: Annotated[str | None, Field(description='Only payments of this order.', examples=['00000000-0000-0000-0000-000000000001'])] = None, status: Annotated[str | None, Field(description='CREATED, PENDING, AUTHORIZED, CAPTURED, FAILED, CANCELLED, REFUNDED or PARTIALLY_REFUNDED.', examples=['CAPTURED'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
            """List payments with captured and refunded amounts (BILLING_ADMIN)."""
            route = '/api/v1/payments'
            return await invoke_tool(client, tool_name='payment_gateway_service__list_payments', kind='read', method='GET', route=route, params={'orderId': orderId, 'status': status, 'page': page, 'size': size})

        @mcp.tool(name='payment_gateway_service__authorize_payment', description="Hold an amount on the buyer's payment method (SERVICE role; place_order does this itself).", annotations=tool_annotations('danger', True))
        async def payment_gateway_service__authorize_payment(orderId: Annotated[str, Field(description='Order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], amount: Annotated[str, Field(description='Authorization amount in INR decimal string.', examples=['1999.00'])], mode: Annotated[str | None, Field(description='Payment mode (UPI, CARD, NETBANKING).', examples=['UPI'])] = None, customerId: Annotated[str | None, Field(description='Buyer the payment belongs to.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Hold an amount on the buyer's payment method (SERVICE role; place_order does this itself)."""
            validate_money(amount, 'amount')
            route = '/api/v1/payments/authorize'
            return await invoke_tool(client, tool_name='payment_gateway_service__authorize_payment', kind='danger', method='POST', route=route, json={'orderId': orderId, 'amount': amount, 'mode': mode, 'customerId': customerId}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='payment_gateway_service__capture_payment', description='Capture funds on an authorized payment transaction (requires approval).', annotations=tool_annotations('danger', True))
        async def payment_gateway_service__capture_payment(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], amount: Annotated[str | None, Field(description='Optional capture INR amount (defaults to authorized total).', examples=['1999.00'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Capture funds on an authorized payment transaction (requires approval)."""
            validate_money(amount, 'amount')
            route = client.path('/api/v1/payments/{id}/capture', id=id)
            return await invoke_tool(client, tool_name='payment_gateway_service__capture_payment', kind='danger', method='POST', route=route, json={'amount': amount}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='payment_gateway_service__void_payment', description='Void an authorized un-captured payment (requires approval).', annotations=tool_annotations('danger', True))
        async def payment_gateway_service__void_payment(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Void an authorized un-captured payment (requires approval)."""
            route = client.path('/api/v1/payments/{id}/void', id=id)
            return await invoke_tool(client, tool_name='payment_gateway_service__void_payment', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='payment_gateway_service__refund_payment', description='Issue a full or partial refund on a captured payment (requires approval).', annotations=tool_annotations('danger', False))
        async def payment_gateway_service__refund_payment(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], amount: Annotated[str, Field(description='Refund INR decimal amount (required).', examples=['1999.00'])], reason: Annotated[str | None, Field(description='Refund reason note.', examples=['Order returned'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Issue a full or partial refund on a captured payment (requires approval)."""
            validate_money(amount, 'amount')
            route = client.path('/api/v1/payments/{id}/refund', id=id)
            return await invoke_tool(client, tool_name='payment_gateway_service__refund_payment', kind='danger', method='POST', route=route, json={'amount': amount, 'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)

        if os.environ.get("ECS_MCP_LAB") == "1":
            @mcp.tool(name='payment_gateway_service__simulate_success', description='Simulate payment capture in lab mode only (only with ECS_MCP_LAB=1; requires approval).', annotations=tool_annotations('danger', True))
            async def payment_gateway_service__simulate_success(txnId: Annotated[str, Field(description='Payment transaction ID or reference.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
                """Simulate payment capture in lab mode only (only with ECS_MCP_LAB=1; requires approval)."""
                route = client.path('/api/v1/payments/{txnId}/simulate-success', txnId=txnId)
                return await invoke_tool(client, tool_name='payment_gateway_service__simulate_success', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'payment-gateway-plugins' in selected or 'payment_gateway_plugins' in selected:
        @mcp.tool(name='payment_gateway_plugins__health', description='Check the API gateway; payment gateway plugins has no public endpoint of its own to probe.', annotations=tool_annotations('read', True))
        async def payment_gateway_plugins__health() -> Any:
            """Check the API gateway; payment gateway plugins has no public endpoint of its own to probe."""
            route = '/healthz'
            return await invoke_tool(client, tool_name='payment_gateway_plugins__health', kind='read', method='GET', route=route)

    if selected is None or 'cod-remittance-reconcile-service' in selected or 'cod_remittance_reconcile_service' in selected:
        @mcp.tool(name='cod_remittance_reconcile_service__match_cod', description='Compare the cash a courier collected with the bank credit, and store the result.', annotations=tool_annotations('write', False))
        async def cod_remittance_reconcile_service__match_cod(awb: Annotated[str, Field(description='Courier Air Waybill number.', examples=['LAB-123456'])], carrierAmount: Annotated[str, Field(description='COD amount reported collected by courier in INR.', examples=['2499.00'])], bankAmount: Annotated[str, Field(description='Bank settlement amount in INR.', examples=['2499.00'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Compare the cash a courier collected with the bank credit, and store the result."""
            validate_money(carrierAmount, 'carrierAmount')
            validate_money(bankAmount, 'bankAmount')
            route = '/api/v1/cod/match'
            return await invoke_tool(client, tool_name='cod_remittance_reconcile_service__match_cod', kind='write', method='POST', route=route, json={'awb': awb, 'carrierAmount': carrierAmount, 'bankAmount': bankAmount}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='cod_remittance_reconcile_service__list_unmatched_cod', description='List COD reconciliations with mismatched carrier vs bank settlement amounts.', annotations=tool_annotations('read', True))
        async def cod_remittance_reconcile_service__list_unmatched_cod() -> Any:
            """List COD reconciliations with mismatched carrier vs bank settlement amounts."""
            route = '/api/v1/cod/unmatched'
            return await invoke_tool(client, tool_name='cod_remittance_reconcile_service__list_unmatched_cod', kind='read', method='GET', route=route)

    if selected is None or 'webhook-reconciliation-service' in selected or 'webhook_reconciliation_service' in selected:
        @mcp.tool(name='webhook_reconciliation_service__ingest_webhook', description='Deliver a provider callback again, for example one that was missed. The suite checks the signature.', annotations=tool_annotations('danger', True))
        async def webhook_reconciliation_service__ingest_webhook(provider: Annotated[str, Field(description='razorpay or phonepe.', examples=['razorpay'])], rawBody: Annotated[str, Field(description='The callback body exactly as the provider sent it; the signature covers every byte.', examples=['{"event":"payment.captured"}'])], signature: Annotated[str, Field(description='Value of X-Razorpay-Signature or X-VERIFY.', examples=['3f1c...'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Deliver a provider callback again, for example one that was missed. The suite checks the signature."""
            header = 'X-VERIFY' if provider.lower() == 'phonepe' else 'X-Razorpay-Signature'
            route = client.path('/api/v1/payments/webhooks/{provider}', provider=provider)
            return await invoke_tool(client, tool_name='webhook_reconciliation_service__ingest_webhook', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm, content=rawBody, headers={header: signature})

    if selected is None or 'invoice-service' in selected or 'invoice_service' in selected:
        @mcp.tool(name='invoice_service__issue_invoice', description='Issue the GST invoice of an order (SERVICE role; dispatch_order does this itself).', annotations=tool_annotations('danger', True))
        async def invoice_service__issue_invoice(orderId: Annotated[str, Field(description='Order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], orderNumber: Annotated[str | None, Field(description='Human order number.', examples=['ECS-2026-0001'])] = None, sellerGstin: Annotated[str | None, Field(description='15-char seller GSTIN.', examples=['27ABCDE1234F1Z0'])] = None, buyerGstin: Annotated[str | None, Field(description='Optional 15-char buyer B2B GSTIN.')] = None, placeOfSupply: Annotated[str | None, Field(description='2-letter state code of supply.', examples=['MH'])] = None, taxable: Annotated[str | None, Field(description='Total taxable INR amount for single-line invoice.', examples=['1000.00'])] = None, slab: Annotated[int | None, Field(description='GST slab percentage.', examples=[18])] = None, originState: Annotated[str | None, Field(description='Seller 2-letter state code.', examples=['HR'])] = None, destState: Annotated[str | None, Field(description='Buyer 2-letter state code.', examples=['MH'])] = None, hsn: Annotated[str | None, Field(description='HSN code for a single-line invoice.', examples=['8517'])] = None, lines: Annotated[list[dict[str, Any]] | None, Field(description='Lines as {sku, hsn, qty, unitGross, slab}.')] = None, customerId: Annotated[str | None, Field(description='Buyer who may read the invoice.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Issue the GST invoice of an order (SERVICE role; dispatch_order does this itself)."""
            validate_money(taxable, 'taxable')
            route = '/api/v1/invoices'
            return await invoke_tool(client, tool_name='invoice_service__issue_invoice', kind='danger', method='POST', route=route, json={'orderId': orderId, 'orderNumber': orderNumber, 'sellerGstin': sellerGstin, 'buyerGstin': buyerGstin, 'placeOfSupply': placeOfSupply, 'taxable': taxable, 'slab': slab, 'originState': originState, 'destState': destState, 'hsn': hsn, 'lines': lines, 'customerId': customerId}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='invoice_service__list_invoices', description='List issued GST invoices, newest first (BILLING_ADMIN).', annotations=tool_annotations('read', True))
        async def invoice_service__list_invoices(page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
            """List issued GST invoices, newest first (BILLING_ADMIN)."""
            route = '/api/v1/invoices'
            return await invoke_tool(client, tool_name='invoice_service__list_invoices', kind='read', method='GET', route=route, params={'page': page, 'size': size})

        @mcp.tool(name='invoice_service__get_invoice', description='Fetch GST invoice view and itemized tax totals by UUID.', annotations=tool_annotations('read', True))
        async def invoice_service__get_invoice(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """Fetch GST invoice view and itemized tax totals by UUID."""
            route = client.path('/api/v1/invoices/{id}', id=id)
            return await invoke_tool(client, tool_name='invoice_service__get_invoice', kind='read', method='GET', route=route)

        @mcp.tool(name='invoice_service__get_invoice_pdf', description='Check that the PDF of an invoice can be produced; returns its type and size, not the file.', annotations=tool_annotations('read', True))
        async def invoice_service__get_invoice_pdf(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """Check that the PDF of an invoice can be produced; returns its type and size, not the file."""
            route = client.path('/api/v1/invoices/{id}/pdf', id=id)
            return await invoke_tool(client, tool_name='invoice_service__get_invoice_pdf', kind='read', method='GET', route=route)

    if selected is None or 'general-ledger-service' in selected or 'general_ledger_service' in selected:
        @mcp.tool(name='general_ledger_service__post_journal', description='Post a balanced double-entry accounting journal (requires approval).', annotations=tool_annotations('danger', True))
        async def general_ledger_service__post_journal(entries: Annotated[list[dict[str, Any]], Field(description='Lines as {account, dc, amount}; dc is D or C, and debits must equal credits.', examples=[[{'account': 'BANK', 'dc': 'D', 'amount': '100.00'}, {'account': 'GATEWAY_CLEARING', 'dc': 'C', 'amount': '100.00'}]])], refType: Annotated[str | None, Field(description='Kind of source document.', examples=['MANUAL'])] = None, refId: Annotated[str | None, Field(description='Source document id.', examples=['ADJ-1'])] = None, narration: Annotated[str | None, Field(description='Why the entry is made.', examples=['Gateway settlement'])] = None, journalDate: Annotated[str | None, Field(description='Date as YYYY-MM-DD; default today.', examples=['2026-04-30'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Post a balanced double-entry accounting journal (requires approval)."""
            route = '/api/v1/ledger/journals'
            return await invoke_tool(client, tool_name='general_ledger_service__post_journal', kind='danger', method='POST', route=route, json={'entries': entries, 'refType': refType, 'refId': refId, 'narration': narration, 'journalDate': journalDate}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='general_ledger_service__list_journals', description='List posted accounting journals with optional date and reference filters.', annotations=tool_annotations('read', True))
        async def general_ledger_service__list_journals(from_: Annotated[str | None, Field(description='Start date YYYY-MM-DD.', examples=['2026-01-01'])] = None, to: Annotated[str | None, Field(description='End date YYYY-MM-DD.', examples=['2026-12-31'])] = None, refType: Annotated[str | None, Field(description='Reference document type.', examples=['INVOICE'])] = None, refId: Annotated[str | None, Field(description='Reference document ID.', examples=['INV-1'])] = None) -> Any:
            """List posted accounting journals with optional date and reference filters."""
            route = '/api/v1/ledger/journals'
            return await invoke_tool(client, tool_name='general_ledger_service__list_journals', kind='read', method='GET', route=route, params={'from': from_, 'to': to, 'refType': refType, 'refId': refId})

        @mcp.tool(name='general_ledger_service__trial_balance', description='Compute the double-entry ledger trial balance.', annotations=tool_annotations('read', True))
        async def general_ledger_service__trial_balance(asOf: Annotated[str | None, Field(description='Balance cutoff date YYYY-MM-DD.', examples=['2026-12-31'])] = None) -> Any:
            """Compute the double-entry ledger trial balance."""
            route = '/api/v1/ledger/trial-balance'
            return await invoke_tool(client, tool_name='general_ledger_service__trial_balance', kind='read', method='GET', route=route, params={'asOf': asOf})

    if selected is None or 'dunning-service' in selected or 'dunning_service' in selected:
        @mcp.tool(name='dunning_service__dunning_schedule', description='Show when a failed subscription payment is retried.', annotations=tool_annotations('read', True))
        async def dunning_service__dunning_schedule() -> Any:
            """Show when a failed subscription payment is retried."""
            route = '/api/v1/dunning/schedule'
            return await invoke_tool(client, tool_name='dunning_service__dunning_schedule', kind='read', method='GET', route=route)

    if selected is None or 'customer-360-service' in selected or 'customer_360_service' in selected:
        @mcp.tool(name='customer_360_service__otp_start', description='Generate and send a 6-digit login/verification OTP (rate limited).', annotations=tool_annotations('write', False))
        async def customer_360_service__otp_start(mobile: Annotated[str, Field(description='10-digit Indian mobile number.', examples=['9000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Generate and send a 6-digit login/verification OTP (rate limited)."""
            route = '/api/v1/customers/otp/start'
            return await invoke_tool(client, tool_name='customer_360_service__otp_start', kind='write', method='POST', route=route, json={'mobile': mobile}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='customer_360_service__otp_verify', description='Verify a mobile OTP challenge and create or fetch customer identity.', annotations=tool_annotations('write', False))
        async def customer_360_service__otp_verify(mobile: Annotated[str, Field(description='10-digit Indian mobile number.', examples=['9000000001'])], otp: Annotated[str, Field(description='6-digit OTP code supplied by the customer.', examples=['000000'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Verify a mobile OTP challenge and create or fetch customer identity."""
            route = '/api/v1/customers/otp/verify'
            return await invoke_tool(client, tool_name='customer_360_service__otp_verify', kind='write', method='POST', route=route, json={'mobile': mobile, 'otp': otp}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='customer_360_service__upsert_profile', description='Update customer KYC profile including PAN and GSTIN (requires approval).', annotations=tool_annotations('danger', True))
        async def customer_360_service__upsert_profile(mobile: Annotated[str, Field(description='Customer UUID or 10-digit mobile identifier.', examples=['9000000001'])], pan: Annotated[str | None, Field(description='10-character Indian PAN.', examples=['ABCDE1234F'])] = None, gstin: Annotated[str | None, Field(description='15-character Indian GSTIN matching PAN.', examples=['27ABCDE1234F1Z0'])] = None, name: Annotated[str | None, Field(description='Customer full name.', examples=['Asha Rao'])] = None, email: Annotated[str | None, Field(description='Customer email address.', examples=['asha@example.com'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Update customer KYC profile including PAN and GSTIN (requires approval)."""
            route = client.path('/api/v1/customers/{mobile}', mobile=mobile)
            return await invoke_tool(client, tool_name='customer_360_service__upsert_profile', kind='danger', method='PUT', route=route, json={'pan': pan, 'gstin': gstin, 'name': name, 'email': email}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='customer_360_service__get_profile', description='Fetch the masked profile of a customer. Prefer customer_id; mobile is deprecated because it ends up in access logs.', annotations=tool_annotations('read', True))
        async def customer_360_service__get_profile(customer_id: Annotated[str | None, Field(description='Preferred customer UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])] = None, mobile: Annotated[str | None, Field(description='Deprecated alias for customer_id (10-digit mobile).', examples=['9000000001'])] = None) -> Any:
            """Fetch the masked profile of a customer. Prefer customer_id; mobile is deprecated because it ends up in access logs."""
            target = customer_id if customer_id is not None else mobile
            if target is None or not str(target).strip():
                raise ValueError("Missing required 'customer_id' argument")
            route = client.path("/api/v1/customers/{mobile}", mobile=target)
            return await invoke_tool(client, tool_name='customer_360_service__get_profile', kind='read', method='GET', route=route, json={'customer_id': customer_id})

        @mcp.tool(name='customer_360_service__get_my_profile', description="Fetch the authenticated caller's own masked customer profile.", annotations=tool_annotations('read', True))
        async def customer_360_service__get_my_profile() -> Any:
            """Fetch the authenticated caller's own masked customer profile."""
            route = '/api/v1/customers/me'
            return await invoke_tool(client, tool_name='customer_360_service__get_my_profile', kind='read', method='GET', route=route)

        @mcp.tool(name='customer_360_service__get_tax_ids', description='Show masked tax ids, or with reveal=true and a reason the full ones (CRM_ADMIN; written to the audit trail).', annotations=tool_annotations('danger', False))
        async def customer_360_service__get_tax_ids(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], reveal: Annotated[bool | None, Field(description='Reveal unmasked PAN/GSTIN (CRM_ADMIN with audit reason).', examples=[False])] = None, reason: Annotated[str | None, Field(description='Audit reason for the action.', examples=['Customer request'])] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Show masked tax ids, or with reveal=true and a reason the full ones (CRM_ADMIN; written to the audit trail)."""
            route = client.path('/api/v1/customers/{id}/tax-ids', id=id)
            return await invoke_tool(client, tool_name='customer_360_service__get_tax_ids', kind='danger', method='GET', route=route, params={'reveal': reveal, 'reason': reason}, confirm=confirm)

    if selected is None or 'assisted-sales-service' in selected or 'assisted_sales_service' in selected:
        @mcp.tool(name='assisted_sales_service__create_paylink', description='Create a hashed single-use payment link for an assisted sale (requires approval).', annotations=tool_annotations('danger', False))
        async def assisted_sales_service__create_paylink(orderId: Annotated[str, Field(description='Existing order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], mobile: Annotated[str | None, Field(description='Optional buyer 10-digit mobile.', examples=['9000000001'])] = None, channel: Annotated[str | None, Field(description='Dispatch channel (WHATSAPP, SMS).', examples=['WHATSAPP'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Create a hashed single-use payment link for an assisted sale (requires approval)."""
            route = '/api/v1/assisted-sales/paylinks'
            return await invoke_tool(client, tool_name='assisted_sales_service__create_paylink', kind='danger', method='POST', route=route, json={'orderId': orderId, 'mobile': mobile, 'channel': channel}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='assisted_sales_service__get_paylink', description='Open a payment link. This uses it up: the customer can no longer open it afterwards.', annotations=tool_annotations('danger', False))
        async def assisted_sales_service__get_paylink(token: Annotated[str, Field(description='Single-use paylink token.', examples=['tok-sample-1'])], confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Open a payment link. This uses it up: the customer can no longer open it afterwards."""
            route = client.path('/api/v1/assisted-sales/paylinks/{token}', token=token)
            return await invoke_tool(client, tool_name='assisted_sales_service__get_paylink', kind='danger', method='GET', route=route, confirm=confirm)

    if selected is None or 'account-hierarchy-service' in selected or 'account_hierarchy_service' in selected:
        @mcp.tool(name='account_hierarchy_service__account_tree', description='Return the hierarchical B2B buyer account tree.', annotations=tool_annotations('read', True))
        async def account_hierarchy_service__account_tree(root: Annotated[str | None, Field(description='Optional root B2B account UUID.', examples=['00000000-0000-0000-0000-000000000001'])] = None) -> Any:
            """Return the hierarchical B2B buyer account tree."""
            route = '/api/v1/accounts/tree'
            return await invoke_tool(client, tool_name='account_hierarchy_service__account_tree', kind='read', method='GET', route=route, params={'root': root})

        @mcp.tool(name='account_hierarchy_service__create_account', description='Create a B2B organization node in the account hierarchy.', annotations=tool_annotations('write', False))
        async def account_hierarchy_service__create_account(name: Annotated[str, Field(description='B2B legal entity name.', examples=['Example Retail'])], parentId: Annotated[str | None, Field(description='Optional parent B2B account UUID.')] = None, gstin: Annotated[str | None, Field(description='Optional 15-character GSTIN.', examples=['27ABCDE1234F1Z0'])] = None, accountTier: Annotated[str | None, Field(description='Account tier, for example STANDARD or GOLD.', examples=['GOLD'])] = None, creditLimitInr: Annotated[str | None, Field(description='Approved credit limit in INR decimal string.', examples=['500000.00'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Create a B2B organization node in the account hierarchy."""
            validate_money(creditLimitInr, 'creditLimitInr')
            route = '/api/v1/accounts'
            return await invoke_tool(client, tool_name='account_hierarchy_service__create_account', kind='write', method='POST', route=route, json={'name': name, 'parentId': parentId, 'gstin': gstin, 'accountTier': accountTier, 'creditLimitInr': creditLimitInr}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'contact-address-service' in selected or 'contact_address_service' in selected:
        @mcp.tool(name='contact_address_service__autofill_address', description='Resolve city, district, and state code for checkout address autofill.', annotations=tool_annotations('read', True))
        async def contact_address_service__autofill_address(pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])]) -> Any:
            """Resolve city, district, and state code for checkout address autofill."""
            route = '/api/v1/addresses/autofill'
            return await invoke_tool(client, tool_name='contact_address_service__autofill_address', kind='read', method='GET', route=route, params={'pincode': pincode})

    if selected is None or 'support-ticket-service' in selected or 'support_ticket_service' in selected:
        @mcp.tool(name='support_ticket_service__create_ticket', description='Open a customer support ticket with automatic SLA deadline calculation.', annotations=tool_annotations('write', False))
        async def support_ticket_service__create_ticket(subject: Annotated[str, Field(description='Short summary.', examples=['Order delayed'])], description: Annotated[str | None, Field(description='What happened.', examples=['Expected on Monday'])] = None, orderId: Annotated[str | None, Field(description='Order UUID; its value helps to set the priority.', examples=['00000000-0000-0000-0000-000000000001'])] = None, customerId: Annotated[str | None, Field(description='Staff only: the customer the ticket is for.')] = None, priority: Annotated[str | None, Field(description='Suggested priority; the suite decides.', examples=['P2'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Open a customer support ticket with automatic SLA deadline calculation."""
            route = '/api/v1/tickets'
            return await invoke_tool(client, tool_name='support_ticket_service__create_ticket', kind='write', method='POST', route=route, json={'subject': subject, 'description': description, 'orderId': orderId, 'customerId': customerId, 'priority': priority}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='support_ticket_service__list_tickets', description='List support tickets optionally filtered by customer.', annotations=tool_annotations('read', True))
        async def support_ticket_service__list_tickets(customerId: Annotated[str | None, Field(description='Filter by customer UUID or identifier.')] = None) -> Any:
            """List support tickets optionally filtered by customer."""
            route = '/api/v1/tickets'
            return await invoke_tool(client, tool_name='support_ticket_service__list_tickets', kind='read', method='GET', route=route, params={'customerId': customerId})

        @mcp.tool(name='support_ticket_service__get_ticket', description='Fetch details and SLA status for a support ticket by UUID.', annotations=tool_annotations('read', True))
        async def support_ticket_service__get_ticket(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
            """Fetch details and SLA status for a support ticket by UUID."""
            route = client.path('/api/v1/tickets/{id}', id=id)
            return await invoke_tool(client, tool_name='support_ticket_service__get_ticket', kind='read', method='GET', route=route)

        @mcp.tool(name='support_ticket_service__update_ticket_status', description='Update the status of an existing support ticket.', annotations=tool_annotations('write', True))
        async def support_ticket_service__update_ticket_status(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], status: Annotated[str, Field(description='OPEN, IN_PROGRESS, RESOLVED or CLOSED.', examples=['RESOLVED'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Update the status of an existing support ticket."""
            route = client.path('/api/v1/tickets/{id}/status', id=id)
            return await invoke_tool(client, tool_name='support_ticket_service__update_ticket_status', kind='write', method='PATCH', route=route, json={'status': status}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'loyalty-rewards-service' in selected or 'loyalty_rewards_service' in selected:
        @mcp.tool(name='loyalty_rewards_service__get_loyalty', description='Look up customer loyalty point balance, tier, and active campaign multiplier.', annotations=tool_annotations('read', True))
        async def loyalty_rewards_service__get_loyalty(customerId: Annotated[str, Field(description='Customer identifier.', examples=['00000000-0000-0000-0000-000000000001'])], festivalMultiplier: Annotated[str | None, Field(description='Lab-only multiplier override.')] = None) -> Any:
            """Look up customer loyalty point balance, tier, and active campaign multiplier."""
            validate_money(festivalMultiplier, 'festivalMultiplier')
            route = client.path('/api/v1/loyalty/{customerId}', customerId=customerId)
            return await invoke_tool(client, tool_name='loyalty_rewards_service__get_loyalty', kind='read', method='GET', route=route, params={'festivalMultiplier': festivalMultiplier})

        @mcp.tool(name='loyalty_rewards_service__redeem_loyalty', description='Spend loyalty points of a customer on an order.', annotations=tool_annotations('danger', True))
        async def loyalty_rewards_service__redeem_loyalty(customerId: Annotated[str, Field(description='Customer identifier.', examples=['00000000-0000-0000-0000-000000000001'])], points: Annotated[int, Field(description='Positive loyalty points to redeem.', examples=[100])], orderId: Annotated[str | None, Field(description='Order UUID receiving the redemption discount.', examples=['00000000-0000-0000-0000-000000000001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Spend loyalty points of a customer on an order."""
            route = client.path('/api/v1/loyalty/{customerId}/redeem', customerId=customerId)
            return await invoke_tool(client, tool_name='loyalty_rewards_service__redeem_loyalty', kind='danger', method='POST', route=route, json={'points': points, 'orderId': orderId}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'cart-abandonment-service' in selected or 'cart_abandonment_service' in selected:
        @mcp.tool(name='cart_abandonment_service__mark_abandoned', description='Trigger abandoned-cart recovery outreach after verifying DPDP marketing consent.', annotations=tool_annotations('write', False))
        async def cart_abandonment_service__mark_abandoned(cartId: Annotated[str, Field(description='Abandoned shopping cart identifier.', examples=['cart-1001'])], customerId: Annotated[str | None, Field(description='Optional customer UUID for marketing consent check.', examples=['00000000-0000-0000-0000-000000000001'])] = None, channel: Annotated[str | None, Field(description='WHATSAPP or SMS.', examples=['WHATSAPP'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Trigger abandoned-cart recovery outreach after verifying DPDP marketing consent."""
            route = '/api/v1/carts/abandonment'
            return await invoke_tool(client, tool_name='cart_abandonment_service__mark_abandoned', kind='write', method='POST', route=route, json={'cartId': cartId, 'customerId': customerId, 'channel': channel}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'dpdp-compliance-service' in selected or 'dpdp_compliance_service' in selected:
        @mcp.tool(name='dpdp_compliance_service__record_consent', description='Record granted data-principal DPDP consent for a processing purpose.', annotations=tool_annotations('write', False))
        async def dpdp_compliance_service__record_consent(purpose: Annotated[str, Field(description='ORDER_FULFILMENT, MARKETING_SMS, MARKETING_WHATSAPP or ANALYTICS.', examples=['MARKETING_WHATSAPP'])], principalId: Annotated[str | None, Field(description='Customer UUID (CRM_ADMIN); default is the caller.')] = None, noticeVersion: Annotated[str | None, Field(description='Version of the privacy notice shown.', examples=['v1.0'])] = None, channel: Annotated[str | None, Field(description='Where consent was given.', examples=['WEB'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Record granted data-principal DPDP consent for a processing purpose."""
            route = '/api/v1/dpdp/consent'
            return await invoke_tool(client, tool_name='dpdp_compliance_service__record_consent', kind='write', method='POST', route=route, json={'purpose': purpose, 'principalId': principalId, 'noticeVersion': noticeVersion, 'channel': channel}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='dpdp_compliance_service__list_consents', description='List recorded DPDP consents for a data principal.', annotations=tool_annotations('read', True))
        async def dpdp_compliance_service__list_consents(principalId: Annotated[str | None, Field(description='Optional customer UUID (CRM_ADMIN).')] = None) -> Any:
            """List recorded DPDP consents for a data principal."""
            route = '/api/v1/dpdp/consent'
            return await invoke_tool(client, tool_name='dpdp_compliance_service__list_consents', kind='read', method='GET', route=route, params={'principalId': principalId})

        @mcp.tool(name='dpdp_compliance_service__withdraw_consent', description='Withdraw DPDP consent for a processing purpose (requires approval).', annotations=tool_annotations('danger', True))
        async def dpdp_compliance_service__withdraw_consent(purpose: Annotated[str, Field(description='Purpose code to withdraw.', examples=['MARKETING_WHATSAPP'])], principalId: Annotated[str | None, Field(description='Optional customer UUID (CRM_ADMIN).')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Withdraw DPDP consent for a processing purpose (requires approval)."""
            route = client.path('/api/v1/dpdp/consent/{purpose}', purpose=purpose)
            return await invoke_tool(client, tool_name='dpdp_compliance_service__withdraw_consent', kind='danger', method='DELETE', route=route, params={'principalId': principalId}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='dpdp_compliance_service__create_dpdp_request', description='Submit a formal DPDP Act data-principal request (ACCESS, CORRECTION, ERASURE).', annotations=tool_annotations('write', False))
        async def dpdp_compliance_service__create_dpdp_request(requestType: Annotated[str, Field(description='Request type: ACCESS, CORRECTION, or ERASURE.', examples=['ACCESS'])], details: Annotated[str | None, Field(description='Request details.', examples=['Export my stored order records'])] = None, reason: Annotated[str | None, Field(description='Supporting reason.', examples=['DPDP rights request'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Submit a formal DPDP Act data-principal request (ACCESS, CORRECTION, ERASURE)."""
            route = '/api/v1/dpdp/requests'
            return await invoke_tool(client, tool_name='dpdp_compliance_service__create_dpdp_request', kind='write', method='POST', route=route, json={'requestType': requestType, 'details': details, 'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='dpdp_compliance_service__list_dpdp_requests', description='List all submitted DPDP Act data-principal requests.', annotations=tool_annotations('read', True))
        async def dpdp_compliance_service__list_dpdp_requests() -> Any:
            """List all submitted DPDP Act data-principal requests."""
            route = '/api/v1/dpdp/requests'
            return await invoke_tool(client, tool_name='dpdp_compliance_service__list_dpdp_requests', kind='read', method='GET', route=route)

        @mcp.tool(name='dpdp_compliance_service__anonymize_customer', description='Permanently withdraw consents and anonymize customer PII (requires approval).', annotations=tool_annotations('danger', False))
        async def dpdp_compliance_service__anonymize_customer(customerId: Annotated[str, Field(description='Customer identifier or UUID to anonymize.', examples=['00000000-0000-0000-0000-000000000001'])], reason: Annotated[str, Field(description='Mandatory legal/audit reason for erasure.', examples=['DPDP erasure request #42'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Permanently withdraw consents and anonymize customer PII (requires approval)."""
            route = client.path('/api/v1/dpdp/anonymize/{customerId}', customerId=customerId)
            return await invoke_tool(client, tool_name='dpdp_compliance_service__anonymize_customer', kind='danger', method='POST', route=route, params={'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'ecommerce-storefront-portal' in selected or 'ecommerce_storefront_portal' in selected:
        @mcp.tool(name='ecommerce_storefront_portal__search_store', description='Search public storefront catalog products via the API gateway.', annotations=tool_annotations('read', True))
        async def ecommerce_storefront_portal__search_store(q: Annotated[str | None, Field(description='Storefront search query text.', examples=['phone'])] = None, brand: Annotated[str | None, Field(description='Optional brand filter.')] = None, start: Annotated[int | None, Field(description='Pagination offset.', examples=[0])] = None, rows: Annotated[int | None, Field(description='Page size (1..100).', examples=[20])] = None) -> Any:
            """Search public storefront catalog products via the API gateway."""
            route = '/api/v1/search/products'
            return await invoke_tool(client, tool_name='ecommerce_storefront_portal__search_store', kind='read', method='GET', route=route, params={'q': q, 'brand': brand, 'start': start, 'rows': rows})

        @mcp.tool(name='ecommerce_storefront_portal__check_edd', description='Check delivery serviceability and EDD for a buyer pincode.', annotations=tool_annotations('read', True))
        async def ecommerce_storefront_portal__check_edd(pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])], origin: Annotated[str | None, Field(description='Optional origin warehouse pincode.', examples=['110001'])] = None) -> Any:
            """Check delivery serviceability and EDD for a buyer pincode."""
            route = client.path('/api/v1/pincodes/{pincode}/serviceability', pincode=pincode)
            return await invoke_tool(client, tool_name='ecommerce_storefront_portal__check_edd', kind='read', method='GET', route=route, params={'origin': origin})

        @mcp.tool(name='ecommerce_storefront_portal__create_upi_qr', description='Generate a dynamic UPI BharatQR payment prompt for a storefront order.', annotations=tool_annotations('write', False))
        async def ecommerce_storefront_portal__create_upi_qr(orderId: Annotated[str, Field(description='Order UUID to generate BharatQR for.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Generate a dynamic UPI BharatQR payment prompt for a storefront order."""
            route = '/api/v1/payments/upi/bharat-qr'
            return await invoke_tool(client, tool_name='ecommerce_storefront_portal__create_upi_qr', kind='write', method='POST', route=route, json={'orderId': orderId}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'master-admin-portal' in selected or 'master_admin_portal' in selected:
        @mcp.tool(name='master_admin_portal__list_dlq', description='List Kafka dead-letter queue entries from the super-admin console.', annotations=tool_annotations('read', True))
        async def master_admin_portal__list_dlq(status: Annotated[str | None, Field(description='Filter DLQ status.', examples=['OPEN'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
            """List Kafka dead-letter queue entries from the super-admin console."""
            route = '/api/v1/dlq'
            return await invoke_tool(client, tool_name='master_admin_portal__list_dlq', kind='read', method='GET', route=route, params={'status': status, 'page': page, 'size': size})

        @mcp.tool(name='master_admin_portal__replay_dlq', description='Replay a dead-letter Kafka record from the super-admin console (requires approval).', annotations=tool_annotations('danger', True))
        async def master_admin_portal__replay_dlq(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Replay a dead-letter Kafka record from the super-admin console (requires approval)."""
            route = client.path('/api/v1/dlq/{id}/replay', id=id)
            return await invoke_tool(client, tool_name='master_admin_portal__replay_dlq', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='master_admin_portal__list_audit', description='List MCA audit trail entries from the super-admin console.', annotations=tool_annotations('read', True))
        async def master_admin_portal__list_audit(resourceType: Annotated[str | None, Field(description='Filter by audited resource type.', examples=['ORDER'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
            """List MCA audit trail entries from the super-admin console."""
            route = '/api/v1/audit'
            return await invoke_tool(client, tool_name='master_admin_portal__list_audit', kind='read', method='GET', route=route, params={'resourceType': resourceType, 'page': page, 'size': size})

    if selected is None or 'catalog-admin-studio' in selected or 'catalog_admin_studio' in selected:
        @mcp.tool(name='catalog_admin_studio__list_products', description='Browse catalog products in Catalog Admin Studio.', annotations=tool_annotations('read', True))
        async def catalog_admin_studio__list_products(page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
            """Browse catalog products in Catalog Admin Studio."""
            route = '/api/v1/products'
            return await invoke_tool(client, tool_name='catalog_admin_studio__list_products', kind='read', method='GET', route=route, params={'page': page, 'size': size})

        @mcp.tool(name='catalog_admin_studio__ingest_imei', description='Register an electronics IMEI/serial from Catalog Admin Studio.', annotations=tool_annotations('write', False))
        async def catalog_admin_studio__ingest_imei(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], imei1: Annotated[str, Field(description='Primary 15-digit IMEI.', examples=['356938035643809'])], imei2: Annotated[str | None, Field(description='Optional dual-SIM IMEI.')] = None, serial: Annotated[str | None, Field(description='Optional device serial.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Register an electronics IMEI/serial from Catalog Admin Studio."""
            route = '/api/v1/imei/ingest'
            return await invoke_tool(client, tool_name='catalog_admin_studio__ingest_imei', kind='write', method='POST', route=route, json={'sku': sku, 'imei1': imei1, 'imei2': imei2, 'serial': serial}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='catalog_admin_studio__time_travel', description='Preview active catalog and offers at a point in time.', annotations=tool_annotations('read', True))
        async def catalog_admin_studio__time_travel(asOf: Annotated[str, Field(description='ISO-8601 timestamp to preview.', examples=['2026-06-15T12:00:00Z'])]) -> Any:
            """Preview active catalog and offers at a point in time."""
            route = '/api/v1/catalog/time-travel'
            return await invoke_tool(client, tool_name='catalog_admin_studio__time_travel', kind='read', method='GET', route=route, params={'asOf': asOf})

    if selected is None or 'order-admin-portal' in selected or 'order_admin_portal' in selected:
        @mcp.tool(name='order_admin_portal__place_order', description='Place an order via OMS Admin Portal (requires approval).', annotations=tool_annotations('danger', True))
        async def order_admin_portal__place_order(cartId: Annotated[str, Field(description='Cart identifier.', examples=['cart-1001'])], pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])], paymentMode: Annotated[str, Field(description='Payment mode (UPI, CARD, NETBANKING, COD).', examples=['UPI'])], lines: Annotated[list[dict[str, Any]] | None, Field(description='Optional explicit line items [{sku, qty}].')] = None, checkoutId: Annotated[str | None, Field(description='Optional checkout intent ID.')] = None, addressLine: Annotated[str | None, Field(description='Delivery address, at most 512 characters.', examples=['12 MG Road, Bengaluru'])] = None, buyerGstin: Annotated[str | None, Field(description='Buyer GSTIN for a B2B tax invoice.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Place an order via OMS Admin Portal (requires approval)."""
            route = '/api/v1/orders'
            return await invoke_tool(client, tool_name='order_admin_portal__place_order', kind='danger', method='POST', route=route, json={'cartId': cartId, 'pincode': pincode, 'paymentMode': paymentMode, 'lines': lines, 'checkoutId': checkoutId, 'addressLine': addressLine, 'buyerGstin': buyerGstin}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='order_admin_portal__create_wave', description='Create a warehouse pick wave from the OMS console.', annotations=tool_annotations('write', False))
        async def order_admin_portal__create_wave(orderId: Annotated[str, Field(description='Order UUID the wave ships.', examples=['00000000-0000-0000-0000-000000000001'])], lines: Annotated[list[dict[str, Any]], Field(description='Pick lines as {sku, bin, qty}.', examples=[[{'sku': 'SKU-PHONE-001', 'bin': 'A-01', 'qty': 1}]])], warehouse: Annotated[str | None, Field(description='Warehouse code.', examples=['NDC-HR'])] = None, originPincode: Annotated[str | None, Field(description='Warehouse pincode.', examples=['122001'])] = None, destinationPincode: Annotated[str | None, Field(description='Delivery pincode.', examples=['560001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Create a warehouse pick wave from the OMS console."""
            route = '/api/v1/wms/waves'
            return await invoke_tool(client, tool_name='order_admin_portal__create_wave', kind='write', method='POST', route=route, json={'orderId': orderId, 'lines': lines, 'warehouse': warehouse, 'originPincode': originPincode, 'destinationPincode': destinationPincode}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='order_admin_portal__ndr_action', description='Execute an NDR action on a stuck shipment (requires approval).', annotations=tool_annotations('danger', False))
        async def order_admin_portal__ndr_action(awb: Annotated[str, Field(description='Shipment Air Waybill.', examples=['LAB-123456'])], action: Annotated[str, Field(description='REATTEMPT, CHANGE_ADDRESS, CHANGE_PHONE or RTO (RTO needs OMS_ADMIN and a reason).', examples=['REATTEMPT'])], reason: Annotated[str | None, Field(description='Reason note (required for RTO).')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Execute an NDR action on a stuck shipment (requires approval)."""
            route = client.path('/api/v1/ndr/{awb}/action', awb=awb)
            return await invoke_tool(client, tool_name='order_admin_portal__ndr_action', kind='danger', method='POST', route=route, params={'action': action, 'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'billing-admin-portal' in selected or 'billing_admin_portal' in selected:
        @mcp.tool(name='billing_admin_portal__compute_gst', description='Compute GST tax breakdown from Billing Admin Portal.', annotations=tool_annotations('read', True))
        async def billing_admin_portal__compute_gst(taxable: Annotated[str | None, Field(description='Taxable amount in INR decimal string.', examples=['1000.00'])] = None, inclusiveAmount: Annotated[str | None, Field(description='Tax-inclusive gross INR string.')] = None, slab: Annotated[int | None, Field(description='GST slab percentage.', examples=[18])] = None, originState: Annotated[str | None, Field(description='Seller 2-letter state code.', examples=['HR'])] = None, destState: Annotated[str | None, Field(description='Buyer 2-letter state code.', examples=['MH'])] = None, hsn: Annotated[str | None, Field(description='Optional HSN code.', examples=['8517'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Compute GST tax breakdown from Billing Admin Portal."""
            validate_money(taxable, 'taxable')
            validate_money(inclusiveAmount, 'inclusiveAmount')
            route = '/api/v1/gst/compute'
            return await invoke_tool(client, tool_name='billing_admin_portal__compute_gst', kind='read', method='POST', route=route, json={'taxable': taxable, 'inclusiveAmount': inclusiveAmount, 'slab': slab, 'originState': originState, 'destState': destState, 'hsn': hsn}, idempotency_key=idempotency_key)

        @mcp.tool(name='billing_admin_portal__compute_tcs_194o', description='Compute Section 194-O tax withholding from Billing Admin Portal.', annotations=tool_annotations('read', True))
        async def billing_admin_portal__compute_tcs_194o(gmv: Annotated[str, Field(description='Gross sales value of the seller in INR.', examples=['10000.00'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
            """Compute Section 194-O tax withholding from Billing Admin Portal."""
            validate_money(gmv, 'gmv')
            route = '/api/v1/tcs/194o'
            return await invoke_tool(client, tool_name='billing_admin_portal__compute_tcs_194o', kind='read', method='POST', route=route, json={'gmv': gmv}, idempotency_key=idempotency_key)

        @mcp.tool(name='billing_admin_portal__post_journal', description='Post an accounting journal entry from Billing Admin Portal (requires approval).', annotations=tool_annotations('danger', True))
        async def billing_admin_portal__post_journal(entries: Annotated[list[dict[str, Any]], Field(description='Lines as {account, dc, amount}; dc is D or C, and debits must equal credits.', examples=[[{'account': 'BANK', 'dc': 'D', 'amount': '100.00'}, {'account': 'GATEWAY_CLEARING', 'dc': 'C', 'amount': '100.00'}]])], refType: Annotated[str | None, Field(description='Kind of source document.', examples=['MANUAL'])] = None, refId: Annotated[str | None, Field(description='Source document id.', examples=['ADJ-1'])] = None, narration: Annotated[str | None, Field(description='Why the entry is made.', examples=['Gateway settlement'])] = None, journalDate: Annotated[str | None, Field(description='Date as YYYY-MM-DD; default today.', examples=['2026-04-30'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Post an accounting journal entry from Billing Admin Portal (requires approval)."""
            route = '/api/v1/ledger/journals'
            return await invoke_tool(client, tool_name='billing_admin_portal__post_journal', kind='danger', method='POST', route=route, json={'entries': entries, 'refType': refType, 'refId': refId, 'narration': narration, 'journalDate': journalDate}, idempotency_key=idempotency_key, confirm=confirm)

    if selected is None or 'crm-admin-portal' in selected or 'crm_admin_portal' in selected:
        @mcp.tool(name='crm_admin_portal__otp_start', description='Start customer mobile OTP verification from CRM Admin Portal.', annotations=tool_annotations('write', False))
        async def crm_admin_portal__otp_start(mobile: Annotated[str, Field(description='10-digit Indian mobile number.', examples=['9000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Start customer mobile OTP verification from CRM Admin Portal."""
            route = '/api/v1/customers/otp/start'
            return await invoke_tool(client, tool_name='crm_admin_portal__otp_start', kind='write', method='POST', route=route, json={'mobile': mobile}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='crm_admin_portal__create_ticket', description='Open a customer support ticket from CRM Admin Portal.', annotations=tool_annotations('write', False))
        async def crm_admin_portal__create_ticket(subject: Annotated[str, Field(description='Short summary.', examples=['Order delayed'])], description: Annotated[str | None, Field(description='What happened.', examples=['Expected on Monday'])] = None, orderId: Annotated[str | None, Field(description='Order UUID; its value helps to set the priority.', examples=['00000000-0000-0000-0000-000000000001'])] = None, customerId: Annotated[str | None, Field(description='Staff only: the customer the ticket is for.')] = None, priority: Annotated[str | None, Field(description='Suggested priority; the suite decides.', examples=['P2'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Open a customer support ticket from CRM Admin Portal."""
            route = '/api/v1/tickets'
            return await invoke_tool(client, tool_name='crm_admin_portal__create_ticket', kind='write', method='POST', route=route, json={'subject': subject, 'description': description, 'orderId': orderId, 'customerId': customerId, 'priority': priority}, idempotency_key=idempotency_key, confirm=confirm)

        @mcp.tool(name='crm_admin_portal__account_tree', description='Inspect the B2B account hierarchy tree from CRM Admin Portal.', annotations=tool_annotations('read', True))
        async def crm_admin_portal__account_tree(root: Annotated[str | None, Field(description='Optional root B2B account UUID.')] = None) -> Any:
            """Inspect the B2B account hierarchy tree from CRM Admin Portal."""
            route = '/api/v1/accounts/tree'
            return await invoke_tool(client, tool_name='crm_admin_portal__account_tree', kind='read', method='GET', route=route, params={'root': root})

        @mcp.tool(name='crm_admin_portal__record_consent', description='Record DPDP data-principal consent from CRM Admin Portal.', annotations=tool_annotations('write', False))
        async def crm_admin_portal__record_consent(purpose: Annotated[str, Field(description='ORDER_FULFILMENT, MARKETING_SMS, MARKETING_WHATSAPP or ANALYTICS.', examples=['MARKETING_WHATSAPP'])], principalId: Annotated[str | None, Field(description='Customer UUID (CRM_ADMIN); default is the caller.')] = None, noticeVersion: Annotated[str | None, Field(description='Version of the privacy notice shown.', examples=['v1.0'])] = None, channel: Annotated[str | None, Field(description='Where consent was given.', examples=['WEB'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
            """Record DPDP data-principal consent from CRM Admin Portal."""
            route = '/api/v1/dpdp/consent'
            return await invoke_tool(client, tool_name='crm_admin_portal__record_consent', kind='write', method='POST', route=route, json={'purpose': purpose, 'principalId': principalId, 'noticeVersion': noticeVersion, 'channel': channel}, idempotency_key=idempotency_key, confirm=confirm)

    return mcp


def main() -> None:
    build_server().run(transport="stdio")


if __name__ == "__main__":
    main()
