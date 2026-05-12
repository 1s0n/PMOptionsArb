# Scrapes the delayed options data from CME Groups website cus im too broke for their api


"""
https://www.cmegroup.com/CmeWS/mvc/quotes/v2/425/CLM6?isProtected&_t=1778236914083
Request was sent out at Fri, 08 May 2026 10:41:55 GMT
Ts is in miliseconds


https://www.cmegroup.com/CmeWS/mvc/atm/strike-prices/190/2026/5/ALL?isProtected&_t=1778237183925
https://www.cmegroup.com/CmeWS/mvc/atm/strike-prices/190/2026/5/ATM?isProtected&_t=1778236914515


RATE LIMITING:
I have not tested it, but it requires some weird trickery with sessions to work, thus the class

rates has not been tested, cus vpns are blocked and i dont want to get ip banned

"""
import json
import time

import requests

# future_quote = "https://www.cmegroup.com/CmeWS/mvc/quotes/v2/425/CLM6?isProtected&_t=1778236914083"
# options_quote = "https://www.cmegroup.com/CmeWS/mvc/atm/strike-prices/190/2026/5/ALL?isProtected&_t=1778236914515"



# These headers seem to bypass scraper protection, might stop working anytime tho
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Referer": "https://www.cmegroup.com/markets/energy/crude-oil/light-sweet-crude.quotes.options.html",
    "X-Requested-With": "XMLHttpRequest"
}


def fetch_options_quote():
    url = "https://www.cmegroup.com/CmeWS/mvc/atm/strike-prices/190/2026/5/ALL"

    params = {
        "isProtected": "",
        "_t": int(time.time() * 1000)
    }

    resp = requests.get(url, headers=headers, params=params)

    if resp.status_code != 200:
        print(resp.status_code)
        print(resp.text)
        print("Failed to fetch options, halting request to prevent bad stuff from happening")
        input("Press enter to continue...")
        return

    return resp.json()


def fetch_cme_futures_quote(contract="CLM6"):
    url = f"https://www.cmegroup.com/CmeWS/mvc/quotes/v2/425/{contract}"

    params = {
        "isProtected": "",
        "_t": int(time.time() * 1000)
    }
    r = requests.get(url, params=params, headers=headers)
    r.raise_for_status()

    try:
        data = r.json()
        quote = data["quotes"][0]['last']
    except (ValueError, TypeError):
        quote = None

    return quote

def filter_range(options_data, min_price, max_price):
    filtered = []

    for item in options_data.get("strikePrices", []):
        try:
            strike = float(item["strikePrice"])
        except (ValueError, TypeError):
            continue

        if min_price <= strike <= max_price:
            filtered.append(item)

    return filtered

if __name__ == "__main__":
    # options = fetch_options_quote()
    # filtered_options = filter_range(options, 60, 120)
    #
    # with open("options.json", "w") as f:
    #     json.dump(filtered_options, f)
    print(fetch_cme_futures_quote())