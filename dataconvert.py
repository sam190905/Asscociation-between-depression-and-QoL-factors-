import pandas as pd

df = pd.read_csv("final_data.csv", low_memory=False)

# Drop columns with >=70% missing
threshold = 0.7
df_clean = df.loc[:, df.isna().mean() < threshold]
df_clean.to_csv("final_data_clean.csv", index=False)

# Convert everything to numeric (non-numeric → NaN)
df_numeric = df_clean.apply(pd.to_numeric, errors="coerce")
df_numeric.to_csv("final_data_numeric.csv", index=False)

print("Created final_data_clean.csv and final_data_numeric.csv")
print("Shape:", df_numeric.shape)
