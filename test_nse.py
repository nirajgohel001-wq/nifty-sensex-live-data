
import requests
import json

s = requests.Session()

s.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.nseindia.com/option-chain"
})

s.get("https://www.nseindia.com/option-chain", timeout=20)

symbol = "NIFTY"

r = s.get(
    "https://www.nseindia.com/api/option-chain-contract-info",
    params={"symbol": symbol},
    timeout=20
)
r.raise_for_status()

expiry = r.json()["expiryDates"][0]
print("Selected Expiry:", expiry)

r = s.get(
    "https://www.nseindia.com/api/option-chain-v3",
    params={
        "type": "Indices",
        "symbol": symbol,
        "expiry": expiry
    },
    timeout=20
)

print("Option Chain Status:", r.status_code)
r.raise_for_status()

data = r.json()

print("TOP KEYS:", list(data.keys()))
print("OPTION CHAIN SAMPLE:")
print(json.dumps(data, indent=2)[:5000])
