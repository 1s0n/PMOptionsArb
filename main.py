import requests
import re
from test import implied_probability

clob_api = "https://gamma-api.polymarket.com"
gamma_api = "https://gamma-api.polymarket.com"

event_slug = "what-price-will-wti-hit-in-may-2026"

accepted_markets = {140: True, 130: True, 120: True, 115: True, 110: True, 105: True, 100: True, 85: False, 80: False, 70: False, 60: False}

event_request = requests.get(f"{gamma_api}/events/slug/{event_slug}")
event = event_request.json()

market_strike_upper = 140
market_strike_lower = 60

class PolymarketMarket:
    def __init__(self, question, slug, id, value, HIGH_PRICE):
        self.question = None
        self.slug = None
        self.id = None
        self.value = None
        self.HIGH_PRICE = False # Yes if market is predicting to hit from below, No if market is predicting to dip from above


markets = []

for market in event["markets"]:
    question = market["question"]
    slug = market["slug"]
    id = market["id"]

    m = re.search(r"\$(\d[\d,]*(?:\.\d+)?)", question)  # $140, $1,400, $140.50
    value = int(float(m.group(1).replace(",", ""))) if m else None

    if value is None:
        print("WARNING, found question that has no price. ")
        print(question)
        continue

    HIGH_PRICE = "HIGH" in question

    if value in accepted_markets:
        # print(f"Found {value}")
        if accepted_markets[value] == HIGH_PRICE:
            print(f"[INFO] Found market: {value} {'HIGH' if HIGH_PRICE else 'LOW'}")
            mkt = PolymarketMarket(question=question, slug=slug, id=id, value=value, HIGH_PRICE=HIGH_PRICE)
            markets.append(mkt)

print(f"Total markets found: {len(markets)}")