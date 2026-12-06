# Live smoke-test log (real runs, no API key, free tier)

Date: 2026-12-06 (UTC), run from the project directory with
`PYTHONPATH=src python -m token_dd_agent ...`

## Run 1 — `--coin solana` → SUCCESS
- Wrote `examples/memo-solana.md` / `.html`
- Real figures returned: price $59.49, market cap $35,280,271,980,
  ATH $293.31, distance from ATH −79.72%, category peers
  (Smart Contract Platform) all populated. Data gaps: none.
- Bug found & fixed during this run: CoinGecko returns intraday points
  for a 30d chart, so volatility was first computed on intraday returns
  (0.92%). Fixed by collapsing to daily closes (`analysis.daily_closes`);
  corrected live value: **4.58%/day**, which correctly triggers a MEDIUM
  volatility flag. A regression test covers the collapsing.

## Run 2 — `--mint JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN` → PARTIAL (by design)
- Solana RPC **succeeded live**: mint authority = none, freeze authority
  = none, supply 6,861,485,378.18, decimals 6.
- CoinGecko **Onchain API returned HTTP 401** for token / pools /
  top_holders: "Requests without API key are not allowed for this
  endpoint." All three failures are recorded verbatim in the memo's
  Data gaps section; no values were invented.
- Conclusion: onchain sections require the hackathon Analyst key
  (claim by 12 Dec 23:59 UTC). Standard-API sections work keyless.

## Run 3 — `--coin jupiter-exchange-solana` → SUCCESS with recorded gaps
- Wrote `examples/memo-jupiter-exchange-solana.md` / `.html`
- Real figures: price $0.19, 30d daily volatility 5.77% → HIGH flag;
  Solana RPC authority check via the coin's Solana mint: both null.
- Recorded gaps: category peers HTTP 404 (that category slug is not a
  valid /coins/markets category id) + the same Onchain 401s as Run 2.

## Environment notes
- Solana public RPC (`api.mainnet-beta.solana.com`) is slow from this
  network (health check 4–6s; one earlier getAccountInfo attempt timed
  out at 30s). The client retries with backoff; `SOLANA_RPC_URL` can
  point to any faster RPC.
- Unit tests: 9/9 pass, fully offline (mock clients), ~0.002s.
