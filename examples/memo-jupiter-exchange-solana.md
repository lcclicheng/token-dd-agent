# Due-Diligence Memo — Jupiter (JUP)

- Subject: `jupiter-exchange-solana` (coin)
- Generated: 2026-12-06 03:34 UTC
- Data attribution: CoinGecko API (https://www.coingecko.com/en/api) and Solana public RPC

## Key figures (each with its source)

| Metric | Value | Source endpoint |
|---|---|---|
| Current price (USD) | $0.19 | `GET /coins/jupiter-exchange-solana` |
| Market cap (USD) | $644,077,866 | `GET /coins/jupiter-exchange-solana` |
| Fully diluted valuation (USD) | $1,331,376,729 | `GET /coins/jupiter-exchange-solana` |
| 24h total volume (USD) | $55,676,165 | `GET /coins/jupiter-exchange-solana` |
| 24h price change | +1.48% | `GET /coins/jupiter-exchange-solana` |
| 7d price change | -17.95% | `GET /coins/jupiter-exchange-solana` |
| 30d price change | -21.35% | `GET /coins/jupiter-exchange-solana` |
| All-time high (USD) | $2.00 | `GET /coins/jupiter-exchange-solana` |
| All-time low (USD) | $0.14 | `GET /coins/jupiter-exchange-solana` |
| Circulating supply | 3,319,369,204 | `GET /coins/jupiter-exchange-solana` |
| Total supply | 6,861,485,465 | `GET /coins/jupiter-exchange-solana` |
| 30d price change (from chart) | -20.37% | `GET /coins/jupiter-exchange-solana/market_chart?days=30` |
| 30d daily volatility (stdev of daily returns) | 5.77% | `GET /coins/jupiter-exchange-solana/market_chart?days=30` |
| Distance from ATH | -90.30% | `GET /coins/jupiter-exchange-solana (computed)` |
| Mint authority (Solana RPC) | none (revoked/null) | `Solana RPC getAccountInfo(JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN)` |
| Freeze authority (Solana RPC) | none (revoked/null) | `Solana RPC getAccountInfo(JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN)` |
| Token supply (from mint, decimals-adjusted) | 6,861,485,378.18 | `Solana RPC getAccountInfo(JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN)` |
| Decimals | 6 | `Solana RPC getAccountInfo(JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN)` |

## Category peers

Peer comparison unavailable (no category data returned).

## Solana onchain pools (CoinGecko Onchain API)

No Solana pool data available for this subject (not a Solana token, or the endpoint failed — see Data gaps).

## Risk flags

- **HIGH** (volatility): 30d daily volatility is 5.77% (>5%/day).
- **INFO** (ath_distance): Price is 90.3% below its all-time high.

Authority check source: `Solana RPC getAccountInfo(JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN)` — mint authority: none; freeze authority: none.

## Data gaps

- Category peers unavailable: https://api.coingecko.com/api/v3/coins/markets: HTTP 404: {"status":404,"error":"Not Found"}
- Onchain token data unavailable: https://api.coingecko.com/api/v3/onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN: HTTP 401: {"status":{"timestamp":"2026-12-06T03:34:19.807Z","error_code":401,"error_message":"Requests without API key are not allowed for this endpoint. Sign up for an API plan at: https://www.coingecko.com/en/api/pricing."}}
- Onchain pool data unavailable: https://api.coingecko.com/api/v3/onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/pools: HTTP 401: {"status":{"timestamp":"2026-12-06T03:34:20.444Z","error_code":401,"error_message":"Requests without API key are not allowed for this endpoint. Sign up for an API plan at: https://www.coingecko.com/en/api/pricing."}}
- Holder concentration unavailable: https://api.coingecko.com/api/v3/onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/top_holders: HTTP 401: {"status":{"timestamp":"2026-12-06T03:34:20.961Z","error_code":401,"error_message":"Requests without API key are not allowed for this endpoint. Sign up for an API plan at: https://www.coingecko.com/en/api/pricing."}}

---

This memo is generated automatically from public API data for research purposes only. It is **not financial advice**. Verify every figure against the cited source before acting.
