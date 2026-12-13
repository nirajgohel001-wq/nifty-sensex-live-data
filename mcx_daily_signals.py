import pandas as pd

INPUT = "MCX_Futures_Master_2026-12-11.csv"
OUTPUT = "MCX_Daily_Signals.csv"

df = pd.read_csv(INPUT)

df["TradeDate"] = pd.to_datetime(
    df["Date"], format="%d %b %Y", errors="coerce"
)

df = df.sort_values(["Symbol", "TradeDate"])

results = []

for symbol, group in df.groupby("Symbol"):
    group = group.copy()

    group["EMA9"] = group["Close"].ewm(
        span=9, adjust=False, min_periods=9
    ).mean()

    group["EMA21"] = group["Close"].ewm(
        span=21, adjust=False, min_periods=21
    ).mean()

    group["Signal"] = "WAIT"

    valid = group["EMA21"].notna()

    buy = (
        valid
        & (group["EMA9"] > group["EMA21"])
        & (group["Close"] > group["EMA9"])
    )

    sell = (
        valid
        & (group["EMA9"] < group["EMA21"])
        & (group["Close"] < group["EMA9"])
    )

    group.loc[buy, "Signal"] = "BUY"
    group.loc[sell, "Signal"] = "SELL"

    group["Trend"] = "SIDEWAYS"
    group.loc[valid & (group["EMA9"] > group["EMA21"]), "Trend"] = "BULLISH"
    group.loc[valid & (group["EMA9"] < group["EMA21"]), "Trend"] = "BEARISH"

    results.append(group)

final = pd.concat(results, ignore_index=True)

final["Date"] = final["TradeDate"].dt.strftime("%d %b %Y")

columns = [
    "Date", "Symbol", "Expiry Date", "Close",
    "EMA9", "EMA21", "Trend", "Signal",
    "Volume(Lots)", "Open Interest(Lots)"
]

final = final.sort_values(
    ["Symbol", "TradeDate"], ascending=[True, False]
)

final[columns].to_csv(OUTPUT, index=False)

print("MCX Daily Signals Generated Successfully")
print(final[columns].groupby("Symbol").first().to_string())
