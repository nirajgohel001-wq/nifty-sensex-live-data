
import requests

s = requests.Session()

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/option-chain"
}

s.headers.update(headers)

try:
    r = s.get("https://www.nseindia.com/option-chain", timeout=20)
    print("Website:", r.status_code)

    r = s.get(
        "https://www.nseindia.com/api/option-chain-contract-info?symbol=NIFTY",
        timeout=20
    )

    print("API:", r.status_code)
    print("Response:", r.text[:1000])

    r.raise_for_status()

except Exception as e:
    print("ERROR:", repr(e))
    raise
  
