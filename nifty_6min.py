
import pandas as pd

# Read 1-minute data
df = pd.read_csv("nifty_1min.csv")

df["Timestamp"] = pd.to_datetime(df["Timestamp"])

df = df.sort_values("Timestamp")
df = df.set_index("Timestamp")

# Convert 1-minute candles to 6-minute candles
ohlc = df.resample(
    "6min",
    origin="start_day",
    offset="15min",
    label="left",
    closed="left"
).agg({
    "Open": "first",
    "High": "max",
    "Low": "min",
    "Close": "last",
    "Volume": "sum"
})

# Remove incomplete candles
ohlc = ohlc.dropna()

# Save CSV
ohlc.to_csv("nifty_6min.csv")

print("6-minute candles created")
print(ohlc.tail())
