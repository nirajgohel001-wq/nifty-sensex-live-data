
import csv
import requests
from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/option-chain"
}

SYMBOLS = ["NIFTY", "BANKNIFTY"]

def fetch_option_chain(symbol):
    session = requests.Session()
    session.headers.update(HEADERS)

    session.get("https://www.nseindia.com/option-chain", timeout=20)

    info_url = "https://www.nseindia.com/api/option-chain-contract-info"
    info = session.get(
        info_url, params={"symbol": symbol}, timeout=20
    )
    info.raise_for_status()

    expiries = info.json().get("expiryDates", [])
    if not expiries:
        raise ValueError(f"No expiry dates for {symbol}")

    expiry = expiries[0]

    chain_url = "https://www.nseindia.com/api/option-chain-v3"
    response = session.get(
        chain_url,
        params={
            "type": "Indices",
            "symbol": symbol,
            "expiry": expiry
        },
        timeout=20
    )
    response.raise_for_status()

    data = response.json()
    records = data.get("records", {})
    rows = records.get("data", [])

    if not rows:
        raise ValueError(f"No option chain rows for {symbol}")

    timestamp = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")
    output = []

    for item in rows:
        ce = item.get("CE") or {}
        pe = item.get("PE") or {}

        output.append({
            "Timestamp": timestamp,
            "Symbol": symbol,
            "Expiry": expiry,
            "Spot": records.get("underlyingValue", ""),
            "Strike": item.get("strikePrice", ""),
            "CE_OI": ce.get("openInterest", 0),
            "CE_OI_Change": ce.get("changeinOpenInterest", 0),
            "CE_Volume": ce.get("totalTradedVolume", 0),
            "CE_IV": ce.get("impliedVolatility", 0),
            "CE_LTP": ce.get("lastPrice", 0),
            "PE_OI": pe.get("openInterest", 0),
            "PE_OI_Change": pe.get("changeinOpenInterest", 0),
            "PE_Volume": pe.get("totalTradedVolume", 0),
            "PE_IV": pe.get("impliedVolatility", 0),
            "PE_LTP": pe.get("lastPrice", 0)
        })

    filename = f"{symbol.lower()}_option_chain.csv"

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=output[0].keys())
        writer.writeheader()
        writer.writerows(output)

    print(f"{symbol}: {len(output)} strikes saved to {filename}")

if __name__ == "__main__":
    for symbol in SYMBOLS:
        fetch_option_chain(symbol)

    print("ALL OPTION CHAIN FILES CREATED")
                                
