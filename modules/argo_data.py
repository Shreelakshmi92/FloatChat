import os
import datetime
import pandas as pd
import numpy as np
from argopy import DataFetcher
from modules.preprocessing import clean_argo_data

# Comprehensive Metadata and Default Regions for all World Ocean Basins
OCEAN_METADATA = {
    "Indian Ocean": {
        "box": [68.0, 85.0, 8.0, 22.0, 0, 1200, "2024-02-01", "2024-03-01"],
        "icon": "🌊",
        "description": "Arabian Sea, Bay of Bengal, and Equatorial Indian Ocean. Characterized by high surface temperatures, seasonal monsoon reversals, and saline Arabian Sea Water.",
        "typical_sst": "26 – 30 °C",
        "typical_salinity": "34.0 – 36.5 PSU",
        "color": "#1f77b4"
    },
    "North Atlantic": {
        "box": [-45.0, -30.0, 25.0, 38.0, 0, 1200, "2024-02-01", "2024-03-01"],
        "icon": "🚢",
        "description": "Subtropical North Atlantic Gyre. Saltiest open ocean basin due to high evaporation under trade winds; origin of Atlantic Meridional Overturning Circulation (AMOC).",
        "typical_sst": "18 – 24 °C",
        "typical_salinity": "35.5 – 37.4 PSU",
        "color": "#ff7f0e"
    },
    "South Atlantic": {
        "box": [-25.0, -10.0, -32.0, -18.0, 0, 1200, "2024-02-01", "2024-03-01"],
        "icon": "⚓",
        "description": "South Atlantic Subtropical Gyre and Benguela current transition. Major conduit for Antarctic Intermediate Water (AAIW) moving northward.",
        "typical_sst": "16 – 22 °C",
        "typical_salinity": "34.8 – 36.8 PSU",
        "color": "#2ca02c"
    },
    "North Pacific": {
        "box": [-160.0, -140.0, 22.0, 35.0, 0, 1200, "2024-02-01", "2024-03-01"],
        "icon": "🏄",
        "description": "North Pacific Subtropical Gyre and Kuroshio extension. Fresher surface layer due to heavy mid-latitude precipitation and low evaporation.",
        "typical_sst": "14 – 20 °C",
        "typical_salinity": "33.8 – 35.0 PSU",
        "color": "#d62728"
    },
    "South Pacific": {
        "box": [-135.0, -115.0, -30.0, -18.0, 0, 1200, "2024-02-01", "2024-03-01"],
        "icon": "🏝️",
        "description": "Expansive South Pacific Basin, Humboldt Current boundary, and core zone of the El Niño-Southern Oscillation (ENSO) ocean-atmosphere system.",
        "typical_sst": "18 – 23 °C",
        "typical_salinity": "34.5 – 36.2 PSU",
        "color": "#9467bd"
    },
    "Southern Ocean": {
        "box": [-25.0, 5.0, -62.0, -50.0, 0, 1200, "2024-02-01", "2024-03-01"],
        "icon": "🧊",
        "description": "Antarctic Circumpolar Current (ACC). Extremely cold, wind-driven upwelling, deep vertical convection, and Antarctic Bottom Water (AABW) formation.",
        "typical_sst": "-1 – 4 °C",
        "typical_salinity": "33.7 – 34.6 PSU",
        "color": "#17becf"
    },
    "Arctic Ocean": {
        "box": [5.0, 25.0, 72.0, 78.0, 0, 1200, "2024-02-01", "2024-03-01"],
        "icon": "❄️",
        "description": "Norwegian and Barents Seas gateway to the Arctic. Strongly stratified with sea-ice melting causing a cold, fresh surface halocline over Atlantic inflow.",
        "typical_sst": "-1 – 3 °C",
        "typical_salinity": "34.5 – 35.1 PSU",
        "color": "#8c564b"
    }
}

_CACHED_MULTI_OCEAN_DF = None


def load_multi_ocean_archive():
    """
    Loads and caches the multi-ocean dataset containing observations
    across all major ocean basins.
    """
    global _CACHED_MULTI_OCEAN_DF

    if _CACHED_MULTI_OCEAN_DF is not None:
        return _CACHED_MULTI_OCEAN_DF

    multi_ocean_path = os.path.join("data", "argo_multi_ocean.csv")
    cleaned_path = "argo_cleaned.csv"

    if os.path.exists(multi_ocean_path):
        df = pd.read_csv(multi_ocean_path)
    elif os.path.exists(cleaned_path):
        df = pd.read_csv(cleaned_path)
        if "OCEAN" not in df.columns:
            df["OCEAN"] = "Indian Ocean"
    else:
        # Fallback empty dataframe with required schema
        df = pd.DataFrame(columns=[
            "LATITUDE", "LONGITUDE", "PRES", "TEMP", "PSAL",
            "TIME", "PLATFORM_NUMBER", "CYCLE_NUMBER", "OCEAN"
        ])

    df = clean_argo_data(df)
    _CACHED_MULTI_OCEAN_DF = df
    return df


def get_argo_data(
    ocean_name="Indian Ocean",
    depth_range=(0, 1200),
    date_range=None,
    lat_range=None,
    lon_range=None,
    temp_range=None,
    psal_range=None,
    live_fetch=False,
    custom_box=None
):
    """
    Retrieves ARGO data for a specified ocean basin or custom region,
    with flexible 'between to between' filtering across depth, dates,
    coordinates, temperature, and salinity.
    """
    df = None

    if live_fetch:
        try:
            if custom_box is not None:
                box = custom_box
            elif ocean_name in OCEAN_METADATA:
                meta_box = OCEAN_METADATA[ocean_name]["box"]
                min_depth = depth_range[0] if depth_range else meta_box[4]
                max_depth = depth_range[1] if depth_range else meta_box[5]
                start_date = date_range[0] if date_range else meta_box[6]
                end_date = date_range[1] if date_range else meta_box[7]
                box = [meta_box[0], meta_box[1], meta_box[2], meta_box[3],
                       min_depth, max_depth, str(start_date), str(end_date)]
            else:
                curr_end = str(end_date) if end_date else datetime.date.today().isoformat()
                curr_start = str(start_date) if start_date else "2024-01-01"
                box = [68, 85, 8, 22, depth_range[0], depth_range[1], curr_start, curr_end]

            print(f"Fetching live ARGO data via ERDDAP for box: {box}...")
            ds = DataFetcher(src="erddap").region(box).to_xarray()
            df = clean_argo_data(ds)
            df["OCEAN"] = ocean_name
            print("Live ERDDAP fetch successful!")
        except Exception as e:
            print(f"Live fetch notice: {e}. Falling back to multi-ocean archive.")
            df = None

    if df is None:
        # Use curated multi-ocean archive
        full_df = load_multi_ocean_archive()
        if ocean_name in full_df["OCEAN"].unique():
            df = full_df[full_df["OCEAN"] == ocean_name].copy()
        else:
            df = full_df.copy()

    # Apply "In Between to Between" filters
    df = filter_between(
        df,
        depth_range=depth_range,
        date_range=date_range,
        lat_range=lat_range,
        lon_range=lon_range,
        temp_range=temp_range,
        psal_range=psal_range
    )

    return df


def filter_between(
    df,
    depth_range=None,
    date_range=None,
    lat_range=None,
    lon_range=None,
    temp_range=None,
    psal_range=None
):
    """
    Filters DataFrame between lower and upper bounds across multiple variables.
    """
    if df is None or df.empty:
        return df

    filtered = df.copy()

    # Depth / Pressure range (between min_depth and max_depth)
    if depth_range and len(depth_range) == 2 and "PRES" in filtered.columns:
        d_min, d_max = depth_range
        filtered = filtered[(filtered["PRES"] >= d_min) & (filtered["PRES"] <= d_max)]

    # Date range (between start_date and end_date)
    if date_range and len(date_range) == 2 and "TIME" in filtered.columns:
        s_date, e_date = date_range
        if s_date is not None and e_date is not None:
            filtered["TIME"] = pd.to_datetime(filtered["TIME"], errors="coerce")
            filtered = filtered[(filtered["TIME"].dt.date >= pd.to_datetime(s_date).date()) &
                                (filtered["TIME"].dt.date <= pd.to_datetime(e_date).date())]

    # Latitude range
    if lat_range and len(lat_range) == 2 and "LATITUDE" in filtered.columns:
        lat_min, lat_max = lat_range
        filtered = filtered[(filtered["LATITUDE"] >= lat_min) & (filtered["LATITUDE"] <= lat_max)]

    # Longitude range
    if lon_range and len(lon_range) == 2 and "LONGITUDE" in filtered.columns:
        lon_min, lon_max = lon_range
        filtered = filtered[(filtered["LONGITUDE"] >= lon_min) & (filtered["LONGITUDE"] <= lon_max)]

    # Temperature range
    if temp_range and len(temp_range) == 2 and "TEMP" in filtered.columns:
        t_min, t_max = temp_range
        filtered = filtered[(filtered["TEMP"] >= t_min) & (filtered["TEMP"] <= t_max)]

    # Salinity range
    if psal_range and len(psal_range) == 2 and "PSAL" in filtered.columns:
        s_min, s_max = psal_range
        filtered = filtered[(filtered["PSAL"] >= s_min) & (filtered["PSAL"] <= s_max)]

    return filtered


def get_all_oceans_data(depth_range=(0, 1200), date_range=None):
    """
    Returns observations across ALL oceans filtered by depth and date ranges.
    """
    full_df = load_multi_ocean_archive()
    return filter_between(full_df, depth_range=depth_range, date_range=date_range)


def get_ocean_comparison_summary(df_all=None):
    """
    Calculates detailed comparison metrics across all oceans:
    - Observations count
    - Unique float platforms
    - Surface temperature (mean, min, max in top 50m)
    - Deep temperature (>800m)
    - Mean salinity
    - Surface salinity
    - Mean density anomaly (sigma-theta)
    - Thermocline depth estimate
    """
    if df_all is None:
        df_all = load_multi_ocean_archive()

    if df_all.empty or "OCEAN" not in df_all.columns:
        return pd.DataFrame()

    rows = []
    for ocean, group in df_all.groupby("OCEAN"):
        surface_grp = group[group["PRES"] <= 50]
        deep_grp = group[group["PRES"] >= 800]
        
        # Estimate thermocline depth: depth where vertical temp gradient is largest
        thermocline_est = estimate_thermocline_depth(group)

        row = {
            "Ocean Basin": ocean,
            "Observations": len(group),
            "Active Floats": group["PLATFORM_NUMBER"].nunique() if "PLATFORM_NUMBER" in group.columns else 0,
            "Mean Temp (°C)": round(group["TEMP"].mean(), 2) if not group["TEMP"].empty else np.nan,
            "Surface Temp (°C)": round(surface_grp["TEMP"].mean(), 2) if not surface_grp.empty else round(group["TEMP"].mean(), 2),
            "Deep Temp (°C)": round(deep_grp["TEMP"].mean(), 2) if not deep_grp.empty else round(group["TEMP"].min(), 2),
            "Mean Salinity (PSU)": round(group["PSAL"].mean(), 2) if not group["PSAL"].empty else np.nan,
            "Surface Salinity (PSU)": round(surface_grp["PSAL"].mean(), 2) if not surface_grp.empty else round(group["PSAL"].mean(), 2),
            "Density (kg/m³)": round(group["SIGMA_THETA"].mean(), 2) if "SIGMA_THETA" in group.columns else np.nan,
            "Thermocline Depth (m)": thermocline_est,
            "Max Depth (dbar)": round(group["PRES"].max(), 1) if not group["PRES"].empty else np.nan
        }
        rows.append(row)

    summary_df = pd.DataFrame(rows)
    return summary_df


def estimate_thermocline_depth(df):
    """
    Estimates the average thermocline depth (meters/dbar) where the rate of
    temperature drop with depth is greatest.
    """
    if df.empty or "PRES" not in df.columns or "TEMP" not in df.columns:
        return 150

    try:
        binned = df.copy()
        binned["PRES_BIN"] = pd.cut(binned["PRES"], bins=np.arange(0, 1200, 25))
        bin_means = binned.groupby("PRES_BIN", observed=False)[["PRES", "TEMP"]].mean().dropna()
        if len(bin_means) > 2:
            dt_dz = np.abs(np.gradient(bin_means["TEMP"].values, bin_means["PRES"].values))
            max_idx = np.argmax(dt_dz)
            return int(round(bin_means["PRES"].iloc[max_idx]))
    except Exception:
        pass
    return 150
