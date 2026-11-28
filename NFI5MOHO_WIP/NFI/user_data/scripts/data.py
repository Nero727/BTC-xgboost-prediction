import json
import time
from pathlib import Path

import requests
import ccxt

# Settings
EXCHANGE = "binance"
QUOTE = "USDT"
TOP_N = 100
FILTER_LEVERAGED = True  # remove *UP/*DOWN/*BULL/*BEAR

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "pairs-top100.json"

COINGECKO_URL = "https://api.coingecko.com/api/v3/coins/markets"


def fetch_top_coins(n=TOP_N):
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": min(n, 250),
        "page": 1,
        "sparkline": "false",
        "price_change_percentage": "24h",
    }
    r = requests.get(COINGECKO_URL, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    syms = [(c.get("symbol") or "").upper() for c in data[:n]]
    return syms, data[:n]


def load_binance_markets():
    ex = ccxt.binance({"options": {"defaultType": "spot"}})
    markets = ex.load_markets()
    return markets


def build_usdt_mapping(markets):
    base_to_pair = {}
    for m in markets.values():
        if m.get("spot") and m.get("active") is not False:
            base, quote, symbol = m.get("base"), m.get("quote"), m.get("symbol")
            if base and quote == QUOTE and symbol:
                base_to_pair.setdefault(base.upper(), set()).add(symbol)
    return base_to_pair


def filter_leveraged(pairs):
    blocked = ("UP/", "DOWN/", "BULL/", "BEAR/")
    return [p for p in pairs if not any(k in p for k in blocked)]


def main():
    print("Fetching CoinGecko top coins …")
    cg_syms, cg_raw = fetch_top_coins(TOP_N)
    time.sleep(0.8)

    print("Loading Binance spot markets …")
    markets = load_binance_markets()
    base_to_pair = build_usdt_mapping(markets)

    pairs = []
    for sym in cg_syms:
        if sym in base_to_pair:
            candidates = sorted(base_to_pair[sym])
            pairs.append(candidates[0])
        else:
            found = None
            if sym.endswith("OLD"):
                sym2 = sym.replace("OLD", "")
                if sym2 in base_to_pair:
                    found = sorted(base_to_pair[sym2])[0]
            if found:
                pairs.append(found)

    pairs = list(dict.fromkeys(pairs))
    if FILTER_LEVERAGED:
        pairs = filter_leveraged(pairs)

    OUT_JSON.write_text(
        json.dumps(
            {
                "exchange": EXCHANGE,
                "quote": QUOTE,
                "pairs": pairs,
                "count": len(pairs),
                "source": "coingecko+ccxt",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"✅ Saved {len(pairs)} pairs to {OUT_JSON}")
    if len(pairs) < TOP_N:
        print(f"Note: fewer than {TOP_N} because some coins are missing on Binance spot.")


if __name__ == "__main__":
    main()
