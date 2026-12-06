"""Pure analysis helpers: volatility, distances, risk flags.

Every function tolerates missing data (returns None) — the memo layer
renders None as 'unavailable', never as an invented number.
"""
from __future__ import annotations

import math
import statistics
from typing import Optional


def pct_change(first: float, last: float) -> Optional[float]:
    if not first:
        return None
    return (last - first) / first * 100.0


def daily_closes(pairs: list) -> list[float]:
    """Collapse [timestamp_ms, price] pairs to one close per UTC day
    (CoinGecko returns intraday points for a 30d window)."""
    by_day: dict = {}
    for ts, price in pairs:
        if isinstance(ts, (int, float)) and isinstance(price, (int, float)):
            by_day[int(ts) // 86_400_000] = float(price)
    return [by_day[d] for d in sorted(by_day)]


def daily_volatility(prices: list[float]) -> Optional[float]:
    """Standard deviation of daily simple returns, in percent."""
    if not prices or len(prices) < 3:
        return None
    returns = []
    for a, b in zip(prices, prices[1:]):
        if a:
            returns.append((b - a) / a)
    if len(returns) < 2:
        return None
    return statistics.pstdev(returns) * 100.0


def distance_pct(current: Optional[float], reference: Optional[float]) -> Optional[float]:
    if current is None or not reference:
        return None
    return (current - reference) / reference * 100.0


def build_risk_flags(facts: dict) -> list[dict]:
    """facts keys (all optional): daily_vol_pct, total_pool_reserve_usd,
    mint_authority, freeze_authority, top_holder_pct, market_cap_usd,
    ath_distance_pct, volume_24h_usd.
    Returns [{level: HIGH|MEDIUM|LOW|INFO, code, detail}]."""
    flags: list[dict] = []

    vol = facts.get("daily_vol_pct")
    if vol is not None:
        if vol > 5:
            flags.append({"level": "HIGH", "code": "volatility",
                          "detail": f"30d daily volatility is {vol:.2f}% (>5%/day)."})
        elif vol > 3:
            flags.append({"level": "MEDIUM", "code": "volatility",
                          "detail": f"30d daily volatility is {vol:.2f}% (>3%/day)."})

    reserve = facts.get("total_pool_reserve_usd")
    if reserve is not None:
        if reserve < 50_000:
            flags.append({"level": "HIGH", "code": "liquidity",
                          "detail": f"Total onchain pool reserves are only ${reserve:,.0f} (<$50k) — thin liquidity, high slippage risk."})
        elif reserve < 500_000:
            flags.append({"level": "MEDIUM", "code": "liquidity",
                          "detail": f"Total onchain pool reserves are ${reserve:,.0f} (<$500k) — modest liquidity."})

    if facts.get("mint_authority"):
        flags.append({"level": "HIGH", "code": "mint_authority",
                      "detail": f"Mint authority is still active ({facts['mint_authority']}) — new supply can be minted."})
    if facts.get("freeze_authority"):
        flags.append({"level": "HIGH", "code": "freeze_authority",
                      "detail": f"Freeze authority is still active ({facts['freeze_authority']}) — token accounts can be frozen."})

    top = facts.get("top_holder_pct")
    if top is not None:
        if top > 30:
            flags.append({"level": "HIGH", "code": "concentration",
                          "detail": f"Largest holder controls {top:.1f}% of supply (>30%)."})
        elif top > 15:
            flags.append({"level": "MEDIUM", "code": "concentration",
                          "detail": f"Largest holder controls {top:.1f}% of supply (>15%)."})

    mcap = facts.get("market_cap_usd")
    if mcap is not None and mcap < 10_000_000:
        flags.append({"level": "MEDIUM", "code": "small_cap",
                      "detail": f"Market cap is ${mcap:,.0f} (<$10M) — micro-cap, expect sharp moves."})

    ath_d = facts.get("ath_distance_pct")
    if ath_d is not None and ath_d < -80:
        flags.append({"level": "INFO", "code": "ath_distance",
                      "detail": f"Price is {abs(ath_d):.1f}% below its all-time high."})

    if not flags:
        flags.append({"level": "LOW", "code": "none",
                      "detail": "No risk flags triggered by the available data. This is not a safety guarantee."})
    return flags
