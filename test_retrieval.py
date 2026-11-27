from modules.argo_data import get_argo_data, get_all_oceans_data, get_ocean_comparison_summary

print("1. Testing Ocean Basin Retrieval...")
df_indian = get_argo_data("Indian Ocean", depth_range=(0, 1000))
print(f"Indian Ocean: {len(df_indian)} observations")

df_atlantic = get_argo_data("North Atlantic", depth_range=(0, 1000))
print(f"North Atlantic: {len(df_atlantic)} observations")

df_pacific = get_argo_data("North Pacific", depth_range=(0, 1000))
print(f"North Pacific: {len(df_pacific)} observations")

print("\n2. Testing 'Between to Between' Range Retrieval (200m to 500m)...")
df_slice = get_argo_data("North Atlantic", depth_range=(200, 500))
print(f"North Atlantic (200-500m): {len(df_slice)} observations")
print(f"Mean Temp: {df_slice['TEMP'].mean():.2f} °C, Mean Salinity: {df_slice['PSAL'].mean():.2f} PSU")

print("\n3. Testing Multi-Ocean Comparison Summary...")
summary = get_ocean_comparison_summary()
print(summary.to_string(index=False))

print("\nRetrieval test completed successfully!")
