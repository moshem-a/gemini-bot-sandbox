"""Unit tests for the catalog price scraper."""

from __future__ import annotations

from scrapers.catalog_scraper import PRICE_SELECTOR, parse_prices

SAMPLE_HTML = """
<html>
  <body>
    <article class="product_pod">
      <h3><a title="A Light in the Attic">A Light in the ...</a></h3>
      <div class="product_price">
        <p class="price_color">£51.77</p>
        <p class="instock availability">In stock</p>
      </div>
    </article>
  </body>
</html>
"""


def test_parse_prices_extracts_price_color() -> None:
    assert parse_prices(SAMPLE_HTML, selector="p.price_color") == ["£51.77"]
    assert parse_prices(SAMPLE_HTML, selector="p.missing") == []


def test_price_selector_is_configured() -> None:
    assert isinstance(PRICE_SELECTOR, str) and bool(PRICE_SELECTOR.strip())
