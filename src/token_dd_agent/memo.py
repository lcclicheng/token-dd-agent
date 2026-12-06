"""Render the due-diligence memo as Markdown and standalone HTML.

Every key figure is followed by the endpoint that produced it.
Unavailable data is stated explicitly — never estimated or invented.
"""
from __future__ import annotations

import html
from datetime import datetime, timezone

DISCLAIMER = ("This memo is generated automatically from public API data for "
              "research purposes only. It is **not financial advice**. "
              "Verify every figure against the cited source before acting.")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def render_markdown(facts: dict) -> str:
    name = facts.get("name") or facts["subject"]
    sym = f" ({facts['symbol']})" if facts.get("symbol") else ""
    lines = [
        f"# Due-Diligence Memo — {name}{sym}",
        "",
        f"- Subject: `{facts['subject']}` ({facts.get('kind', 'coin')})",
        f"- Generated: {_now()}",
        "- Data attribution: CoinGecko API (https://www.coingecko.com/en/api) and Solana public RPC",
        "",
        "## Key figures (each with its source)",
        "",
        "| Metric | Value | Source endpoint |",
        "|---|---|---|",
    ]
    if facts.get("items"):
        for it in facts["items"]:
            lines.append(f"| {it['label']} | {it['value']} | `{it['source']}` |")
    else:
        lines.append("| — | unavailable | — |")
    lines += ["", "## Category peers", ""]
    if facts.get("peers"):
        lines.append(f"Category: **{facts.get('peers_category', '')}** — source: `{facts.get('peers_source', '')}`")
        lines += ["", "| Token | Price (USD) | Market cap (USD) | 30d change |", "|---|---|---|---|"]
        for p in facts["peers"]:
            chg = "unavailable" if p.get("change_30d") is None else f"{p['change_30d']:+.2f}%"
            price = "unavailable" if p.get("price") is None else f"${p['price']:,.4f}"
            mcap = "unavailable" if p.get("market_cap") is None else f"${p['market_cap']:,.0f}"
            lines.append(f"| {p.get('name', '')} ({p.get('symbol', '')}) | {price} | {mcap} | {chg} |")
    else:
        lines.append("Peer comparison unavailable (no category data returned).")

    lines += ["", "## Solana onchain pools (CoinGecko Onchain API)", ""]
    if facts.get("pools"):
        lines.append(f"Source: `{facts.get('pools_source', '')}`")
        lines += ["", "| Pool | Reserve (USD) | 24h volume (USD) |", "|---|---|---|"]
        for p in facts["pools"]:
            r = "unavailable" if p.get("reserve_usd") is None else f"${float(p['reserve_usd']):,.0f}"
            v = "unavailable" if p.get("volume_h24") is None else f"${float(p['volume_h24']):,.0f}"
            lines.append(f"| {p.get('name') or 'unavailable'} | {r} | {v} |")
    else:
        lines.append("No Solana pool data available for this subject (not a Solana token, or the endpoint failed — see Data gaps).")

    lines += ["", "## Risk flags", ""]
    for f in facts.get("flags", []):
        lines.append(f"- **{f['level']}** ({f['code']}): {f['detail']}")
    if facts.get("mint_info"):
        mi = facts["mint_info"]
        lines += ["",
                  f"Authority check source: `{mi.get('source', '')}` — mint authority: "
                  f"{mi.get('mint_authority') or 'none'}; freeze authority: {mi.get('freeze_authority') or 'none'}."]

    lines += ["", "## Data gaps", ""]
    if facts.get("errors"):
        for e in facts["errors"]:
            lines.append(f"- {e}")
    else:
        lines.append("- None: every planned endpoint returned data.")
    lines += ["", "---", "", DISCLAIMER, ""]
    return "\n".join(lines)


def render_html(facts: dict) -> str:
    md = render_markdown(facts)
    # Minimal, dependency-free Markdown -> HTML for the memo subset we emit.
    body, in_table, in_list = [], False, False
    for line in md.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            tag = "th" if not in_table else "td"
            if not in_table:
                body.append("<table>"); in_table = True
            body.append("<tr>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in cells) + "</tr>")
            continue
        if in_table:
            body.append("</table>"); in_table = False
        if s.startswith("# "):
            body.append(f"<h1>{html.escape(s[2:])}</h1>")
        elif s.startswith("## "):
            body.append(f"<h2>{html.escape(s[3:])}</h2>")
        elif s.startswith("- "):
            body.append(f"<p>• {html.escape(s[2:])}</p>")
        elif s in ("", "---"):
            continue
        else:
            body.append(f"<p>{html.escape(s)}</p>")
    if in_table:
        body.append("</table>")
    css = ("body{font-family:system-ui,sans-serif;max-width:860px;margin:2rem auto;padding:0 1rem}"
           "table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:4px 8px;text-align:left}")
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            f"<title>Due-Diligence Memo — {html.escape(str(facts.get('name') or facts['subject']))}</title>"
            f"<style>{css}</style></head><body>" + "\n".join(body) + "</body></html>\n")
