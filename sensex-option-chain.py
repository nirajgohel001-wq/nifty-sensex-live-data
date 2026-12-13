import requests
import pandas as pd
from datetime import datetime
from pathlib import Path

URL = "https://api.bseindia.com/BseIndiaAPI/api/DerivOptionChain/w"

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.bseindia.com/",
    "Origin": "https://www.bseindia.com"
}

def main():
    session = requests.Session()
    session.headers.update(HEADERS)

    # BSE SENSEX index code
    params = {
    "scrip_cd": "999920"
    }
    response = session.get(
        URL,
        params=params,
        timeout=30
    )
    response.raise_for_status()

    data = response.json()

    print("Response type:", type(data).__name__)

    if isinstance(data, dict):
        print("Response keys:", list(data.keys()))
    elif isinstance(data, list):
        print("Records:", len(data))

    # Save raw response for schema inspection
    Path("data").mkdir(exist_ok=True)

    import json
    with open("data/sensex_raw.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("Raw BSE response saved.")

if __name__ == "__main__":
    main()
  
