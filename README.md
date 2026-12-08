# Token Due-Diligence Agent

An agent that does real due-diligence work on a token — and **shows its receipts**.

Give it a CoinGecko coin id (e.g. `solana`) or a Solana token mint address.
It gathers price history, market size, category peers, onchain pool
liquidity and Solana mint-authority status, runs a small rule-based risk
engine, and writes a short memo (Markdown + HTML) in which **every key
figure is followed by the exact API endpoint that produced it**. If an
endpoint fails or a data point does not exist, the memo says so explicitly —
nothing is estimated, interpolated or invented.

Built for the **CoinGecko × Superteam "Long Tail" Hackathon — AI Agents
track** (December 2026). Project built from scratch during the hackathon
window (from 1 Dec 2026).

**Demo video (1:55):** https://www.youtube.com/watch?v=LOyVxyc3MI0

## Quick start (judges: this is all you need)

```bash
git clone <this-repo-url>
cd token-dd-agent
python3 -m venv .venv && source .venv/bin/activate   # Python 3.11+
pip install -r requirements.txt

# No API key needed for the standard-API flow:
PYTHONPATH=src python -m token_dd_agent --coin solana --out out
# -> out/memo-solana.md  and  out/memo-solana.html

# A Solana-ecosystem coin (adds Solana RPC authority checks):
PYTHONPATH=src python -m token_dd_agent --coin jupiter-exchange-solana --out out

# A raw Solana mint address:
PYTHONPATH=src python -m token_dd_agent --mint JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN --out out
```

Open the `.md` file, or the `.html` file in any browser.

### Optional: use an API key (recommended)

The standard CoinGecko endpoints work without a key (free tier,
rate-limited, with automatic retries/backoff). The **Onchain API requires
a key** — without one it returns HTTP 401 and the memo records those
sections as unavailable (see `examples/memo-mint-JUPyiwrY.md`).

```bash
cp .env.example .env   # then fill in COINGECKO_API_KEY
# Pro / Analyst keys: also set COINGECKO_API_BASE=https://pro-api.coingecko.com/api/v3
```

Never commit a real key: `.env` is git-ignored and the repo contains only
`.env.example`.

## What the agent does

1. **Market snapshot** — price, market cap, FDV, 24h volume, 24h/7d/30d
   changes, ATH/ATL and distance from ATH, circulating/total supply.
2. **Price history** — 30d chart collapsed to daily closes; 30d change and
   daily volatility (stdev of daily returns).
3. **Category peers** — top coins in the token's first CoinGecko category,
   side by side (price, market cap, 30d change).
4. **Solana onchain (CoinGecko Onchain API)** — token price/market cap/FDV,
   total pool reserves and the top pools by reserve/volume for Solana
   tokens; top-holder concentration where the endpoint returns it.
5. **Solana RPC authority check** — reads the SPL mint account directly:
   **mint authority and freeze authority still active are explicit HIGH
   risk flags**, plus decimals-adjusted supply.
6. **Risk engine** — rule-based flags for volatility, thin pool liquidity,
   active mint/freeze authority, holder concentration, micro-cap size and
   deep drawdown from ATH. Every flag cites the number that triggered it.
7. **Memo** — Markdown + standalone HTML, with a “Data gaps” section that
   lists every endpoint that failed, verbatim. *Not financial advice.*

## How CoinGecko API is used

CoinGecko data is the core of the product — the agent cannot produce a
memo without it:

| Purpose | Endpoint |
|---|---|
| Coin snapshot (price, mcap, ATH/ATL, supply) | `GET /coins/{id}` |
| 30d price history for volatility | `GET /coins/{id}/market_chart` |
| Category peer comparison | `GET /coins/markets?category=…` |
| Onchain token data (Solana) | `GET /onchain/networks/solana/tokens/{address}` |
| Onchain pool liquidity (Solana) | `GET /onchain/networks/solana/tokens/{address}/pools` |
| Holder concentration (Solana) | `GET /onchain/networks/solana/tokens/{address}/top_holders` |

Both bases are supported via `COINGECKO_API_BASE`
(`https://api.coingecko.com/api/v3` for Demo/free,
`https://pro-api.coingecko.com/api/v3` for Pro/Analyst), with the matching
key header (`x-cg-demo-api-key` / `x-cg-pro-api-key`). Data is attributed
to CoinGecko in every generated memo, per the CoinGecko attribution guide.

## How Solana is used

Solana is used in two meaningful ways:

1. **CoinGecko Onchain API on the `solana` network** — real DEX pool
   reserves, pool volumes and token-level onchain stats for Solana tokens
   (see table above).
2. **Direct Solana JSON-RPC reads** (`getAccountInfo` with `jsonParsed`
   encoding against a public RPC endpoint, configurable via
   `SOLANA_RPC_URL`) — the agent parses the SPL mint account itself to
   check whether the **mint authority** and **freeze authority** are still
   active and to compute the true supply from raw units + decimals. An
   active mint/freeze authority is surfaced as a HIGH risk flag in the
   memo. Example (live run, JUP mint): both authorities `null`, supply
   6,861,485,378.18, decimals 6 — see `examples/memo-mint-JUPyiwrY.md`.

## Project structure

```
src/token_dd_agent/
  client.py    CoinGecko + Solana RPC clients (retries, key handling)
  agent.py     gather -> facts (each fact carries its source endpoint)
  analysis.py  daily closes, volatility, risk-flag rules (pure functions)
  memo.py      Markdown + HTML memo rendering
  cli.py       argument parsing, .env loading, file output
tests/         unit tests with mock/recorded responses (no network)
examples/      memos from real live runs against the free API
```

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
# 10 tests, all offline (mock CoinGecko/RPC clients), covering:
# volatility + daily-close collapsing, authority/concentration flags,
# memo source citations, and explicit data-gap reporting.
```

## Screenshots

Rendered from real live runs (Analyst key, 8 Dec 2026):

- Terminal: the agent run on the JUP mint, memo paths printed, key figures
  and the MEDIUM holder-concentration flag visible.
- Memo (HTML): JUP key figures — onchain price $0.20, market cap
  $671,311,643, total reserve $3,165,382, largest holder 24.78%,
  mint/freeze authority both none.
- Memo detail: top JUP pools by reserve, risk flags, and the Data gaps
  section ("None: every planned endpoint returned data").
- Tests: `python -m unittest discover -s tests -v` — 10 tests, all passing.

The full memos behind these shots are committed under `examples/`
(`memo-mint-JUPyiwrY.md` / `.html`, refreshed from the 8 Dec 2026 live run).

## Known limitations (stated honestly)

- Onchain API sections need an API key (HTTP 401 without one); the memo
  records this instead of guessing.
- Holder concentration depends on the `top_holders` endpoint returning
  usable percentages on your plan; otherwise it is reported unavailable.
- Category peer lookup uses the coin's first listed category; a few
  category slugs are not valid `/coins/markets` category ids and will be
  reported as a data gap.
- Free-tier rate limits can slow runs; the client retries with backoff.

## License

MIT — see `LICENSE`.

*This tool produces research memos from public data. It is not financial advice.*
