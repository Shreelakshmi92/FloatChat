import os
import sys
import time
import pandas as pd
from argopy import DataFetcher
from modules.preprocessing import clean_argo_data

# Create data directory
os.makedirs("data", exist_ok=True)

# Curated ocean boxes with representative spatial and temporal coverage
OCEAN_BOXES = {
    "Indian Ocean": [68, 85, 8, 22, 0, 1200, "2024-02-01", "2024-03-01"],
    "North Atlantic": [-45, -30, 25, 38, 0, 1200, "2024-02-01", "2024-03-01"],
    "South Atlantic": [-25, -10, -32, -18, 0, 1200, "2024-02-01", "2024-03-01"],
    "North Pacific": [-160, -140, 22, 35, 0, 1200, "2024-02-01", "2024-03-01"],
    "South Pacific": [-135, -115, -30, -18, 0, 1200, "2024-02-01", "2024-03-01"],
    "Southern Ocean": [-25, 5, -62, -50, 0, 1200, "2024-02-01", "2024-03-01"],
    "Arctic Ocean": [5, 25, 72, 78, 0, 1200, "2024-02-01", "2024-03-01"]
}

all_dfs = []

print("Starting Multi-Ocean Data Pipeline...", flush=True)

for ocean_name, box in OCEAN_BOXES.items():
    print(f"Fetching {ocean_name} (box: {box})...", flush=True)
    t0 = time.time()
    try:
        ds = DataFetcher(src="erddap").region(box).to_xarray()
        raw_df = clean_argo_data(ds)
        raw_df["OCEAN"] = ocean_name
        elapsed = time.time() - t0
        print(f"-> {ocean_name}: retrieved & cleaned {len(raw_df)} points in {elapsed:.2f}s", flush=True)
        all_dfs.append(raw_df)
    except Exception as e:
        print(f"-> {ocean_name} error: {e}", flush=True)

if all_dfs:
    combined_df = pd.concat(all_dfs, ignore_index=True)
    combined_df.to_csv("data/argo_multi_ocean.csv", index=False)
    print(f"\nSuccessfully saved data/argo_multi_ocean.csv with {len(combined_df)} total observations across {combined_df['OCEAN'].nunique()} oceans!", flush=True)
else:
    print("No data collected.", flush=True)
