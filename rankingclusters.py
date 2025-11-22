import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.inspection import permutation_importance
import numpy as np

# -----------------------------
# 1. Load dataset
# -----------------------------
df = pd.read_csv("final_data_numeric.csv")

# -----------------------------
# 2. Identify DPQ (PHQ-9) variables
# -----------------------------
dpq_cols = [c for c in df.columns if c.lower().startswith("dpq")]

if not dpq_cols:
    raise ValueError("No DPQ/PHQ columns found in the dataset. Cannot compute depression label.")

print("DPQ columns:", dpq_cols)

# -----------------------------
# 3. Compute PHQ sum (PHQ-9)
# -----------------------------
df[dpq_cols] = df[dpq_cols].apply(pd.to_numeric, errors="coerce")

df["PHQ_SUM"] = df[dpq_cols].sum(axis=1, skipna=True)

# -----------------------------
# 4. Create DEPRESSED label
# PHQ >= 10 → moderate depression
# -----------------------------
df["DEPRESSED"] = df["PHQ_SUM"].apply(lambda x: 1 if x >= 10 else 0)

print("\nDepression counts:")
print(df["DEPRESSED"].value_counts())

# -----------------------------
# 5. Prepare features (X) and label (y)
# -----------------------------
features = [c for c in df.columns if c not in ["SEQN", "PHQ_SUM", "DEPRESSED"]]

X = df[features].fillna(df[features].mean())
y = df["DEPRESSED"]

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, stratify=y, test_size=0.3, random_state=42
)

# -----------------------------
# 6. RandomForest (importance)
# -----------------------------
rf = RandomForestClassifier(n_estimators=300, random_state=42)
rf.fit(X_train, y_train)

# -----------------------------
# 7. Permutation Importance
# -----------------------------
perm = permutation_importance(
    rf, X_test, y_test, n_repeats=20, random_state=42
)

imp_df = pd.DataFrame({
    "feature": features,
    "importance": perm.importances_mean
}).sort_values("importance", ascending=False)

# -----------------------------
# 8. Save results
# -----------------------------
imp_df.to_csv("permutation_importance.csv", index=False)

print("\nTop 20 important factors:")
print(imp_df.head(20))
