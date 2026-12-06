"""CLI entry point.

Examples:
  python -m token_dd_agent --coin solana
  python -m token_dd_agent --coin jupiter-exchange-solana
  python -m token_dd_agent --mint JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .agent import gather_for_coin, gather_for_mint
from .client import CoinGeckoClient, SolanaRpcClient
from .memo import render_html, render_markdown


def _load_dotenv() -> None:
    env_file = Path(".env")
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="token-dd-agent",
                                     description="Token Due-Diligence Agent (CoinGecko + Solana)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--coin", help="CoinGecko coin id, e.g. solana")
    group.add_argument("--mint", help="Solana token mint address")
    parser.add_argument("--days", type=int, default=30, help="price-history window (default 30)")
    parser.add_argument("--out", default="out", help="output directory (default ./out)")
    args = parser.parse_args(argv)

    _load_dotenv()
    cg = CoinGeckoClient()
    if args.coin:
        facts = gather_for_coin(cg, args.coin, days=args.days)
        slug = args.coin
    else:
        facts = gather_for_mint(cg, SolanaRpcClient(), args.mint)
        slug = f"mint-{args.mint[:8]}"

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    md_path = out / f"memo-{slug}.md"
    html_path = out / f"memo-{slug}.html"
    md_path.write_text(render_markdown(facts))
    html_path.write_text(render_html(facts))
    print(f"Wrote {md_path}")
    print(f"Wrote {html_path}")
    if facts.get("errors"):
        print("Data gaps (also listed in the memo):", file=sys.stderr)
        for e in facts["errors"]:
            print(f"  - {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
