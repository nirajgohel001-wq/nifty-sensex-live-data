import mcxlib
import pandas as pd

print("Fetching MCX CRUDEOILM Option Chain...")

df = mcxlib.get_option_chain(
    commodity="CRUDEOILM",
    expiry="16DEC2026"
)

if df is None or df.empty:
    raise Exception("MCX returned no option chain data")

df.to_csv("mcx_crudeoilm_option_chain.csv", index=False)

print("SUCCESS: MCX Option Chain downloaded")
print(df.head())
