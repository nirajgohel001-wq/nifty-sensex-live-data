
import csv
import requests
from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/option-chain"
}

SYMBOLS = ["NIFTY", "BANKNIFTY"]

def fetch_option_chain(symbol):
    session = requests.Session()
    session.headers.update(HEADERS)

    # NSE session/cookies
    session.get("https://www.nseindia.com", timeout=20)

    url = (
        "https://www.nseindia.com/api/"
        f"option-chain-indices?symbol={symbol}"
    )

    response = session.get(url, timeout=20)
    response.raise_for_status()
    data = response.json()

    records = data.get("records", {})
    rows = records.get("data", [])
    expiries = records.get("expiryDates", [])

    if not rows or not expiries:
        raise ValueError("Option chain data is empty")

    expiry = expiries[0]
    timestamp = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")
    output = []

    for item in rows:
        if item.get("expiryDate") != expiry:
            continue

        ce = item.get("CE", {})
        pe = item.get("PE", {})

        output.append({
            "Timestamp": timestamp,
            "Symbol": symbol,
            "Expiry": expiry,
            "Spot": records.get("underlyingValue", ""),
            "Strike": item.get("strikePrice", ""),
            "CE_OI": ce.get("openInterest", 0),
            "CE_OI_Change": ce.get("changeinOpenInterest", 0),
            "CE_Volume": ce.get("totalTradedVolume", 0),
            "CE_LTP": ce.get("lastPrice", 0),
            "CE_Change": ce.get("change", 0),
            "PE_OI": pe.get("openInterest", 0),
            "PE_OI_Change": pe.get("changeinOpenInterest", 0),
            "PE_Volume": pe.get("totalTradedVolume", 0),
            "PE_LTP": pe.get("lastPrice", 0),
            "PE_Change": pe.get("change", 0)
        })

    filename = f"{symbol.lower()}_option_chain.csv"
    fields = list(output[0].keys())

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)

    print(f"{symbol}: {len(output)} strikes saved to {filename}")

if __name__ == "__main__":
    success_count = 0

    for symbol in SYMBOLS:
        try:
            fetch_option_chain(symbol)
            success_count += 1

        except Exception as error:
            print(f"{symbol} ERROR: {error}")
            raise

    if success_count != len(SYMBOLS):
        raise RuntimeError("Some option chain files were not created")

    print("ALL OPTION CHAIN FILES CREATED SUCCESSFULLY")
