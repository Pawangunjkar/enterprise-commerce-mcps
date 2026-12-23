"""Signs ONDC (Beckn) requests the way the suite's seller gateway verifies them."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import time
from typing import Any

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import load_der_private_key

VALID_SECONDS = 300


def sign_beckn(payload: dict[str, Any], *, now: int | None = None) -> tuple[str, dict[str, str]]:
    """Return the exact body to send and its Authorization header.

    ECS_ONDC_KEY_ID is "<subscriber id>|<key id>|ed25519" and must match a row in the gateway's ondc_subscriber
    table. ECS_ONDC_PRIVATE_KEY is the base64 PKCS#8 Ed25519 key that belongs to it.
    """
    key_id = os.environ.get("ECS_ONDC_KEY_ID", "").strip()
    private_key = os.environ.get("ECS_ONDC_PRIVATE_KEY", "").strip()
    if not key_id or not private_key:
        raise ValueError(
            "ONDC requests must be signed by a registered buyer app: set ECS_ONDC_KEY_ID and ECS_ONDC_PRIVATE_KEY"
        )
    key = load_der_private_key(base64.b64decode(private_key), password=None)
    if not isinstance(key, Ed25519PrivateKey):
        raise ValueError("ECS_ONDC_PRIVATE_KEY is not an Ed25519 key")  # noqa: TRY004 - shown to the user as a tool error
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    created = int(time.time()) if now is None else now
    expires = created + VALID_SECONDS
    digest = base64.b64encode(hashlib.blake2b(body.encode("utf-8"), digest_size=64).digest()).decode()
    signing_string = f"(created): {created}\n(expires): {expires}\ndigest: BLAKE-512={digest}"
    signature = base64.b64encode(key.sign(signing_string.encode("utf-8"))).decode()
    header = (
        f'Signature keyId="{key_id}",algorithm="ed25519",created="{created}",expires="{expires}",'
        f'headers="(created) (expires) digest",signature="{signature}"'
    )
    return body, {"Authorization": header}
