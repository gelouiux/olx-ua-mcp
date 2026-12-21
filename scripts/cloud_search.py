"""Read-only live test using the existing OLX REST client, without fallback routes."""
from __future__ import annotations

import argparse
import asyncio
import json
import sys

from olxscraper.backends.base import OlxError
from olxscraper.backends.rest import RestClient
from olxscraper.backends.transport import CurlTransport
from olxscraper.config import Config
from olxscraper.models import SearchFilters


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--limit", type=int, choices=range(1, 11), default=5)
    parser.add_argument("--city-id", type=int)
    parser.add_argument("--price-to", type=float)
    args = parser.parse_args()
    cfg = Config(transport_chain=("curl",), curl_user_agent=None)
    client = RestClient(cfg, transport=CurlTransport(cfg))
    filters = SearchFilters(
        query=args.query, city_id=args.city_id, price_to=args.price_to
    )
    try:
        ads = await client.search(filters, args.limit)
    except OlxError as exc:
        print(f"Live OLX request failed: {exc}", file=sys.stderr)
        return 3
    print(json.dumps([
        {
            "id": ad.id,
            "title": ad.title,
            "url": ad.url,
            "price": ad.price.model_dump(mode="json"),
            "location": ad.location.model_dump(mode="json"),
            "created_time": ad.created_time.isoformat() if ad.created_time else None,
            "state": ad.state,
        }
        for ad in ads
    ], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
