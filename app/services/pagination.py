from __future__ import annotations

import base64
import json
from typing import Any
from urllib.parse import urlencode

from app.config import BASE_URL, DEFAULT_PAGE_SIZE


def encode_cursor(offset: int) -> str:
    payload = json.dumps({"offset": offset})
    return base64.urlsafe_b64encode(payload.encode()).decode()


def decode_cursor(cursor: str | None) -> int:
    if not cursor:
        return 0
    try:
        payload = json.loads(base64.urlsafe_b64decode(cursor.encode()).decode())
        return int(payload.get("offset", 0))
    except (json.JSONDecodeError, ValueError, TypeError):
        return 0


def paginate(
    items: list[Any],
    *,
    base_path: str,
    query_params: dict[str, Any],
    page_size: int | None = None,
    cursor: str | None = None,
) -> tuple[list[Any], dict[str, str]]:
    size = page_size or DEFAULT_PAGE_SIZE
    offset = decode_cursor(cursor)
    page = items[offset : offset + size]
    next_offset = offset + size

    paging: dict[str, str] = {"Next": ""}
    if next_offset < len(items):
        next_params = {k: v for k, v in query_params.items() if v is not None and k != "cursor"}
        next_params["cursor"] = encode_cursor(next_offset)
        if page_size is not None:
            next_params["pageSize"] = page_size
        paging["Next"] = f"{BASE_URL}{base_path}?{urlencode(next_params, doseq=True)}"

    return page, paging
