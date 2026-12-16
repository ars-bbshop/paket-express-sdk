"""Zero-dependency Python 3 SDK for Paket Express (https://paketexpress.uz)."""

from __future__ import annotations

import hashlib
import hmac
import json
import urllib.error
import urllib.request
from typing import Any, Dict, Optional


class PaketExpressError(RuntimeError):
    """Raised when the Paket Express API returns a non-2xx HTTP response."""

    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(f"Paket Express API error {status_code}: {message}")
        self.status_code = status_code
        self.message = message


class PaketExpressClient:
    """Lightweight client using only the Python standard library."""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://paketexpress.uz",
        timeout_sec: float = 15.0,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout_sec = timeout_sec

    def _request(
        self,
        method: str,
        path: str,
        payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-API-Key": self.api_key,
        }
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise PaketExpressError(exc.code, body) from exc

    def calculate_quote(
        self,
        *,
        zone_code: str = "tashkent_city",
        weight_kg: float = 1.0,
        volume_tier: str = "start",
        cod_amount_uzs: int = 0,
        need_pickup: bool = False,
        need_fulfillment: bool = False,
        need_callcenter: bool = False,
    ) -> Dict[str, Any]:
        """Calculate public tariff quote in UZS."""
        return self._request(
            "POST",
            "/api/v1/public/pe/quote",
            {
                "zone_code": zone_code,
                "weight_kg": weight_kg,
                "volume_tier": volume_tier,
                "cod_amount_uzs": cod_amount_uzs,
                "need_pickup": need_pickup,
                "need_fulfillment": need_fulfillment,
                "need_callcenter": need_callcenter,
            },
        )

    def create_order(self, order_payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create a merchant shipment order."""
        return self._request("POST", "/api/merchant/v1/orders", order_payload)

    def get_order(self, tracking_number: str) -> Dict[str, Any]:
        """Fetch public or merchant shipment tracking details."""
        return self._request("GET", f"/api/v1/public/tracking/{tracking_number}")

    @staticmethod
    def verify_webhook_signature(
        raw_body: bytes,
        signature_header: str,
        webhook_secret: str,
    ) -> bool:
        """Verify HMAC-SHA256 webhook signature from Paket Express."""
        expected = hmac.new(
            webhook_secret.encode("utf-8"),
            raw_body,
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, signature_header.strip())
