import pandas as pd
import numpy as np

def calculate_density(temp, psal):
    """
    Approximation of potential density anomaly (sigma-theta, kg/m^3 - 1000)
    using UNESCO 1983 / Millero seawater equations.
    sigma_theta = rho(S, T, 0) - 1000 kg/m^3
    Supports scalars, 1D pandas Series/lists, and 2D numpy arrays (meshgrid).
    """
    t = np.asarray(temp, dtype=float)
    s = np.asarray(psal, dtype=float)
    
    # Pure water density at atmospheric pressure
    rho_0 = (
        999.842594 +
        6.793952e-2 * t -
        9.095290e-3 * (t**2) +
        1.001685e-4 * (t**3) -
        1.120083e-6 * (t**4) +
        6.536332e-9 * (t**5)
    )
    
    # Salinity contraction coefficient
    a = (
        8.24493e-1 -
        4.0899e-3 * t +
        7.6438e-5 * (t**2) -
        8.2467e-7 * (t**3) +
        5.3875e-9 * (t**4)
    )
    b = -5.72466e-3 + 1.0227e-4 * t - 1.6546e-6 * (t**2)
    c = 4.8314e-4
    
    rho = rho_0 + a * s + b * (np.maximum(s, 0)**1.5) + c * (s**2)
    sigma = rho - 1000.0
    return np.round(sigma, 3)


def assign_depth_zone(pres):
    """
    Categorizes ocean depth zones based on pressure (dbar ~ meters depth):
    - Epipelagic (Sunlight Zone): 0 to 200 dbar
    - Mesopelagic (Twilight Zone): 200 to 1000 dbar
    - Bathypelagic (Midnight Zone): > 1000 dbar
    """
    if pd.isna(pres):
        return "Unknown"
    elif pres <= 200:
        return "Epipelagic (0–200m)"
    elif pres <= 1000:
        return "Mesopelagic (200–1000m)"
    else:
        return "Bathypelagic (>1000m)"


def clean_argo_data(data):
    """
    Cleans raw ARGO data (from xarray or pandas DataFrame),
    applies quality control flags, cleans coordinates,
    computes density anomaly and depth zones.
    """
    if hasattr(data, "to_dataframe"):
        df = data.to_dataframe().reset_index()
    elif isinstance(data, pd.DataFrame):
        df = data.copy()
    else:
        df = pd.DataFrame(data)

    variables = ["TEMP", "PSAL", "PRES"]

    for var in variables:
        if var in df.columns:
            df[var] = pd.to_numeric(df[var], errors="coerce")

            qc = var + "_QC"
            if qc in df.columns:
                # QC flags: 1 = Good, 2 = Probably Good
                valid = df[qc].astype(str).str.strip().isin(["1", "2", "1.0", "2.0"])
                df.loc[~valid, var] = np.nan

    # Drop rows without at least one primary measurement
    df = df.dropna(subset=variables, how="all")

    # Remove missing or out-of-range locations
    if "LATITUDE" in df.columns and "LONGITUDE" in df.columns:
        df["LATITUDE"] = pd.to_numeric(df["LATITUDE"], errors="coerce")
        df["LONGITUDE"] = pd.to_numeric(df["LONGITUDE"], errors="coerce")
        df = df.dropna(subset=["LATITUDE", "LONGITUDE"])
        df = df[
            df["LATITUDE"].between(-90, 90) &
            df["LONGITUDE"].between(-180, 180)
        ]

    # Clean pressure bounds (non-negative)
    if "PRES" in df.columns:
        df = df[df["PRES"] >= 0]

    # Physical oceanographic realistic ranges
    if "TEMP" in df.columns:
        df = df[df["TEMP"].between(-3.0, 40.0)]
    if "PSAL" in df.columns:
        df = df[df["PSAL"].between(20.0, 45.0)]

    # Parse TIME column if present
    if "TIME" in df.columns:
        df["TIME"] = pd.to_datetime(df["TIME"], errors="coerce")
        df["DATE"] = df["TIME"].dt.date
        df["MONTH_NAME"] = df["TIME"].dt.strftime("%b %Y")

    # Compute Potential Density Anomaly (Sigma-Theta)
    if "TEMP" in df.columns and "PSAL" in df.columns:
        df["SIGMA_THETA"] = calculate_density(df["TEMP"], df["PSAL"])

    # Categorize depth zones
    if "PRES" in df.columns:
        df["DEPTH_ZONE"] = df["PRES"].apply(assign_depth_zone)

    df = df.drop_duplicates()
    return df
