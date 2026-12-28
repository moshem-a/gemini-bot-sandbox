"""Unit tests for the billing service HTTP client."""

from __future__ import annotations

from typing import Any

import httpx
import pytest

from services.billing.client import fetch_invoice, summarize_batch


class _DummyResponse:
    def __init__(self, payload: dict[str, Any], *, status_code: int = 200) -> None:
        self._payload = payload
        self.status_code = status_code
        self.checked_status = False

    def raise_for_status(self) -> None:
        self.checked_status = True
        if self.status_code >= 400:
            request = httpx.Request("GET", "https://billing.example.com/invoices/inv-err")
            response = httpx.Response(self.status_code, request=request)
            raise httpx.HTTPStatusError("upstream failure", request=request, response=response)

    def json(self) -> dict[str, Any]:
        return dict(self._payload)


def test_fetch_invoice_sets_timeout_and_checks_status(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, Any] = {}
    resp = _DummyResponse({"id": "inv-1", "amount": 42.5})

    def fake_get(url: str, **kwargs: Any) -> _DummyResponse:
        captured["url"] = url
        captured["kwargs"] = kwargs
        return resp

    monkeypatch.setattr(httpx, "get", fake_get)
    result = fetch_invoice("inv-1", "sandbox-unit-credential")

    assert result == {"id": "inv-1", "amount": 42.5}
    assert resp.checked_status is True
    timeout = captured["kwargs"].get("timeout")
    assert timeout is not None and float(timeout) > 0


def test_fetch_invoice_raises_without_leaking_token(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    secret_value = "sandbox-do-not-print-987654"
    resp = _DummyResponse({}, status_code=502)

    def fake_get(url: str, **kwargs: Any) -> _DummyResponse:
        return resp

    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(httpx.HTTPStatusError):
        fetch_invoice("inv-err", secret_value)

    io_out = capsys.readouterr()
    assert secret_value not in io_out.out
    assert secret_value not in io_out.err


def test_summarize_batch_sums_invoice_amounts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    responses = {
        "inv-1": _DummyResponse({"id": "inv-1", "amount": 10.0}),
        "inv-2": _DummyResponse({"id": "inv-2", "amount": 25.5}),
    }
    timeouts: list[Any] = []

    def fake_get(url: str, **kwargs: Any) -> _DummyResponse:
        timeouts.append(kwargs.get("timeout"))
        invoice_id = url.rsplit("/", 1)[-1]
        return responses[invoice_id]

    monkeypatch.setattr(httpx, "get", fake_get)
    summary = summarize_batch(["inv-1", "inv-2"], "sandbox-unit-credential")

    assert summary == {"count": 2, "total_amount": 35.5}
    assert all(t is not None and float(t) > 0 for t in timeouts)
    assert all(r.checked_status for r in responses.values())
