import os
import hashlib
import pandas as pd
import pyreadstat

# ----------------------------------------
# CONFIG
# ----------------------------------------
DATA_DIR = "./data"   # folder where your .xpt files are stored
OUTPUT_FILE = "final_data.csv"

ID_COL = "SEQN"        # NHANES participant ID

# Files you downloaded (confirming names)
FILES = [
    "DEMO_I.xpt",
    "BMX_I.xpt",
    "SLQ_I.xpt",
    "PAQ_I.xpt",
    "DPQ_I.xpt",
    "ALQ_I.xpt",
    "SMQ_I.xpt",
    "DUQ_I.xpt",
    "HSQ_I.xpt",
    "DBQ_I.xpt",
    "INQ_I.xpt",
]

# ----------------------------------------
# STEP 1–2: LOAD XPT FILES
# ----------------------------------------
def load_xpt(path):
    df, meta = pyreadstat.read_xport(path)
    df.columns = df.columns.str.strip()
    return df

dfs = {}   # filename -> dataframe

print("\nLoading XPT files...\n")
for f in FILES:
    full_path = os.path.join(DATA_DIR, f)
    print("Loading:", full_path)
    dfs[f] = load_xpt(full_path)

# ----------------------------------------
# STEP 3: SELECT ONLY QoL VARIABLES
# Using keyword-based filtering (simple but effective)
# ----------------------------------------

# Keywords from the research paper QoL domains
KEYWORDS = [
    "sleep", "slq", "nap",
    "paq", "activity", "exercise", "recreat", "vigorous", "work",
    "bmx", "weight", "bmi",
    "eat", "diet", "appetite", "food",
    "alcohol", "alc",
    "smoke", "cig",
    "drug",
    "health", "hsq",
    "income", "inq",
    "dpq", "depress"  # PHQ depression
]

def select_qol_columns(df):
    cols = []
    for c in df.columns:
        cname = c.lower()
        if any(kw in cname for kw in KEYWORDS):
            cols.append(c)
    return cols

selected_columns = {}

for fname, df in dfs.items():
    if ID_COL not in df.columns:
        continue

    qol_cols = select_qol_columns(df)

    # always keep ID_COL
    selected_columns[fname] = [ID_COL] + qol_cols

print("\nSelected variables per file:\n")
for f, cols in selected_columns.items():
    print(f, "→", len(cols), "columns")

# ----------------------------------------
# STEP 4 & 5: CREATE RELATIONS + SHA HASH (simplified)
# ----------------------------------------

relations = []

for fname, cols in selected_columns.items():
    for c in cols:
        if c != ID_COL:
            text = f"{fname}:{c}"
            sha = hashlib.sha1(text.encode()).hexdigest()

            relations.append({
                "file": fname,
                "column": c,
                "sha1_hash": sha
            })

relations_df = pd.DataFrame(relations)
relations_df.to_csv("relations_sha.csv", index=False)

print("\nSHA relations saved → relations_sha.csv")

# ----------------------------------------
# STEP 6–7: MERGE SELECTED COLUMNS → FINAL DATASET
# ----------------------------------------

print("\nMerging selected columns into FINAL DATA...\n")

# start with DEMO as base
final_df = dfs["DEMO_I.xpt"][["SEQN"]].copy()

for fname, cols in selected_columns.items():
    df = dfs[fname][cols].copy()

    # Add filename prefix to variable names (avoid duplicates)
    rename_map = {col: f"{fname.split('.')[0]}__{col}" for col in cols if col != ID_COL}
    df = df.rename(columns=rename_map)

    final_df = final_df.merge(df, on=ID_COL, how="left")

final_df.to_csv(OUTPUT_FILE, index=False)
print("FINAL DATA SAVED →", OUTPUT_FILE)
print("\nDone.")
