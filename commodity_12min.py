
import pandas as pd

df = pd.read_csv("commodity_1min.csv")

df["Timestamp"] = pd.to_datetime(df["Timestamp"])
df = df.sort_values(["Instrument", "Timestamp"])

results = []

for instrument, group in df.groupby("Instrument"):

    group = group.set_index("Timestamp")

    candles = group.resample(
        "12min",
        origin="start_day",
        label="left",
        closed="left"
    ).agg({
        "Open": "first",
        "High": "max",
        "Low": "min",
        "Close": "last",
        "Volume": "sum"
    })

    candles = candles.dropna(subset=["Close"])

    candles["Instrument"] = instrument

    results.append(candles.reset_index())

final = pd.concat(results, ignore_index=True)

final.to_csv("commodity_12min.csv", index=False)

print("12-minute candles created successfully")
print(final.tail())
