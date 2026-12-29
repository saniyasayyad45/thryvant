
import glob
import os
import pandas as pd

# Locate all Olist CSV files
csv_files = sorted(glob.glob("data/raw/archive/*.csv"))

print(f"Total CSV files found: {len(csv_files)}")

# Inspect each dataset without loading the full file
for file_path in csv_files:
    print("\n" + "=" * 70)
    print(f"FILE: {os.path.basename(file_path)}")
    print("=" * 70)

    # Read only two rows to inspect sample data types
    sample = pd.read_csv(file_path, nrows=2)

    print("\nCOLUMN DATA TYPES:")
    print(sample.dtypes)

    print("\nCOLUMN NAMES:")
    print(", ".join(sample.columns))
