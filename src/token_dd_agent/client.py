"""HTTP clients for CoinGecko API and Solana public RPC.

Design rules:
- No API key required: falls back to the free/demo tier.
- Retries with exponential backoff on HTTP 429 / 5xx.
- Never raises for a single failed endpoint in the agent flow: callers
  record the failure and the memo states the data is unavailable.
"""
from __future__ import annotations

import os
import time
from typing import Any, Optional

import requests

DEFAULT_BASE = "https://api.coingecko.com/api/v3"
PRO_BASE = "https://pro-api.coingecko.com/api/v3"
DEFAULT_RPC = "https://api.mainnet-beta.solana.com"


class ApiError(Exception):
    def __init__(self, endpoint: str, status: Optional[int], message: str):
        super().__init__(f"{endpoint}: HTTP {status}: {message}")
        self.endpoint = endpoint
        self.status = status
        self.message = message


def _request_json(method: str, url: str, *, headers=None, params=None,
                  json_body=None, timeout=30, retries=3, session=None) -> Any:
    sess = session or requests
    last_exc = None
    for attempt in range(retries):
        try:
            resp = sess.request(method, url, headers=headers, params=params,
                                json=json_body, timeout=timeout)
        except requests.RequestException as exc:  # network error
            last_exc = ApiError(url, None, str(exc))
            time.sleep(2 ** attempt)
            continue
        if resp.status_code == 200:
            return resp.json()
        if resp.status_code in (429, 500, 502, 503, 504) and attempt < retries - 1:
            wait = float(resp.headers.get("Retry-After", 2 ** attempt * 2))
            time.sleep(min(wait, 30))
            continue
        raise ApiError(url, resp.status_code, resp.text[:300])
    raise last_exc or ApiError(url, None, "request failed after retries")


class CoinGeckoClient:
    """CoinGecko REST client (standard + onchain APIs)."""

    def __init__(self, api_key: Optional[str] = None, base: Optional[str] = None,
                 session=None):
        self.api_key = api_key if api_key is not None else os.environ.get("COINGECKO_API_KEY", "")
        self.base = (base or os.environ.get("COINGECKO_API_BASE") or DEFAULT_BASE).rstrip("/")
        self.session = session

    def _headers(self) -> dict:
        if not self.api_key:
            return {"accept": "application/json"}
        # Pro/Analyst keys use a different header than Demo keys.
        if "pro-api" in self.base:
            return {"accept": "application/json", "x-cg-pro-api-key": self.api_key}
        return {"accept": "application/json", "x-cg-demo-api-key": self.api_key}

    def get(self, path: str, params: Optional[dict] = None) -> Any:
        url = f"{self.base}{path}"
        return _request_json("GET", url, headers=self._headers(),
                             params=params or {}, session=self.session)

    # --- Standard API -------------------------------------------------
    def coin(self, coin_id: str) -> Any:
        return self.get(f"/coins/{coin_id}", {
            "localization": "false", "tickers": "false",
            "market_data": "true", "community_data": "false",
            "developer_data": "false", "sparkline": "false"})

    def market_chart(self, coin_id: str, days: int = 30) -> Any:
        return self.get(f"/coins/{coin_id}/market_chart",
                        {"vs_currency": "usd", "days": str(days)})

    def markets(self, coin_ids: list[str]) -> Any:
        return self.get("/coins/markets", {
            "vs_currency": "usd", "ids": ",".join(coin_ids),
            "price_change_percentage": "24h,7d,30d"})

    def category_coins(self, category: str, per_page: int = 10) -> Any:
        return self.get("/coins/markets", {
            "vs_currency": "usd", "category": category,
            "order": "market_cap_desc", "per_page": str(per_page), "page": "1",
            "price_change_percentage": "24h,7d,30d"})

    # --- Onchain API (GeckoTerminal-powered) --------------------------
    def onchain_token(self, network: str, address: str) -> Any:
        return self.get(f"/onchain/networks/{network}/tokens/{address}")

    def onchain_token_pools(self, network: str, address: str) -> Any:
        return self.get(f"/onchain/networks/{network}/tokens/{address}/pools",
                        {"sort": "h24_volume_usd_desc"})

    def onchain_top_holders(self, network: str, address: str) -> Any:
        return self.get(f"/onchain/networks/{network}/tokens/{address}/top_holders")


class SolanaRpcClient:
    """Minimal Solana JSON-RPC client (public endpoint by default)."""

    def __init__(self, url: Optional[str] = None, session=None):
        self.url = url or os.environ.get("SOLANA_RPC_URL") or DEFAULT_RPC
        self.session = session

    def _rpc(self, method: str, params: list) -> Any:
        data = _request_json("POST", self.url, json_body={
            "jsonrpc": "2.0", "id": 1, "method": method, "params": params},
            session=self.session)
        if isinstance(data, dict) and data.get("error"):
            raise ApiError(method, None, str(data["error"]))
        return data.get("result") if isinstance(data, dict) else data

    def mint_info(self, mint_address: str) -> dict:
        """Return parsed SPL mint info: supply, decimals, authorities."""
        result = self._rpc("getAccountInfo",
                           [mint_address, {"encoding": "jsonParsed"}])
        value = (result or {}).get("value") or {}
        parsed = ((value.get("data") or {}).get("parsed") or {}).get("info") or {}
        return {
            "address": mint_address,
            "supply_raw": parsed.get("supply"),
            "decimals": parsed.get("decimals"),
            "mint_authority": parsed.get("mintAuthority"),
            "freeze_authority": parsed.get("freezeAuthority"),
            "is_initialized": parsed.get("isInitialized"),
            "owner_program": value.get("owner"),
            "source": f"Solana RPC getAccountInfo({mint_address})",
        }
