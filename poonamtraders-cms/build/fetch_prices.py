# -*- coding: utf-8 -*-
"""Fetches LME reference prices once a day and saves them to content/market.json.

Uses metals-api.com. Put your key in the repo secret METALS_API_KEY.
Prices are converted to Rs per kg. These are exchange prices for context,
not Poonam Traders' buying rates (those stay in content/rates.json).
If the key is missing or the call fails, the old file is left as it is.
"""
import os, json, sys, datetime, urllib.request, urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "content", "market.json")

METALS = [("LME-XCU", "Copper"), ("LME-ALU", "Aluminium"), ("LME-LEAD", "Lead"), ("LME-ZNC", "Zinc"), ("LME-NI", "Nickel")]


def main():
    key = os.environ.get("METALS_API_KEY", "").strip()
    if not key:
        print("METALS_API_KEY not set, keeping existing market.json")
        return 0
    symbols = ",".join([s for s, _ in METALS] + ["INR"])
    url = "https://metals-api.com/api/latest?" + urllib.parse.urlencode({"access_key": key, "base": "USD", "symbols": symbols, "unit": "ton"})
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            data = json.load(r)
    except Exception as e:
        print("Price fetch failed:", e)
        return 0
    if not data.get("success", True) or "rates" not in data:
        print("API error:", data.get("error"))
        return 0
    rates = data["rates"]
    inr = rates.get("INR")
    if not inr:
        print("No INR rate in response")
        return 0
    prices = []
    for sym, label in METALS:
        usd_per_ton = rates.get("USD" + sym)
        if usd_per_ton is None and rates.get(sym):
            usd_per_ton = 1 / rates[sym]
        if not usd_per_ton:
            continue
        prices.append({"metal": label, "symbol": sym, "usd_per_ton": round(usd_per_ton, 2), "inr_per_kg": round(usd_per_ton * inr / 1000, 1)})
    if not prices:
        print("No metal prices in response")
        return 0
    try:
        old = json.load(open(OUT, encoding="utf-8"))
    except Exception:
        old = {}
    old.update({"updated": datetime.datetime.utcnow().strftime("%d %b %Y"), "usd_inr": round(inr, 2), "prices": prices})
    old.setdefault("enabled", True)
    old.setdefault("note", "LME exchange reference prices, not our buying rates.")
    json.dump(old, open(OUT, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print("Saved", len(prices), "prices")
    return 0


if __name__ == "__main__":
    sys.exit(main())
