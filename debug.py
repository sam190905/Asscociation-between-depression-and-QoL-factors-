import pandas as pd

df = pd.read_csv("final_data_numeric.csv", low_memory=False)

paq_cols = [c for c in df.columns if "paq" in c.lower()]
print("PAQ columns found:", len(paq_cols))
print(paq_cols)

# show non-null counts and missing %
for c in paq_cols:
    nonnull = df[c].notna().sum()
    pct = 100 * (1 - df[c].isna().mean())
    print(f"{c}: non-null={nonnull}, present%={pct:.2f}%")
