
import csv
import json
import urllib.request
import urllib.parse
from datetime import datetime, timezone

SYMBOLS = {
    "NIFTY": "^NSEI",
    "SENSEX": "^BSESN"
}

def fetch_data(name, symbol):
    url = (
        "https://query1.finance.yahoo.com/v8/finance/chart/"
        + urllib.parse.quote(symbol)
        + "?range=1d&interval=1m"
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.loads(response.read().decode())

    result = data["chart"]["result"][0]
    timestamps = result.get("timestamp", [])
    quotes = result["indicators"]["quote"][0]

    filename = name.lower() + ".csv"

    with open(filename, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "Timestamp", "Open", "High", "Low", "Close", "Volume"
        ])

        for i, ts in enumerate(timestamps):
            values = [
                quotes[key][i]
                for key in ["open", "high", "low", "close", "volume"]
            ]

            if values[3] is not None:
                writer.writerow([
                    datetime.fromtimestamp(
                        ts, timezone.utc
                    ).isoformat(),
                    *values
                ])

    print(name, "data saved:", filename)

for name, symbol in SYMBOLS.items():
    try:
        fetch_data(name, symbol)
    except Exception as error:
        print(name, "ERROR:", error)
      
