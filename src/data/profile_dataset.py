
import glob
import os
import pandas as pd

# Inspect each CSV for row counts and missing values.
for file_path in sorted(glob.glob("data/raw/archive/*.csv")):
    filename = os.path.basename(file_path)

    # Read the CSV in chunks to avoid loading large files all at once.
    total_rows = 0
    missing_values = None

    for chunk in pd.read_csv(file_path, chunksize=20000):
        total_rows += len(chunk)

        chunk_missing = chunk.isna().sum()

        if missing_values is None:
            missing_values = chunk_missing
        else:
            missing_values += chunk_missing

    print("\n" + "=" * 60)
    print(f"FILE: {filename}")
    print(f"TOTAL ROWS: {total_rows:,}")
    print("\nMISSING VALUES:")
    print(missing_values[missing_values > 0].to_string()
          if (missing_values > 0).any() else "No missing values")
