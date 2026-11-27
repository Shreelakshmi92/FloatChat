from modules.argo_data import load_multi_ocean_archive, get_ocean_comparison_summary
from modules.visualization import (
    temperature_graph,
    salinity_graph,
    ts_diagram,
    argo_map,
    ocean_comparison_temp_chart,
    ocean_comparison_sal_chart,
    ocean_comparison_ts_chart,
    ocean_comparison_bar_chart,
    thermocline_gradient_chart
)

print("Loading data for visualization tests...")
df_all = load_multi_ocean_archive()
df_indian = df_all[df_all["OCEAN"] == "Indian Ocean"]

print("1. Testing Temperature Depth Profile...")
fig_t = temperature_graph(df_indian, "Indian Ocean")
assert fig_t is not None, "Temperature figure failed"
print("  Temperature profile generated successfully!")

print("2. Testing Salinity Depth Profile...")
fig_s = salinity_graph(df_indian, "Indian Ocean")
assert fig_s is not None, "Salinity figure failed"
print("  Salinity profile generated successfully!")

print("3. Testing T-S Diagram with Isopycnals...")
fig_ts = ts_diagram(df_indian, "Indian Ocean")
assert fig_ts is not None, "T-S diagram figure failed"
print("  T-S diagram generated successfully!")

print("4. Testing ARGO Geographic Map...")
fig_map = argo_map(df_all, color_by="OCEAN")
assert fig_map is not None, "Map figure failed"
print("  ARGO geo map generated successfully!")

print("5. Testing Multi-Ocean Comparison Charts...")
fig_comp_t = ocean_comparison_temp_chart(df_all)
fig_comp_s = ocean_comparison_sal_chart(df_all)
fig_comp_ts = ocean_comparison_ts_chart(df_all)
summary_df = get_ocean_comparison_summary(df_all)
fig_bar = ocean_comparison_bar_chart(summary_df)
assert fig_comp_t is not None and fig_comp_s is not None and fig_comp_ts is not None, "Comparison figures failed"
print("  Comparison charts generated successfully!")

print("6. Testing Thermocline Gradient Chart...")
fig_grad = thermocline_gradient_chart(df_indian, "Indian Ocean")
assert fig_grad is not None, "Gradient chart failed"
print("  Thermocline gradient chart generated successfully!")

print("\nAll Visualization Tests Passed Successfully!")
