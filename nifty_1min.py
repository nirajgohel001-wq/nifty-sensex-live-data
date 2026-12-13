
import yfinance as yf
import pandas as pd

# NIFTY 50 - 1 minute data
ticker = "^NSEI"

df = yf.download(
    ticker,
    period="5d",
    interval="1m",
    progress=False,
    auto_adjust=False
)

if df.empty:
    raise Exception("No NIFTY data received")

# Handle Yahoo Finance column format
if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.get_level_values(0)

df = df.reset_index()

# Standardize columns
df = df.rename(columns={
    "Datetime": "Timestamp",
    "Date": "Timestamp",
    "Open": "Open",
    "High": "High",
    "Low": "Low",
    "Close": "Close",
    "Volume": "Volume"
})

df = df[["Timestamp", "Open", "High", "Low", "Close", "Volume"]]

df["Timestamp"] = pd.to_datetime(df["Timestamp"])
df["Timestamp"] = df["Timestamp"].dt.tz_convert("Asia/Kolkata")

df.to_csv("nifty_1min.csv", index=False)

print("NIFTY 1-minute CSV created")
print(df.tail())

