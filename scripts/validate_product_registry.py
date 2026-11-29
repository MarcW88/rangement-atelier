"""Validate product registry fields and image provenance."""

import re
from urllib.parse import parse_qs, urlsplit

ALLOWED_IMAGE_SOURCES = {"UNSET", "OWN", "MANUFACTURER_AUTHORIZED", "MANUFACTURER_PUBLIC", "AMAZON_CREATORS_API"}
ALLOWED_AFFILIATE_HOSTS = {"amazon.fr", "www.amazon.fr", "amazon.com.be", "www.amazon.com.be"}
FORBIDDEN_COMMERCE_KEYS = {"price", "current_price", "reference_price", "discount", "discount_pct"}
ASIN_RE = re.compile(r"^[A-Z0-9]{10}$")


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def walk_keys(value):
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from walk_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_keys(child)


def validate_registry(registry_data: dict, affiliate_data: dict) -> dict[str, dict]:
    products = registry_data.get("products", {})
    forbidden = FORBIDDEN_COMMERCE_KEYS & set(walk_keys(registry_data))
    if forbidden:
        fail("static commerce data is forbidden in product registry: " + ", ".join(sorted(forbidden)))

    amazon_config = affiliate_data.get("amazon_fr", {})
    tracking_id = (amazon_config.get("tracking_id") or "").strip()
    base_url = (amazon_config.get("base_url") or "").strip()
    parsed_base = urlsplit(base_url)
    if not tracking_id:
        fail("Amazon.fr tracking_id is missing")
    if parsed_base.scheme != "https" or parsed_base.hostname not in {"amazon.fr", "www.amazon.fr"}:
        fail("Amazon.fr base_url must be an HTTPS amazon.fr URL")

    for product_id, product in products.items():
        for key in ("name", "internal_url", "image", "amazon", "specs", "best_for"):
            if key not in product:
                fail(f"{product_id}: missing {key}")
        if not product["internal_url"].startswith("/"):
            fail(f"{product_id}: internal_url must be site-relative")
        if not 1 <= len(product.get("specs", [])) <= 5:
            fail(f"{product_id}: keep 1 to 5 decision-useful specs")

        image = product["image"]
        source_type = image.get("source_type")
        image_url = (image.get("url") or "").strip()
        if source_type not in ALLOWED_IMAGE_SOURCES:
            fail(f"{product_id}: invalid image source {source_type}")
        if image_url and source_type == "UNSET":
            fail(f"{product_id}: image URL requires an explicit source type")
        if source_type == "MANUFACTURER_AUTHORIZED" and image_url and not image.get("rights_checked"):
            fail(f"{product_id}: manufacturer image requires rights_checked=true")
        if source_type == "MANUFACTURER_PUBLIC" and image_url:
            # Provenance is distinct from verified reproduction rights.
            if image.get("rights_checked") is not False or image.get("rights_status") != "not_verified_owner_requested_use":
                fail(f"{product_id}: public manufacturer imagery must disclose unverified rights")
            for key in ("source_page", "original_url"):
                if urlsplit(image.get(key, "")).scheme != "https":
                    fail(f"{product_id}: public manufacturer imagery requires HTTPS {key}")
            if not image.get("attribution") or not image.get("rights_basis"):
                fail(f"{product_id}: public manufacturer imagery requires attribution and rights context")
        if source_type == "AMAZON_CREATORS_API" and image_url and not image_url.startswith("https://"):
            fail(f"{product_id}: Creators API image must remain a remote HTTPS URL")

        amazon = product["amazon"]
        asin = (amazon.get("asin") or "").strip()
        if asin and not ASIN_RE.fullmatch(asin):
            fail(f"{product_id}: invalid Amazon ASIN {asin!r}")

        affiliate_url = (amazon.get("affiliate_url") or "").strip()
        if affiliate_url:
            parsed = urlsplit(affiliate_url)
            if parsed.scheme != "https" or parsed.hostname not in ALLOWED_AFFILIATE_HOSTS:
                fail(f"{product_id}: unsupported Amazon affiliate URL")
            if parse_qs(parsed.query).get("tag") != [tracking_id]:
                fail(f"{product_id}: Amazon affiliate URL must use tracking id {tracking_id}")
            if asin and f"/dp/{asin}" not in parsed.path:
                fail(f"{product_id}: affiliate URL does not match configured ASIN {asin}")
    return products
