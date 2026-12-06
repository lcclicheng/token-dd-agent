# Demo Video Script — Token Due-Diligence Agent (≤ 3 minutes)

Record screen + voiceover (or captions). Total target: **2:40–2:55**.
Show the terminal and the generated HTML memo only — no slides.

## Scene 1 — The problem (0:00–0:25)
- **Screen:** A token page on a DEX / CoinGecko, cursor circling price and liquidity numbers.
- **VO:** "Every week, thousands of new tokens launch on Solana. The hard part isn't finding them — it's knowing in five minutes whether one deserves a second look. Price alone tells you almost nothing: who can still mint new supply? Can your account be frozen? How thin is the liquidity, really?"
- **VO:** "So I built an agent that does that first-pass due diligence for you — and cites every number it uses."

## Scene 2 — Run it on SOL (0:25–1:05)
- **Screen:** Terminal. Type live:
  `PYTHONPATH=src python -m token_dd_agent --coin solana --out out`
- **VO:** "Give it a CoinGecko coin id. No API key needed for this flow. It pulls the market snapshot and thirty days of price history from CoinGecko…"
- **Screen:** Open `out/memo-solana.html` in the browser; scroll the Key figures table.
- **VO:** "…and writes a memo where every figure is followed by the exact endpoint it came from. Price, market cap, distance from the all-time high — all traceable. Here it even flags Solana itself: thirty-day daily volatility of about four and a half percent."

## Scene 3 — The Solana authority check (1:05–1:55)
- **Screen:** Terminal. Type live:
  `PYTHONPATH=src python -m token_dd_agent --mint JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN --out out`
- **VO:** "Now the part a price chart can never tell you. Give it a raw Solana mint address and the agent reads the mint account directly over Solana RPC."
- **Screen:** Open the mint memo; highlight the authority rows and Risk flags section.
- **VO:** "For Jupiter's JUP: mint authority — none. Freeze authority — none. Supply computed from the mint itself. If either authority were still active, the memo raises a HIGH risk flag, because new supply could be minted, or your tokens frozen, at any time."

## Scene 4 — Honesty about gaps (1:55–2:25)
- **Screen:** Scroll to the memo's "Data gaps" section.
- **VO:** "And when data isn't available, the agent says so — out loud. On the free tier, CoinGecko's Onchain API needs a key, so those sections are recorded as unavailable, with the real error. With an Analyst key they fill in: pool reserves, top pools, holder concentration. The agent never invents a number to fill a gap."

## Scene 5 — Close (2:25–2:55)
- **Screen:** README on GitHub; the "How CoinGecko API is used" and "How Solana is used" sections.
- **VO:** "Token Due-Diligence Agent: CoinGecko data at the core, Solana RPC for the onchain truth, and a memo you can audit line by line. Code, tests and live example memos are in the repo. It's a research tool, not financial advice — thanks for watching."

## Recording checklist
- [ ] Terminal font large; fresh shell; repo cloned per README Quick start
- [ ] Pre-run both commands once so any rate-limit retry doesn't eat recording time (then re-run live on camera)
- [ ] If you have the Analyst key by recording time, put it in `.env` (never show `.env` on screen) and re-record Scene 3/4 with the onchain sections filled in
- [ ] Export ≤ 3:00, upload unlisted/public to YouTube or Loom
