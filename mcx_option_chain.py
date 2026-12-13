import sys
import mcxlib

COMMODITY = "CRUDEOILM"
EXPIRY = "16DEC2026"

print("Testing MCX Option Chain")
print("Commodity:", COMMODITY)
print("Expiry:", EXPIRY)

try:
    df = mcxlib.get_option_chain(
        commodity=COMMODITY,
        expiry=EXPIRY
    )

    if df is None or df.empty:
        print("ERROR: MCX returned no data for CRUDEOILM.")
        sys.exit(1)

    print("SUCCESS: Data received")
    print("Columns:", list(df.columns))
    print(df.head(10).to_string(index=False))

    df.to_csv(
        "mcx_crudeoilm_option_chain.csv",
        index=False
    )

    print("Saved: mcx_crudeoilm_option_chain.csv")

except Exception as error:
    print("FETCH FAILED:", repr(error))
    sys.exit(1)
