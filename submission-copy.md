# Superteam Earn Submission Copy — Long Tail (AI Agents track)

Copy-paste into the submission form. Replace the bracketed placeholders.

## Project name
Token Due-Diligence Agent

## Team / contact
- Builder: Ernest Li
- X handle: [@rillvela](https://x.com/rillvela)
- GitHub repo: https://github.com/lcclicheng/token-dd-agent
- Live demo: the repo itself (CLI agent) + example memos in `examples/`; demo video: https://www.youtube.com/watch?v=LOyVxyc3MI0

## One-line description
An agent that produces an auditable due-diligence memo for any token — every figure cited to the CoinGecko endpoint behind it, plus a direct Solana RPC check for mint/freeze authority risk.

## Description
Due diligence on a new token usually means ten browser tabs and a lot of trust-me numbers. The Token Due-Diligence Agent compresses that into one command: give it a CoinGecko coin id or a Solana mint address and it gathers the market snapshot, 30 days of price history (collapsed to daily closes for an honest volatility figure), category peers, CoinGecko Onchain pool liquidity for Solana tokens, and — by reading the SPL mint account over Solana RPC — whether the mint and freeze authorities are still active. A rule-based risk engine turns those facts into explicit flags (thin liquidity, high volatility, active mint/freeze authority, holder concentration, micro-cap size), and the agent writes a Markdown + HTML memo in which every key figure is followed by its source endpoint. If an endpoint fails or data does not exist, the memo's Data gaps section says so verbatim — the agent never fabricates a number. The project includes offline unit tests with mock API responses and example memos generated in real live runs against the free CoinGecko API.

## How CoinGecko API is used
CoinGecko is the data core of the product: `GET /coins/{id}` for the market snapshot (price, market cap, FDV, volume, ATH/ATL, supply), `GET /coins/{id}/market_chart` for 30d history and volatility, `GET /coins/markets?category=…` for category peer comparison, and the Onchain API on the Solana network — `GET /onchain/networks/solana/tokens/{address}`, `…/pools` and `…/top_holders` — for onchain price/FDV, pool reserves and holder concentration. The client supports both the Demo base (`api.coingecko.com`) and the Pro/Analyst base (`pro-api.coingecko.com`) via environment variables, runs keyless on the free tier with retry/backoff, and attributes all data to CoinGecko in every memo.

## How Solana is used
Two ways: (1) CoinGecko's Onchain API is queried specifically on the `solana` network for DEX pool reserves, pool volumes and token stats; (2) the agent reads Solana directly via JSON-RPC `getAccountInfo` (jsonParsed) on the token's mint account, parsing mint authority, freeze authority, decimals and supply itself. An active mint or freeze authority is raised as a HIGH risk flag in the memo — a risk no price API can show. Verified live on the JUP mint: both authorities null, supply 6,861,485,378.18 (decimals 6).

## What was built during the hackathon
The entire project — clients, risk engine, memo renderer, CLI, tests, docs — was written from scratch during the Long Tail build window (from 1 Dec 2026). It is not a reskin of the Builder Kit recipes; it implements the track's "Token due-diligence agent" idea end to end.

## Anything else
Research tool only — every memo carries a "not financial advice" note. MIT licensed.
