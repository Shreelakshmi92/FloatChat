from modules.argo_data import (
    OCEAN_METADATA,
    get_argo_data,
    get_all_oceans_data,
    get_ocean_comparison_summary
)

print("1. Testing Ocean Metadata...")
for name, meta in OCEAN_METADATA.items():
    print(f"  {meta['icon']} {name}: {meta['typical_sst']} | {meta['typical_salinity']}")

print("\n2. Testing Multi-Ocean Data Retrieval...")
df_indian = get_argo_data("Indian Ocean", depth_range=(0, 500))
print(f"  Indian Ocean (0-500m): {len(df_indian)} observations")

df_atlantic = get_argo_data("North Atlantic", depth_range=(0, 1000))
print(f"  North Atlantic (0-1000m): {len(df_atlantic)} observations")

print("\n3. Testing 'Between to Between' Depth Slicing...")
df_between = get_argo_data("North Atlantic", depth_range=(200, 600))
print(f"  North Atlantic between 200m and 600m: {len(df_between)} observations")
assert df_between["PRES"].min() >= 200, "Min pressure violated"
assert df_between["PRES"].max() <= 600, "Max pressure violated"
print("  Pressure bounds check passed!")

print("\n4. Testing Ocean Comparison Summary Table...")
summary = get_ocean_comparison_summary()
print(summary.to_string(index=False))

print("\nAll ARGO data tests passed successfully!")
