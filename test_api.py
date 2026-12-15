#!/usr/bin/env python3
"""Live smoke test: CoinGecko coins/markets + Solana public RPC. Stdlib only."""
import json
import sys
import urllib.request

CG_URL = (
    "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd"
    "&category=solana-ecosystem&order=market_cap_desc&per_page=100&page=1"
    "&sparkline=false&price_change_percentage=24h,7d,30d"
)
RPC_URL = "https://solana-rpc.publicnode.com"  # app default (browser-OK)
OFFICIAL_RPC_URL = "https://api.mainnet-beta.solana.com"  # 403s browser Origin
SYSTEM_PROGRAM = "11111111111111111111111111111111"
REQUIRED = ["id", "symbol", "name", "current_price", "market_cap", "total_volume",
            "high_24h", "low_24h", "price_change_percentage_24h",
            "price_change_percentage_7d_in_currency", "ath_change_percentage",
            "last_updated"]


def rpc(method, params, url=RPC_URL, origin=None):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                       "params": params}).encode()
    headers = {"Content-Type": "application/json"}
    if origin:
        headers["Origin"] = origin
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    failures = []

    print(f"GET {CG_URL}")
    req = urllib.request.Request(CG_URL, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"CoinGecko HTTP {r.status}")
        coins = json.load(r)
    if not isinstance(coins, list) or not coins:
        failures.append("CoinGecko did not return a non-empty list")
        coins = []
    print(f"coins returned: {len(coins)}")
    if coins:
        missing = [f for f in REQUIRED if f not in coins[0]]
        print(f"required fields missing: {missing or 'none'}")
        if missing:
            failures.append(f"missing fields {missing}")
        sol = next((c for c in coins if c["id"] == "solana"), None)
        print(f"SOL price (CoinGecko): {sol['current_price'] if sol else 'NOT FOUND'}")
        if not sol:
            failures.append("solana row not in page 1")
        longtail = [c for c in coins if c["market_cap"] and c["market_cap"] < 100_000_000]
        print(f"page-1 coins under $100M mcap: {len(longtail)}")
        print(f"data last_updated: {coins[0]['last_updated']}")

    health = rpc("getHealth", [], url=OFFICIAL_RPC_URL)
    print(f"Solana official getHealth: {health.get('result')}")
    if health.get("result") != "ok":
        failures.append("getHealth != ok")

    # Browser path: app default endpoint WITH an Origin header, as a browser sends.
    bal = rpc("getBalance", [SYSTEM_PROGRAM], origin="http://localhost:8000")
    value = bal.get("result", {}).get("value")
    slot = bal.get("result", {}).get("context", {}).get("slot")
    print(f"Solana getBalance via {RPC_URL} (browser Origin): {value} lamports at slot {slot}")
    if value is None:
        failures.append("getBalance returned no value")

    sigs = rpc("getSignaturesForAddress", [SYSTEM_PROGRAM, {"limit": 3}], origin="http://localhost:8000")
    result = sigs.get("result") or []
    print(f"Solana getSignaturesForAddress: {len(result)} signatures"
          + (f", latest slot {result[0]['slot']}" if result else ""))
    if not result:
        failures.append("getSignaturesForAddress returned none")

    if failures:
        print("FAIL:", "; ".join(failures))
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
