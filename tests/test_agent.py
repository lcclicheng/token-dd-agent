"""Unit tests with recorded/mock API responses — no network access."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from token_dd_agent import analysis
from token_dd_agent.agent import gather_for_coin, gather_for_mint
from token_dd_agent.client import ApiError
from token_dd_agent.memo import render_html, render_markdown

JUP_MINT = "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN"

COIN = {
    "name": "Jupiter", "symbol": "jup",
    "categories": ["Solana Ecosystem"],
    "platforms": {"solana": JUP_MINT},
    "market_data": {
        "current_price": {"usd": 0.85}, "market_cap": {"usd": 1_150_000_000},
        "fully_diluted_valuation": {"usd": 8_500_000_000},
        "total_volume": {"usd": 42_000_000},
        "price_change_percentage_24h": 1.5, "price_change_percentage_7d": -2.0,
        "price_change_percentage_30d": 9.0,
        "ath": {"usd": 2.0}, "atl": {"usd": 0.4},
        "circulating_supply": 1_350_000_000, "total_supply": 10_000_000_000,
    },
}
CHART = {"prices": [[i, 0.80 + 0.01 * (i % 5)] for i in range(31)]}
PEERS = [{"name": "Jupiter", "symbol": "jup", "current_price": 0.85,
          "market_cap": 1_150_000_000, "price_change_percentage_30d_in_currency": 9.0}]
ONCHAIN_TOKEN = {"data": {"attributes": {
    "name": "Jupiter", "symbol": "JUP", "price_usd": "0.85",
    "market_cap_usd": "1150000000", "fdv_usd": "8500000000",
    "volume_usd": {"h24": "42000000"}, "total_reserve_in_usd": "12000000"}}}
POOLS = {"data": [{"attributes": {"name": "JUP/SOL", "reserve_in_usd": "5000000",
                                  "volume_usd": {"h24": "3000000"}},
                   "relationships": {"dex": {"data": {"id": "raydium"}}}}]}


class FakeCG:
    def __init__(self, fail_holders=True):
        self.fail_holders = fail_holders
    def coin(self, cid): return COIN
    def market_chart(self, cid, days=30): return CHART
    def category_coins(self, slug, per_page=5): return PEERS
    def onchain_token(self, net, addr): return ONCHAIN_TOKEN
    def onchain_token_pools(self, net, addr): return POOLS
    def onchain_top_holders(self, net, addr):
        if self.fail_holders:
            raise ApiError("top_holders", 404, "not found on this plan")
        # Real Analyst-tier shape (verified live 2026-12-06): data is a
        # single object, holders live under attributes.holders and
        # percentage is a string.
        return {"data": {"id": "solana_X", "type": "top_holder",
                         "attributes": {"holders": [
                             {"rank": 1, "address": "A1", "percentage": "42.0"},
                             {"rank": 2, "address": "A2", "percentage": "10.5"}]}}}


class FakeRPC:
    def __init__(self, mint_auth=None, freeze_auth=None):
        self.mint_auth, self.freeze_auth = mint_auth, freeze_auth
    def mint_info(self, addr):
        return {"address": addr, "supply_raw": "10000000000000000", "decimals": 6,
                "mint_authority": self.mint_auth, "freeze_authority": self.freeze_auth,
                "is_initialized": True, "owner_program": "Tokenkeg",
                "source": f"Solana RPC getAccountInfo({addr})"}


class TestAnalysis(unittest.TestCase):
    def test_volatility_none_on_short_series(self):
        self.assertIsNone(analysis.daily_volatility([1.0, 2.0]))
    def test_volatility_positive(self):
        self.assertGreater(analysis.daily_volatility([1, 1.1, 0.9, 1.2, 0.8]), 0)
    def test_authority_flags(self):
        flags = analysis.build_risk_flags({"mint_authority": "ABC", "freeze_authority": "DEF"})
        codes = {f["code"] for f in flags}
        self.assertIn("mint_authority", codes); self.assertIn("freeze_authority", codes)
    def test_no_flags_low(self):
        flags = analysis.build_risk_flags({})
        self.assertEqual(flags[0]["level"], "LOW")


    def test_daily_closes_collapses_intraday(self):
        day = 86_400_000
        pairs = [[0, 1.0], [day // 2, 1.5], [day, 2.0], [2 * day, 3.0]]
        self.assertEqual(analysis.daily_closes(pairs), [1.5, 2.0, 3.0])


class TestGatherCoin(unittest.TestCase):
    def test_memo_has_sources_and_gap(self):
        facts = gather_for_coin(FakeCG(), "jupiter-exchange-solana", rpc=FakeRPC())
        md = render_markdown(facts)
        self.assertIn("GET /coins/jupiter-exchange-solana", md)
        self.assertIn("not financial advice", md.lower())
        # holders endpoint failed -> memo must say so, not invent a number
        self.assertIn("Holder concentration unavailable", md)
        self.assertIn("Mint authority (Solana RPC)", md)
    def test_html_renders(self):
        facts = gather_for_coin(FakeCG(), "jupiter-exchange-solana", rpc=FakeRPC())
        self.assertIn("<table>", render_html(facts))
    def test_concentration_flag_when_holders_available(self):
        facts = gather_for_coin(FakeCG(fail_holders=False), "jupiter-exchange-solana", rpc=FakeRPC())
        codes = {f["code"] for f in facts["flags"]}
        self.assertIn("concentration", codes)
    def test_real_holders_shape_parsed(self):
        facts = gather_for_coin(FakeCG(fail_holders=False), "jupiter-exchange-solana", rpc=FakeRPC())
        self.assertAlmostEqual(facts["_top_holder_pct"], 42.0)
        md = render_markdown(facts)
        self.assertIn("Largest holder share", md)
        self.assertIn("42.00%", md)


class TestGatherMint(unittest.TestCase):
    def test_active_authorities_flagged(self):
        facts = gather_for_mint(FakeCG(), FakeRPC(mint_auth="Auth111"), JUP_MINT)
        codes = {f["code"] for f in facts["flags"]}
        self.assertIn("mint_authority", codes)
        md = render_markdown(facts)
        self.assertIn("Auth111", md)


if __name__ == "__main__":
    unittest.main()
