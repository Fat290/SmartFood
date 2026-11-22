"""Open Food Facts product lookup by barcode (open data, ODbL). Only the barcode leaves the server."""

import httpx

from app.core.config import settings
from app.core.exceptions import Unavailable
from app.modules.inventory.domain.entities import BarcodeLookup
from app.modules.inventory.domain.reports import category_from_tags

_FIELDS = "product_name,brands,quantity,categories_tags,image_front_small_url"
# Open Food Facts asks API clients for a descriptive User-Agent; a generic app name, no personal contact details
_HEADERS = {"User-Agent": "SmartFoodGuardian/0.1 (food inventory app)"}


async def lookup(code: str) -> BarcodeLookup:
    try:
        async with httpx.AsyncClient(timeout=8, headers=_HEADERS) as http:
            r = await http.get(f"{settings.open_food_facts_url}/api/v2/product/{code}.json", params={"fields": _FIELDS})
        if r.status_code == 404:
            return BarcodeLookup(code, False, None, None, None, None, None)
        r.raise_for_status()
        data = r.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise Unavailable("The product database is not reachable right now; type the name instead") from exc
    p = data.get("product") or {}
    name = (p.get("product_name") or "").strip()
    if data.get("status") != 1 or not name:
        return BarcodeLookup(code, False, None, None, None, None, None)
    brand = (p.get("brands") or "").split(",")[0].strip() or None
    return BarcodeLookup(
        code=code,
        found=True,
        name=name[:200],
        brand=brand[:120] if brand else None,
        quantity=(p.get("quantity") or "").strip()[:60] or None,
        category=category_from_tags(p.get("categories_tags") or []),
        image_url=p.get("image_front_small_url"),
    )
