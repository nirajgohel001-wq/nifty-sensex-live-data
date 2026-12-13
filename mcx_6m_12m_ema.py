
import pandas as pd
import numpy as np
from pathlib import Path

INPUT = "COPPER26JUNFUT.csv"

def build_timeframe(df, minutes):
    df = df.copy()
    df["datetime"] = pd.to_datetime(df["datetime"])
    df = df.sort_values("datetime").drop_duplicates("datetime")
    df = df.set_index("datetime")

    rule = f"{minutes}min"

    bars = df.resample(
        rule,
        origin="start_day",
        offset="9h",
        label="left",
        closed="left"
    ).agg({
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "volume": "sum",
        "oi": "last",
        "symbol": "last"
    })

    counts = df["close"].resample(
        rule,
        origin="start_day",
        offset="9h",
        label="left",
        closed="left"
    ).count()

    bars["minutes_in_bar"] = counts
    bars = bars[bars["minutes_in_bar"] == minutes].copy()

    bars["EMA9"] = bars["close"].ewm(
        span=9, adjust=False, min_periods=9
    ).mean()

    bars["Smoothed EMA9"] = bars["EMA9"].rolling(
        window=9, min_periods=9
    ).mean()

    diff = bars["EMA9"] - bars["Smoothed EMA9"]
    previous = diff.shift(1)

    bars["Crossover"] = "NONE"
    bars.loc[(diff > 0) & (previous <= 0), "Crossover"] = "BULLISH"
    bars.loc[(diff < 0) & (previous >= 0), "Crossover"] = "BEARISH"

    bars["Signal"] = np.where(
        diff.isna(), "WAIT",
        np.where(diff > 0, "BUY",
        np.where(diff < 0, "SELL", "WAIT"))
    )

    bars["Position"] = bars["Signal"].map({
        "BUY": "LONG",
        "SELL": "SHORT",
        "WAIT": "FLAT"
    })

    bars = bars.reset_index()
    bars = bars.rename(columns={"datetime": "Date & Time"})

    return bars

def main():
    if not Path(INPUT).exists():
        raise FileNotFoundError(f"Input file missing: {INPUT}")

    df = pd.read_csv(INPUT)

    required = [
        "datetime", "open", "high", "low",
        "close", "volume", "oi", "symbol"
    ]

    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    for col in ["open", "high", "low", "close", "volume", "oi"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["datetime", "open", "high", "low", "close"])

    for minutes in [6, 12]:
        result = build_timeframe(df, minutes)
        output = f"MCX_{minutes}M_EMA.csv"
        result.to_csv(output, index=False)
        print(f"{output}: {len(result)} candles created")

if __name__ == "__main__":
    main()
  
