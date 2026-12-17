**Demo video (permanent):** https://github.com/qzh1232002-lang/solana-longtail-risk-screener/blob/main/demo.mp4

# Solana Long-Tail Risk Screener

A single-file web app that screens Solana-ecosystem tokens for long-tail risk —
thin liquidity, high volatility, deep drawdown from all-time high — then sizes a
position against your own risk budget and lets you log/export the decision with a
snapshot of the metrics behind it.

**No API key, no backend, no build step, no fabricated data.** If a data source
fails, the app says so and shows nothing rather than sample numbers.

## Run it (setup)

Option A — just open the file:

```sh
open index.html        # macOS; on Linux: xdg-open index.html
```

Option B — serve it (recommended, avoids any `file://` quirks):

```sh
cd longtail-hackathon-20261215
python3 -m http.server 8000
# then visit http://localhost:8000
```

Requirements: a modern browser and internet access. Nothing to install.
Configuration is optional — see `.env.example` (the app itself reads no env vars;
it documents the endpoints and the optional CoinGecko key path if you later add a
proxy/backend).

## What it does

1. **Screener** — loads Solana-ecosystem coins, filters by search, max market cap
   (the long-tail filter, default $100M), minimum 24h volume/market-cap ratio, and
   stablecoin exclusion; sorts by risk, size, liquidity, drawdown, or volume.
2. **Risk flags + score (0–100)** — transparent heuristic, formula shown in the UI:
   liquidity (vol/mcap) up to 35 pts, volatility (|24h %| + 24h high–low range) up
   to 30, ATH drawdown up to 20, small market cap up to 15. Flags include
   `ILLIQUID`, `THIN`, `HIGH VOLATILITY`, `−90%+ from ATH`, `micro-cap`, and
   `7d −30%+ falling knife?`.
3. **Position sizing** — for the selected coin:
   `size = min(portfolio × risk% ÷ stop%, portfolio × maxAlloc%, 0.5% of 24h volume)`.
   The volume cap is the long-tail guardrail: be able to exit without being the market.
   The UI names which constraint binds.
4. **Wallet check** — paste any Solana address (read-only) to see its SOL balance,
   USD value at the live CoinGecko SOL price, current slot, and latest 5 signatures.
5. **Decision log** — log Watch / Pass / Size small / Size normal with a note; each
   entry snapshots price, mcap, volume, vol/mcap, 24h/7d change, ATH drawdown, risk
   score, flags, and suggested size. Stored in `localStorage`; export as JSON or CSV.

## How CoinGecko API is used

- Endpoint (public, no key):
  `GET https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&category=solana-ecosystem&order=market_cap_desc&per_page=100&page={1..3}&sparkline=false&price_change_percentage=24h,7d,30d`
- The `category=solana-ecosystem` parameter scopes the universe to Solana-ecosystem
  assets; the app fetches 1–3 pages (user-selectable, default 2 = 200 coins),
  sequentially with a 1.2 s pause between pages to respect free-tier rate limits.
- Fields used per coin: `id`, `symbol`, `name`, `current_price`, `market_cap`,
  `total_volume`, `high_24h`, `low_24h`, `price_change_percentage_24h`,
  `price_change_percentage_7d_in_currency`, `price_change_percentage_30d_in_currency`,
  `ath_change_percentage`, `last_updated`.
- Derived locally (not from CoinGecko): vol/mcap liquidity ratio, 24h range %,
  risk score/flags, position size. The SOL row (`id=solana`) provides the SOL/USD
  price used to value wallet balances.
- HTTP 429 (rate limit) and other errors are surfaced in the UI; there is no
  fallback dataset. An optional CoinGecko Demo/Pro key can be added later via a
  backend proxy (see `.env.example`) — never ship a key in client-side code.

## How Solana is used

- Public JSON-RPC, default endpoint `https://solana-rpc.publicnode.com` (free, no
  key, allows browser requests). The endpoint is editable in the UI, so any Solana
  RPC provider works. Note: Solana's own `https://api.mainnet-beta.solana.com`
  returns HTTP 403 to requests carrying a browser `Origin` header (verified
  2026-12-15), so it works from servers/scripts but not as this app's in-browser
  default — paste your own provider endpoint if you prefer one.
- `getBalance(address)` → lamports, converted at 1 SOL = 1,000,000,000 lamports,
  plus the context slot.
- `getSignaturesForAddress(address, {limit: 5})` → latest transaction signatures,
  slots, and failure status, as a basic activity check.
- Addresses are validated client-side as base58, 32–44 characters. The app is
  read-only: it never asks for a seed phrase/private key and cannot sign or send
  transactions. Public RPC is rate-limited; the UI says so on error.

## Files

| File | Purpose |
|---|---|
| `index.html` | The entire app (HTML/CSS/JS, no dependencies) |
| `README.md` | This file |
| `.env.example` | Optional configuration reference (no secrets needed) |
| `DEMO.md` | ≤3-minute demo script |
| `test_api.py` | Stdlib-only live API smoke test |
| `TEST-EVIDENCE.md` | Recorded output of a live test run |

## Test

```sh
python3 test_api.py
```

Checks, against the live services: CoinGecko `coins/markets` (HTTP 200, non-empty
list, required fields present, SOL price present); Solana RPC `getBalance` and
`getSignaturesForAddress` on the app's default public endpoint **with a browser
`Origin` header** (proving the in-browser path), plus `getHealth`/`getBalance` on
Solana's official endpoint, for the System Program address
`11111111111111111111111111111111`. Exits non-zero on any failure.

## Attribution

- Market data by [CoinGecko](https://www.coingecko.com) via its public API.
- Chain data via [Solana](https://solana.com) JSON-RPC (default public endpoint by
  [PublicNode](https://publicnode.com); endpoint is user-editable).
- This project is not affiliated with CoinGecko or Solana.

## Disclaimer

Screening heuristic only — not financial advice, not a rating. Long-tail tokens can
be illiquid, manipulated, or go to zero; prices may be delayed. Do your own research.
