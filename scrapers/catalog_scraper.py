"""Catalog price scraper targeting books.toscrape.com."""

from __future__ import annotations

from bs4 import BeautifulSoup
import httpx

DEFAULT_URL = "https://books.toscrape.com/"
# Deliberately broken selector so the AgentOps scraping-fleet workflow can diagnose and fix it.
PRICE_SELECTOR = "p.broken-price-selector"


def parse_prices(html: str, selector: str = PRICE_SELECTOR) -> list[str]:
    """Extract product price strings from catalog HTML."""
    soup = BeautifulSoup(html, "html.parser")
    return [
        node.get_text(strip=True)
        for node in soup.select(selector)
        if node.get_text(strip=True)
    ]


def fetch_prices(url: str = DEFAULT_URL) -> list[str]:
    """Fetch the catalog page and return extracted price strings."""
    response = httpx.get(url, timeout=15.0, follow_redirects=False)
    response.raise_for_status()
    return parse_prices(response.text, selector=PRICE_SELECTOR)
