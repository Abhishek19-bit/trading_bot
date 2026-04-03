"""
client.py – Binance Futures Testnet REST client wrapper
"""

import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode

from bot.logging_config import get_logger

logger = get_logger(__name__)

BASE_URL = "https://testnet.binancefuture.com"


class BinanceClient:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #

    def _sign(self, params: dict) -> dict:
        params["timestamp"] = int(time.time() * 1000)
        query = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode(), query.encode(), hashlib.sha256
        ).hexdigest()
        params["signature"] = signature
        return params

    def _get(self, endpoint: str, params: dict = None, signed: bool = False):
        params = params or {}
        if signed:
            params = self._sign(params)
        url = BASE_URL + endpoint
        logger.info("GET %s | params=%s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            resp = self.session.get(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            logger.info("GET response: %s", data)
            return data
        except requests.exceptions.HTTPError as exc:
            logger.error("HTTP error on GET %s: %s | body=%s", url, exc, exc.response.text)
            raise
        except requests.exceptions.RequestException as exc:
            logger.error("Network error on GET %s: %s", url, exc)
            raise

    def _post(self, endpoint: str, params: dict):
        params = self._sign(params)
        url = BASE_URL + endpoint
        logger.info("POST %s | params=%s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            resp = self.session.post(url, data=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            logger.info("POST response: %s", data)
            return data
        except requests.exceptions.HTTPError as exc:
            logger.error("HTTP error on POST %s: %s | body=%s", url, exc, exc.response.text)
            raise
        except requests.exceptions.RequestException as exc:
            logger.error("Network error on POST %s: %s", url, exc)
            raise

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #

    def get_exchange_info(self):
        """Fetch exchange info (symbol metadata)."""
        return self._get("/fapi/v1/exchangeInfo")

    def get_account(self):
        """Fetch account / balance info."""
        return self._get("/fapi/v2/account", signed=True)

    def place_order(self, **kwargs) -> dict:
        """Place any futures order. kwargs are the raw Binance order params."""
        return self._post("/fapi/v1/order", kwargs)

    def cancel_order(self, symbol: str, order_id: int) -> dict:
        """Cancel an open order."""
        params = {"symbol": symbol, "orderId": order_id}
        # Binance cancel uses DELETE; keep it simple with a signed GET-style delete
        params = self._sign(params)
        url = BASE_URL + "/fapi/v1/order"
        logger.info("DELETE %s | params=%s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            resp = self.session.delete(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            logger.info("DELETE response: %s", data)
            return data
        except requests.exceptions.HTTPError as exc:
            logger.error("HTTP error on DELETE %s: %s | body=%s", url, exc, exc.response.text)
            raise

    def get_open_orders(self, symbol: str = None) -> list:
        params = {}
        if symbol:
            params["symbol"] = symbol
        return self._get("/fapi/v1/openOrders", params, signed=True)
