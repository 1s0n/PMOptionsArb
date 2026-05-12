import requests
import time

session = requests.Session()

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Referer": "https://www.cmegroup.com/markets/energy/crude-oil/light-sweet-crude.quotes.options.html",
    "X-Requested-With": "XMLHttpRequest"
}

# Step 1: simulate real visit (IMPORTANT)
# session.get("https://www.cmegroup.com/", headers=headers)
# session.get("https://www.cmegroup.com/markets/energy/crude-oil.html", headers=headers)

# Step 2: now call API
url = "https://www.cmegroup.com/CmeWS/mvc/atm/strike-prices/190/2026/5/ALL"

while True:
    params = {
        "isProtected": "",
        "_t": int(time.time() * 1000)
    }

    resp = requests.get(url, headers=headers, params=params)

    if resp.status_code != 200:
        print("FAILED")
        print(resp.text)
        input("Press enter to continue...")

    print(resp.status_code)
    print(resp.text[:500])
    input()
#
# time.sleep(20)
#
# resp = session.get(url, headers=headers, params=params)
#
# print(resp.status_code)
# print(resp.text[:500])
