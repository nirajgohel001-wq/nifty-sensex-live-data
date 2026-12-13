
import pandas as pd

# Read 6-minute candles
df = pd.read_csv("nifty_6min.csv")

df["Timestamp"] = pd.to_datetime(df["Timestamp"])
df = df.sort_values("Timestamp")

# EMA 9
df["EMA_9"] = df["Close"].ewm(
    span=9,
    adjust=False
).mean()

# Smoothed EMA 9 (Wilder-style smoothing)
df["Smoothed_EMA_9"] = df["Close"].ewm(
    alpha=1/9,
    adjust=False
).mean()

# Trend signal
df["Signal"] = "WAIT"

df.loc[
    df["EMA_9"] > df["Smoothed_EMA_9"],
    "Signal"
] = "BULLISH"

df.loc[
    df["EMA_9"] < df["Smoothed_EMA_9"],
    "Signal"
] = "BEARISH"

# Save result
df.to_csv("nifty_signals.csv", index=False)

print("EMA 9 and Smoothed EMA 9 created")
print(df.tail())
