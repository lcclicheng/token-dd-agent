"""Agent orchestration: gather -> analyse -> facts dict for the memo.

A 'fact' is {label, value (formatted str), source (endpoint description)}.
Failed endpoints are recorded in facts['errors'] and rendered explicitly.
"""
from __future__ import annotations

from typing import Optional

from . import analysis
from .client import ApiError, CoinGeckoClient, SolanaRpcClient

NETWORK = "solana"


def _fmt_usd(v) -> str:
    if v is None:
        return "unavailable"
    try:
        return f"${float(v):,.2f}" if abs(float(v)) < 1000 else f"${float(v):,.0f}"
    except (TypeError, ValueError):
        return "unavailable"


def _fmt_pct(v) -> str:
    return "unavailable" if v is None else f"{float(v):+.2f}%"


def gather_for_coin(cg: CoinGeckoClient, coin_id: str, days: int = 30,
                    rpc: Optional[SolanaRpcClient] = None) -> dict:
    facts: dict = {"subject": coin_id, "kind": "coin", "items": [], "errors": []}
    md = {}
    try:
        coin = cg.coin(coin_id)
        md = coin.get("market_data") or {}
        facts["name"] = coin.get("name") or coin_id
        facts["symbol"] = (coin.get("symbol") or "").upper()
        facts["categories"] = coin.get("categories") or []
        # Solana mint, if this coin lives on Solana
        platforms = coin.get("platforms") or {}
        facts["solana_mint"] = platforms.get("solana") or None
        src = f"GET /coins/{coin_id}"
        facts["items"] += [
            {"label": "Current price (USD)", "value": _fmt_usd((md.get("current_price") or {}).get("usd")), "source": src},
            {"label": "Market cap (USD)", "value": _fmt_usd((md.get("market_cap") or {}).get("usd")), "source": src},
            {"label": "Fully diluted valuation (USD)", "value": _fmt_usd((md.get("fully_diluted_valuation") or {}).get("usd")), "source": src},
            {"label": "24h total volume (USD)", "value": _fmt_usd((md.get("total_volume") or {}).get("usd")), "source": src},
            {"label": "24h price change", "value": _fmt_pct(md.get("price_change_percentage_24h")), "source": src},
            {"label": "7d price change", "value": _fmt_pct(md.get("price_change_percentage_7d")), "source": src},
            {"label": "30d price change", "value": _fmt_pct(md.get("price_change_percentage_30d")), "source": src},
            {"label": "All-time high (USD)", "value": _fmt_usd((md.get("ath") or {}).get("usd")), "source": src},
            {"label": "All-time low (USD)", "value": _fmt_usd((md.get("atl") or {}).get("usd")), "source": src},
            {"label": "Circulating supply", "value": ("unavailable" if md.get("circulating_supply") is None else f"{md['circulating_supply']:,.0f}"), "source": src},
            {"label": "Total supply", "value": ("unavailable" if md.get("total_supply") is None else f"{md['total_supply']:,.0f}"), "source": src},
        ]
        facts["_raw"] = {
            "current_price": (md.get("current_price") or {}).get("usd"),
            "ath": (md.get("ath") or {}).get("usd"),
            "market_cap_usd": (md.get("market_cap") or {}).get("usd"),
            "volume_24h_usd": (md.get("total_volume") or {}).get("usd"),
        }
    except ApiError as exc:
        facts["errors"].append(f"Coin data unavailable: {exc}")
        facts["_raw"] = {}

    # 30d history / volatility
    try:
        chart = cg.market_chart(coin_id, days=days)
        pairs = [p for p in (chart.get("prices") or []) if isinstance(p, list) and len(p) == 2]
        prices = analysis.daily_closes(pairs)
        vol = analysis.daily_volatility(prices)
        change = analysis.pct_change(prices[0], prices[-1]) if len(prices) >= 2 else None
        src = f"GET /coins/{coin_id}/market_chart?days={days}"
        facts["items"] += [
            {"label": f"{days}d price change (from chart)", "value": _fmt_pct(change), "source": src},
            {"label": f"{days}d daily volatility (stdev of daily returns)", "value": ("unavailable" if vol is None else f"{vol:.2f}%"), "source": src},
        ]
        facts["_raw"]["daily_vol_pct"] = vol
    except ApiError as exc:
        facts["errors"].append(f"Price history unavailable: {exc}")

    raw = facts.get("_raw", {})
    raw["ath_distance_pct"] = analysis.distance_pct(raw.get("current_price"), raw.get("ath"))
    if raw.get("ath_distance_pct") is not None:
        facts["items"].append({"label": "Distance from ATH", "value": _fmt_pct(raw["ath_distance_pct"]),
                               "source": f"GET /coins/{coin_id} (computed)"})

    # Category peers: compare against the first listed category
    cats = [c for c in (facts.get("categories") or []) if c]
    if cats:
        slug = cats[0].lower().replace(" ", "-").replace("/", "-")
        try:
            peers = cg.category_coins(slug, per_page=5)
            facts["peers"] = [
                {"name": p.get("name"), "symbol": (p.get("symbol") or "").upper(),
                 "price": p.get("current_price"), "market_cap": p.get("market_cap"),
                 "change_30d": p.get("price_change_percentage_30d_in_currency")}
                for p in peers if isinstance(p, dict)]
            facts["peers_source"] = f"GET /coins/markets?category={slug}"
            facts["peers_category"] = cats[0]
        except ApiError as exc:
            facts["errors"].append(f"Category peers unavailable: {exc}")

    # If this coin is a Solana token, enrich with onchain + RPC data
    if facts.get("solana_mint"):
        _enrich_solana(facts, cg, facts["solana_mint"], rpc=rpc)
    facts["risk_input"] = {
        "daily_vol_pct": raw.get("daily_vol_pct"),
        "market_cap_usd": raw.get("market_cap_usd"),
        "ath_distance_pct": raw.get("ath_distance_pct"),
        "volume_24h_usd": raw.get("volume_24h_usd"),
        "total_pool_reserve_usd": facts.get("_pool_reserve_usd"),
        "mint_authority": (facts.get("mint_info") or {}).get("mint_authority"),
        "freeze_authority": (facts.get("mint_info") or {}).get("freeze_authority"),
        "top_holder_pct": facts.get("_top_holder_pct"),
    }
    facts["flags"] = analysis.build_risk_flags(facts["risk_input"])
    return facts


def gather_for_mint(cg: CoinGeckoClient, rpc: SolanaRpcClient, mint: str) -> dict:
    facts: dict = {"subject": mint, "kind": "mint", "items": [], "errors": [],
                   "solana_mint": mint, "name": mint[:8] + "…", "symbol": ""}
    _enrich_solana(facts, cg, mint, rpc=rpc)
    facts["risk_input"] = {
        "total_pool_reserve_usd": facts.get("_pool_reserve_usd"),
        "mint_authority": (facts.get("mint_info") or {}).get("mint_authority"),
        "freeze_authority": (facts.get("mint_info") or {}).get("freeze_authority"),
        "top_holder_pct": facts.get("_top_holder_pct"),
    }
    facts["flags"] = analysis.build_risk_flags(facts["risk_input"])
    return facts


def _enrich_solana(facts: dict, cg: CoinGeckoClient, mint: str,
                   rpc: Optional[SolanaRpcClient] = None) -> None:
    rpc = rpc or SolanaRpcClient()
    # Onchain token info + pools (CoinGecko Onchain API)
    try:
        tok = cg.onchain_token(NETWORK, mint)
        attrs = ((tok.get("data") or {}).get("attributes") or {})
        if attrs.get("name"):
            facts["name"] = attrs["name"]
        if attrs.get("symbol"):
            facts["symbol"] = attrs["symbol"]
        src = f"GET /onchain/networks/solana/tokens/{mint}"
        facts["items"] += [
            {"label": "Onchain price (USD)", "value": _fmt_usd(attrs.get("price_usd")), "source": src},
            {"label": "Onchain market cap (USD)", "value": _fmt_usd(attrs.get("market_cap_usd")), "source": src},
            {"label": "Onchain FDV (USD)", "value": _fmt_usd(attrs.get("fdv_usd")), "source": src},
            {"label": "Onchain 24h volume (USD)", "value": _fmt_usd(attrs.get("volume_usd", {}).get("h24") if isinstance(attrs.get("volume_usd"), dict) else None), "source": src},
            {"label": "Onchain total reserve (USD)", "value": _fmt_usd(attrs.get("total_reserve_in_usd")), "source": src},
        ]
        try:
            facts["_pool_reserve_usd"] = float(attrs["total_reserve_in_usd"])
        except (TypeError, ValueError, KeyError):
            pass
    except ApiError as exc:
        facts["errors"].append(f"Onchain token data unavailable: {exc}")

    try:
        pools = cg.onchain_token_pools(NETWORK, mint)
        rows = []
        for p in (pools.get("data") or [])[:5]:
            a = p.get("attributes") or {}
            rows.append({"name": a.get("name"), "dex": ((p.get("relationships") or {}).get("dex") or {}).get("data", {}).get("id"),
                         "reserve_usd": a.get("reserve_in_usd"),
                         "volume_h24": (a.get("volume_usd") or {}).get("h24")})
        facts["pools"] = rows
        facts["pools_source"] = f"GET /onchain/networks/solana/tokens/{mint}/pools"
    except ApiError as exc:
        facts["errors"].append(f"Onchain pool data unavailable: {exc}")

    # Holder concentration (may not exist on free tier — say so if it fails)
    try:
        holders = cg.onchain_top_holders(NETWORK, mint)
        data = holders.get("data") or []
        # Real Analyst-tier shape: data is one object whose
        # attributes.holders is a list of {rank, address, amount,
        # percentage (string), value}. Older/other tiers may return a
        # list of holder objects — handle both.
        holder_rows = []
        if isinstance(data, dict):
            holder_rows = ((data.get("attributes") or {}).get("holders") or [])
        elif isinstance(data, list):
            holder_rows = data
        pcts = []
        for h in holder_rows:
            if not isinstance(h, dict):
                continue
            a = h.get("attributes") if isinstance(h.get("attributes"), dict) else h
            v = a.get("percentage") or a.get("share") or a.get("amount_percentage")
            if v is not None:
                try:
                    pcts.append(float(v))
                except (TypeError, ValueError):
                    continue
        if pcts:
            facts["_top_holder_pct"] = max(pcts)
            facts["items"].append({"label": "Largest holder share", "value": f"{max(pcts):.2f}%",
                                    "source": f"GET /onchain/networks/solana/tokens/{mint}/top_holders"})
        else:
            facts["errors"].append("Holder concentration: endpoint returned no usable percentages.")
    except ApiError as exc:
        facts["errors"].append(f"Holder concentration unavailable: {exc}")

    # Solana RPC: mint / freeze authority + supply
    try:
        info = rpc.mint_info(mint)
        facts["mint_info"] = info
        supply = None
        if info.get("supply_raw") is not None and info.get("decimals") is not None:
            try:
                supply = int(info["supply_raw"]) / (10 ** int(info["decimals"]))
            except (TypeError, ValueError):
                supply = None
        facts["items"] += [
            {"label": "Mint authority (Solana RPC)", "value": info.get("mint_authority") or "none (revoked/null)", "source": info["source"]},
            {"label": "Freeze authority (Solana RPC)", "value": info.get("freeze_authority") or "none (revoked/null)", "source": info["source"]},
            {"label": "Token supply (from mint, decimals-adjusted)", "value": ("unavailable" if supply is None else f"{supply:,.2f}"), "source": info["source"]},
            {"label": "Decimals", "value": ("unavailable" if info.get("decimals") is None else str(info["decimals"])), "source": info["source"]},
        ]
    except ApiError as exc:
        facts["errors"].append(f"Solana RPC mint info unavailable: {exc}")
