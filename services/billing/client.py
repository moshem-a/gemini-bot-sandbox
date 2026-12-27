"""HTTP client helpers for the internal billing service."""

from __future__ import annotations

from typing import Any

import httpx


def fetch_invoice(
    invoice_id: str,
    api_token: str,
    base_url: str = "https://billing.example.com",
) -> dict[str, Any]:
    """Fetch a single invoice by ID from the billing API."""
    url = f"{base_url.rstrip('/')}/invoices/{invoice_id}"
    headers = {"Authorization": f"Bearer {api_token}"}
    response = httpx.get(url, headers=headers, timeout=10.0)
    response.raise_for_status()
    return dict(response.json())
