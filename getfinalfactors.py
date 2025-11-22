import pandas as pd

# -----------------------------
# Load files
# -----------------------------
importance_file = "permutation_importance.csv"
cluster_file = "variable_cluster_assignments.csv"

imp = pd.read_csv(importance_file)
clust = pd.read_csv(cluster_file)

# -----------------------------
# Clean importance file (skip DPQ = PHQ depression questions)
# -----------------------------
imp["feature"] = imp["feature"].astype(str)
imp = imp[~imp["feature"].str.startswith("DPQ")]    # remove depression items
imp = imp.sort_values("importance", ascending=False)

# -----------------------------
# Keep top 20 features
# -----------------------------
top = imp.head(20)
top_features = top["feature"].tolist()

# -----------------------------
# Factor Mapping Rules
# -----------------------------
def determine_factor(varname):
    v = varname.lower()

    if v.startswith("slq") or "slq" in v:
        return "Sleep Problems"
    if v.startswith("paq") or "paq" in v:
        return "Lack of Physical Activity"
    if v.startswith("dbq") or "dbq" in v:
        return "Appetite / Diet Problems"
    if v.startswith("bmx") or "bmx" in v or "bmi" in v:
        return "Weight / BMI Issues"
    if v.startswith("hsq") or "hsq" in v:
        return "General Health Problems"

    return "Other / Not a QoL factor"

# -----------------------------
# Assign each top variable to a factor
# -----------------------------
factor_map = {}

for var in top_features:
    factor = determine_factor(var)
    if factor not in factor_map:
        factor_map[factor] = []
    factor_map[factor].append(var)

# -----------------------------
# Print Final Factors Only
# -----------------------------
print("\n============================")
print(" FINAL QoL FACTORS (Your Data)")
print("============================\n")

final_factors = []

for factor, vars_in_factor in factor_map.items():
    if factor != "Other / Not a QoL factor":
        final_factors.append(factor)

# unique + sorted
final_factors = list(sorted(set(final_factors)))

for f in final_factors:
    print("✔", f)

print("\n============================")
print(" Done.")
print("============================")
