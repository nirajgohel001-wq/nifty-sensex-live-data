import pandas as pd

def make_signals(input_file, timeframe):
    df = pd.read_csv(input_file)

    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    df = df.sort_values(["Instrument", "Timestamp"])

    outputs = []

    for instrument, group in df.groupby("Instrument"):
        group = group.copy().reset_index(drop=True)

        close_col = "Close"

        group["EMA 9"] = group[close_col].ewm(
            span=9, adjust=False
        ).mean()

        group["Smoothed EMA 9"] = group["EMA 9"].ewm(
            alpha=1/9, adjust=False
        ).mean()

        group["Trend"] = (
            group["EMA 9"] - group["Smoothed EMA 9"]
        ).apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))

        signals = []
        positions = []
        crossovers = []

        previous_trend = 0
        position = "FLAT"

        for trend in group["Trend"]:

            crossover = "NONE"
            signal = "WAIT"

            if trend != 0:
                if previous_trend == -1 and trend == 1:
                    crossover = "BULLISH"
                    signal = "BUY"
                    position = "LONG"

                elif previous_trend == 1 and trend == -1:
                    crossover = "BEARISH"
                    signal = "SELL"
                    position = "SHORT"

                previous_trend = trend

            crossovers.append(crossover)
            signals.append(signal)
            positions.append(position)

        group["Crossover"] = crossovers
        group["Signal"] = signals
        group["Position"] = positions

        group["Date & Time"] = group["Timestamp"]

        group = group.rename(
            columns={"Close": f"{timeframe} Close"}
        )

        outputs.append(group[[
            "Date & Time",
            "Instrument",
            f"{timeframe} Close",
            "EMA 9",
            "Smoothed EMA 9",
            "Crossover",
            "Signal",
            "Position"
        ]])

    result = pd.concat(outputs, ignore_index=True)

    output_file = f"commodity_{timeframe.lower()}_signals.csv"
    result.to_csv(output_file, index=False)

    print(f"{output_file} created successfully")
    print(result.tail())


make_signals("commodity_6min.csv", "6M")
make_signals("commodity_12min.csv", "12M")
