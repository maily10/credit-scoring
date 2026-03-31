import pandas as pd
import pickle

# Load CSV columns
df = pd.read_csv('process/results/final_train.csv', nrows=1)
csv_cols = set(df.columns)

# Load pkl columns
with open('process/results/rules/final_feature_cols.pkl', 'rb') as f:
    pkl_cols = pickle.load(f)

print("=== Columns in CSV ===")
print(f"Total: {len(csv_cols)}")
print(sorted(csv_cols)[:30])

print("\n=== Columns in PKL ===")
print(f"Total: {len(pkl_cols)}")
print(pkl_cols)

print("\n=== Missing from CSV ===")
missing = [c for c in pkl_cols if c not in csv_cols]
print(missing)
