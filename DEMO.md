# Demo script (≤ 3 minutes)

Setup before recording: `python3 -m http.server 8000` in this folder, open
`http://localhost:8000`, let the initial CoinGecko load finish. Read all numbers
from the screen — they are live, so do not memorise values.

**0:00–0:25 — Problem.** "Long-tail Solana tokens don't usually kill you with a bad
thesis — they kill you with no exit liquidity, 30% daily swings, and being 95% below
ATH. This screener flags exactly those three risks, live, with no API key."
Point at the status line: N coins loaded from CoinGecko, data timestamp, SOL price.

**0:25–1:10 — Screener.** Show the default view (max mcap $100M, stablecoins
excluded, sorted by risk). Toggle max mcap to "No cap" and back to show the
long-tail filter. Raise min vol/mcap to 3% to cut illiquid names. Point at the
flags column and the risk-score formula under the table: "Every point is explained —
liquidity, volatility, drawdown, size. No black box."

**1:10–1:50 — Position sizing.** Click a thin-liquidity coin. Set portfolio,
risk %, stop %, max allocation. Show the suggested size and which constraint binds —
ideally the 0.5%-of-24h-volume cap: "Risk budget says I could buy more, but I
couldn't exit, so volume caps the size. That's the whole point."

**1:50–2:25 — Solana wallet check.** Paste a public address (the System Program
address `11111111111111111111111111111111` works, or your own public address).
Show SOL balance, USD value priced from the same CoinGecko data, slot, and latest
signatures via Solana public RPC `getBalance` + `getSignaturesForAddress`.
"Read-only — it never touches keys."

**2:25–3:00 — Decision log + close.** Log a decision (e.g. Pass, note "liquidity
too thin to exit"), show the snapshot row, export JSON/CSV. Close: "One HTML file,
CoinGecko for markets, Solana RPC for chain state, decisions you can audit later.
Not financial advice — a risk screen."
