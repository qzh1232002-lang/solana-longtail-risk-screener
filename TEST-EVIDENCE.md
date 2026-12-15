# Test evidence

Live run on 2026-12-15 (Asia/Shanghai morning), from the build machine.
Reproduce any time with `python3 test_api.py` (stdlib only, no keys).

## `python3 test_api.py` — ALL CHECKS PASSED

```text
GET https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&category=solana-ecosystem&order=market_cap_desc&per_page=100&page=1&sparkline=false&price_change_percentage=24h,7d,30d
CoinGecko HTTP 200
coins returned: 100
required fields missing: none
SOL price (CoinGecko): 55.46
page-1 coins under $100M mcap: 17
data last_updated: 2026-12-15T02:23:49.000Z
Solana official getHealth: ok
Solana getBalance via https://solana-rpc.publicnode.com (browser Origin): 1 lamports at slot 481640522
Solana getSignaturesForAddress: 3 signatures, latest slot 481640534
ALL CHECKS PASSED
```

(SOL price, slots, and timestamps are live values from that run and will differ
on re-runs. The System Program address `11111111111111111111111111111111` holding
1 lamport is its real on-chain balance.)

## Additional checks performed

- **CoinGecko CORS**: `access-control-allow-origin: *` on the markets endpoint,
  so the browser app can call it directly with no key and no proxy.
- **Solana official RPC browser block (found during testing)**: POST
  `getBalance` to `https://api.mainnet-beta.solana.com` returns HTTP 200 with no
  `Origin` header, but HTTP 403 `Access forbidden` with
  `Origin: http://localhost:8000` (and with `Origin: https://example.com`).
  A browser always sends `Origin`, so the official endpoint cannot be the
  in-browser default. The app therefore defaults to the free public endpoint
  `https://solana-rpc.publicnode.com`, verified HTTP 200 for both `getBalance`
  and `getSignaturesForAddress` **with** a browser `Origin` header; the endpoint
  stays editable in the UI. Two other free endpoints were tried and rejected on
  evidence: `rpc.ankr.com/solana` (403, key required) and `solana.drpc.org`
  (400, not on free plan).
- **JS syntax**: extracted `<script>` passes `node --check`.
- **Risk logic unit check** (synthetic inputs, logic only — not market data):
  an illiquid micro-cap profile (vol/mcap 0.4%, 24h −25%, ATH drawdown −95%)
  scores 95/100 with ILLIQUID / HIGH VOLATILITY / −90%+ from ATH flags; a liquid
  large-cap profile scores 2/100. Sizing caps for $10,000 portfolio, 1% risk,
  25% stop, 5% max allocation, $20K 24h volume: risk $400, allocation $500,
  volume $100 → volume cap binds, as designed.
- **Local serving**: `python3 -m http.server` serves `index.html` with HTTP 200.
- **Screenshot**: not captured — the build machine has no local browser binary
  (no Chromium/Playwright). To capture one: serve the folder, open the page,
  wait for "Loaded … coins from CoinGecko", screenshot. No mock screenshot is
  included, to avoid presenting fabricated UI/data.
