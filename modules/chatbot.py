import re
import pandas as pd
import numpy as np
from modules.argo_data import load_multi_ocean_archive, get_ocean_comparison_summary

# Comprehensive Encyclopedia of Oceanographic Terms & Scientific Concepts
OCEAN_KNOWLEDGE_BASE = {
    # Stratification & Layers
    "thermocline": (
        "🌊 **The Thermocline** is the oceanic transition layer where water temperature decreases rapidly with depth.\n\n"
        "- **Structure**: Sits directly beneath the warm, wind-stirred **Mixed Layer** (top 20–100m) and extends down to ~1,000m (Mesopelagic zone).\n"
        "- **Significance**: Acts as a massive thermal barrier that prevents rapid mixing between warm surface waters and the cold, nutrient-rich deep ocean.\n"
        "- **Core Depth**: In mid-latitudes and tropical basins, the core gradient typically peaks between **100m and 350m** depth."
    ),
    "halocline": (
        "🧂 **The Halocline** is the vertical ocean layer where practical salinity changes sharply with depth.\n\n"
        "- **Dynamics**: In polar regions (like the Arctic Ocean), sea-ice melting creates a fresh, low-salinity surface layer capping saltier deep Atlantic water.\n"
        "- **Subtropical vs Polar**: In tropical/subtropical oceans, high evaporation creates a saline surface halocline, while high-latitude rainfall produces a freshwater lid."
    ),
    "pycnocline": (
        "⚖️ **The Pycnocline** is the vertical zone of maximum **water density gradient** in the ocean.\n\n"
        "- **Physics**: Water density in the ocean is governed by both **Temperature** (colder = denser) and **Salinity** (saltier = denser).\n"
        "- **Role**: Combines the effects of the thermocline and halocline. The pycnocline prevents deep vertical overturning and maintains stable oceanic stratification."
    ),
    "isopycnal": (
        "🧬 **Isopycnals** are surfaces or contour lines of **constant potential density** ($\\sigma_\\theta$) in the ocean.\n\n"
        "- **Ocean Mixing**: Water parcels travel and mix far more easily along isopycnals (isentropic surfaces) than across them.\n"
        "- **In FloatChat**: On our **T-S Diagrams**, curved background lines indicate isopycnals from 22.0 to 29.0 $\\text{kg/m}^3$."
    ),
    "mixed layer": (
        "💨 **The Mixed Layer (MLD)** is the uppermost ocean layer that has nearly uniform temperature and salinity.\n\n"
        "- **Mechanism**: Constantly churned and homogenized by atmospheric winds, breaking surface waves, and solar convection.\n"
        "- **Seasonal Cycle**: Deepens in winter due to intense storm mixing and cooling; shoals (thins) to 10–30m in summer under solar heating."
    ),
    "epipelagic": (
        "☀️ **The Epipelagic Zone (Sunlight Zone)** extends from the ocean surface to **200 meters** depth.\n\n"
        "- **Ecology**: The only ocean layer with sufficient sunlight for photosynthesis (phytoplankton).\n"
        "- **Physical Properties**: Warmest ocean layer, subject to massive seasonal heating, monsoon winds, and surface evaporation/rainfall."
    ),
    "mesopelagic": (
        "🌒 **The Mesopelagic Zone (Twilight Zone)** spans from **200 to 1,000 meters** depth.\n\n"
        "- **Characteristics**: Only faint light penetrates; temperatures plunge from ~20°C to under 4°C across the main thermocline.\n"
        "- **ARGO Drift Depth**: ARGO floats typically 'park' and drift neutrally at 1,000m depth for 9–10 days before performing their profiling dive."
    ),
    "bathypelagic": (
        "🌑 **The Bathypelagic Zone (Midnight Zone)** extends from **1,000 to 4,000 meters** depth.\n\n"
        "- **Environment**: Pitch darkness, immense hydrostatic pressure (>100 to 400 atmospheres), and freezing temperatures (~1°C to 4°C).\n"
        "- **Density**: Uniform, cold, saline water that forms the vast interior volume of the global ocean."
    ),

    # Circulation, Currents & Dynamics
    "coriolis": (
        "🌍 **The Coriolis Effect** is the apparent deflection of moving air and water caused by Earth's planetary rotation.\n\n"
        "- **Deflection**: Deflects moving ocean currents to the **right** in the Northern Hemisphere and to the **left** in the Southern Hemisphere.\n"
        "- **Currents**: It drives the vast clockwise ocean gyres in the North Atlantic/Pacific and counter-clockwise gyres in the Southern oceans."
    ),
    "upwelling": (
        "⬆️ **Ocean Upwelling** is the upward vertical movement of cold, deep, nutrient-rich water toward the sea surface.\n\n"
        "- **Drivers**: Coastal winds and the Coriolis effect (Ekman transport) push warm surface water offshore, drawing deep water to replace it.\n"
        "- **Biological Impact**: Fuels massive blooms of phytoplankton, supporting the world's richest fisheries (e.g., Peru/Humboldt Current, Benguela Current, California Current)."
    ),
    "downwelling": (
        "⬇️ **Ocean Downwelling** occurs when surface water converges, cools, or becomes exceptionally saline, causing it to sink.\n\n"
        "- **Importance**: Transports dissolved atmospheric oxygen from the surface down into the deep sea, sustaining abyssal marine life."
    ),
    "amoc": (
        "🔄 **Atlantic Meridional Overturning Circulation (AMOC)** is a massive system of ocean currents that circulates water, heat, and nutrients.\n\n"
        "- **Conveyor Belt**: Transports warm tropical surface water northward (including the Gulf Stream), where it cools, releases heat to Europe, becomes dense, and sinks in the Labrador and Nordic seas.\n"
        "- **Global Climate**: AMOC is the primary regulator of North Atlantic climate and planetary heat redistribution."
    ),
    "thermohaline": (
        "🌐 **Thermohaline Circulation (Global Ocean Conveyor Belt)** is the worldwide ocean circulation driven by density gradients.\n\n"
        "- **Thermo (Temperature) + Haline (Salinity)**: Cold and salty water is dense and sinks in polar seas (North Atlantic Deep Water & Antarctic Bottom Water).\n"
        "- **Timescale**: A single parcel of water takes roughly **1,000 years** to complete this global journey across the Atlantic, Indian, and Pacific oceans."
    ),
    "gyre": (
        "🌀 **An Ocean Gyre** is a large circular system of ocean currents formed by global wind patterns and Earth's Coriolis rotation.\n\n"
        "- **Five Major Subtropical Gyres**: North Atlantic, South Atlantic, North Pacific, South Pacific, and Indian Ocean gyres.\n"
        "- **Subtropical Convergence**: Water converges in the center of gyres, forming high-salinity zones with thick mixed layers."
    ),
    "el nino": (
        "🔥 **El Niño (ENSO - El Niño Southern Oscillation)** is a recurring climate phenomenon characterized by anomalous warming of the central and eastern tropical Pacific.\n\n"
        "- **Mechanism**: Trade winds weaken, allowing the warm Indo-Pacific Warm Pool to surge eastward, suppressing coastal upwelling off South America.\n"
        "- **Global Impact**: Disrupts worldwide weather, causing droughts in Australia/Indonesia and heavy rainfall/flooding in the Americas."
    ),
    "la nina": (
        "❄️ **La Niña** is the cool phase of the ENSO climate cycle.\n\n"
        "- **Mechanism**: Trade winds strengthen, piling exceptionally warm water into the Western Pacific and inducing intense cold water upwelling across the eastern Pacific equator."
    ),
    "indian ocean dipole": (
        "🌊 **The Indian Ocean Dipole (IOD)**, also called the 'Indian Niño', is an irregular oscillation of sea surface temperatures in the Indian Ocean.\n\n"
        "- **Positive Phase**: Western Indian Ocean becomes warmer with intense rainfall in East Africa; eastern Indian Ocean cools with droughts in Australia."
    ),

    # Seawater Physics & Chemistry
    "salinity": (
        "🧂 **Ocean Salinity** is the total concentration of dissolved mineral salts in seawater, measured in **Practical Salinity Units (PSU)**.\n\n"
        "- **Global Average**: Approximately **35.0 PSU** (~35 grams of dissolved salt per kilogram of seawater).\n"
        "- **Variations**: Governed by the balance of **Evaporation vs Precipitation** (E-P). The North Atlantic is saltiest (~35.9 PSU), while the North Pacific is fresher (~34.3 PSU)."
    ),
    "density": (
        "⚖️ **Seawater Density** is determined by Temperature, Practical Salinity, and Pressure (depth).\n\n"
        "- **Equation of State**: Calculated using the international **UNESCO 1983 / Millero seawater equations** or TEOS-10.\n"
        "- **Potential Density Anomaly ($\\sigma_\\theta$)**: $\\sigma_\\theta = \\rho - 1000\\,\\text{kg/m}^3$. Cold, salty deep water reaches $\\sigma_\\theta > 27.8\\,\\text{kg/m}^3$."
    ),
    "pressure": (
        "📏 **Ocean Pressure** increases by roughly **1 decibar (dbar) per meter** of water depth.\n\n"
        "- **Hydrostatic Rule**: $P = \\rho \\cdot g \\cdot z$. At 1,000 meters, pressure reaches ~100 atmospheres (~100 bar / 1,000 dbar).\n"
        "- **ARGO Sensors**: Use precision silicon strain gauges to determine depth from hydrostatic pressure."
    ),
    "acidification": (
        "🧪 **Ocean Acidification** is the ongoing decrease in ocean pH caused by uptake of anthropogenic carbon dioxide ($\\text{CO}_2$) from the atmosphere.\n\n"
        "- **Chemistry**: $\\text{CO}_2 + \\text{H}_2\\text{O} \\to \\text{H}_2\\text{CO}_3 \\to \\text{H}^+ + \\text{HCO}_3^-$. The excess hydrogen ions reduce carbonate ions necessary for coral reefs and shell-building marine organisms."
    ),
    "marine snow": (
        "❄️ **Marine Snow** is a continuous shower of mostly organic detritus falling from the upper, sunlit layers of the water column to the deep ocean.\n\n"
        "- **Biological Pump**: Transports carbon and nutrients into the deep sea, feeding deep benthic ecosystems and sequestering carbon for centuries."
    ),
    "hydrothermal vent": (
        "🌋 **Hydrothermal Vents (Black & White Smokers)** are fissures on the seabed where geothermally heated mineral-rich water discharges.\n\n"
        "- **Discovery**: Located along mid-ocean ridges and tectonic plate boundaries. They support chemosynthetic ecosystems fueled by sulfur bacteria rather than sunlight."
    ),
    "tsunami": (
        "🌊 **A Tsunami** is a series of extremely long-wavelength ocean waves caused by large-scale displacement of water (subsea earthquakes, volcanic eruptions, or submarine landslides).\n\n"
        "- **Wave Speed**: Travels across deep ocean basins at jet-airliner speeds exceeding **800 km/h** with tiny amplitude, before shoaling and growing violently in shallow coastal bays."
    ),
    "argo float": (
        "🤖 **An ARGO Float** is a robotic autonomous oceanographic profiling probe.\n\n"
        "- **Fleet**: Over 3,800 active floats deployed across all world oceans.\n"
        "- **Mission**: Adjusts internal buoyancy via a hydraulic oil bladder to sink to 1,000–2,000m, ascends every 10 days recording CTD profiles, and beams data via satellites to FloatChat in real time."
    ),
    "ctd": (
        "📟 **CTD (Conductivity, Temperature, Depth)** is the primary sensor suite of marine physical oceanography.\n\n"
        "- **Conductivity**: Measures electrical conductivity to derive Practical Salinity.\n"
        "- **Temperature**: High-resolution platinum resistance thermistors.\n"
        "- **Depth**: Calibrated pressure transducer measuring hydrostatic decibars."
    )
}


def get_chatbot_response(question, df=None):
    """
    Intelligent Oceanographic Engine:
    Answers ANY and ALL ocean-related questions, terms, and physical concepts.
    Seamlessly incorporates real numerical measurements if present.
    """
    q = question.lower().strip()
    
    if df is None or (isinstance(df, pd.DataFrame) and df.empty):
        df = load_multi_ocean_archive()

    full_archive = load_multi_ocean_archive()

    # 1. Depth Range "Between ... and/to ..." queries
    depth_match = re.search(r"between\s+(\d+)\s*(?:m|dbar)?\s*(?:and|to)\s*(\d+)\s*(?:m|dbar)?", q)
    if depth_match:
        d1 = float(depth_match.group(1))
        d2 = float(depth_match.group(2))
        min_d, max_d = min(d1, d2), max(d1, d2)
        
        slice_df = df[(df["PRES"] >= min_d) & (df["PRES"] <= max_d)]
        if slice_df.empty:
            slice_df = full_archive[(full_archive["PRES"] >= min_d) & (full_archive["PRES"] <= max_d)]

        if not slice_df.empty:
            mean_t = slice_df["TEMP"].mean()
            mean_s = slice_df["PSAL"].mean()
            obs_cnt = len(slice_df)
            
            if "temp" in q or "warm" in q or "cold" in q:
                return (
                    f"🌡️ **Temperature between {min_d:.0f}m and {max_d:.0f}m depth**:\n\n"
                    f"- **Mean Temperature**: **{mean_t:.2f} °C**\n"
                    f"- **Min / Max**: {slice_df['TEMP'].min():.2f} °C to {slice_df['TEMP'].max():.2f} °C\n"
                    f"- **Observations in range**: {obs_cnt:,} profiles"
                )
            elif "salin" in q:
                return (
                    f"🧂 **Salinity between {min_d:.0f}m and {max_d:.0f}m depth**:\n\n"
                    f"- **Mean Salinity**: **{mean_s:.2f} PSU**\n"
                    f"- **Min / Max**: {slice_df['PSAL'].min():.2f} PSU to {slice_df['PSAL'].max():.2f} PSU\n"
                    f"- **Observations in range**: {obs_cnt:,} profiles"
                )
            else:
                return (
                    f"📊 **Ocean Data between {min_d:.0f}m and {max_d:.0f}m depth**:\n\n"
                    f"- **Mean Temperature**: **{mean_t:.2f} °C** (range: {slice_df['TEMP'].min():.2f} to {slice_df['TEMP'].max():.2f} °C)\n"
                    f"- **Mean Salinity**: **{mean_s:.2f} PSU** (range: {slice_df['PSAL'].min():.2f} to {slice_df['PSAL'].max():.2f} PSU)\n"
                    f"- **Observation Count**: {obs_cnt:,} data points"
                )

    # 2. Ocean Basin Comparison queries
    if "compare" in q or "comparison" in q or " vs " in q or "difference between" in q:
        summary_df = get_ocean_comparison_summary(full_archive)
        lines = ["### ⚖️ Multi-Ocean Basin Comparison\n"]
        lines.append("| Ocean Basin | Surface Temp (°C) | Deep Temp (>800m) | Mean Salinity (PSU) | Thermocline Depth | Observations |")
        lines.append("| :--- | :---: | :---: | :---: | :---: | :---: |")

        for _, row in summary_df.iterrows():
            lines.append(
                f"| **{row['Ocean Basin']}** | {row['Surface Temp (°C)']:.2f} | {row['Deep Temp (°C)']:.2f} | "
                f"{row['Mean Salinity (PSU)']:.2f} | ~{row['Thermocline Depth (m)']}m | {row['Observations']:,} |"
            )

        lines.append("\n**Key Oceanographic Insights**:")
        lines.append("- **North Atlantic** is the **saltiest** ocean (~35.94 PSU) due to dry trade-wind evaporation exceeding rainfall.")
        lines.append("- **North Pacific** is much **fresher** (~34.31 PSU) because of massive storm track precipitation over evaporation.")
        lines.append("- **Indian Ocean** exhibits the **warmest surface waters** (>28 °C) and dynamic monsoon circulation.")
        lines.append("- **Southern & Arctic Oceans** are cold (<2 °C) and drive global thermohaline bottom water formation.")

        return "\n".join(lines)

    # 3. Search Ocean Knowledge Base for matching concepts
    for term, explanation in OCEAN_KNOWLEDGE_BASE.items():
        if term in q:
            # If the active dataset has relevant metrics, append them!
            if ("temp" in term or "thermocline" in term or "mixed layer" in term) and "TEMP" in df.columns:
                m_t = df["TEMP"].mean()
                s_t = df[df["PRES"] <= 50]["TEMP"].mean() if not df[df["PRES"] <= 50].empty else m_t
                d_t = df[df["PRES"] >= 800]["TEMP"].mean() if not df[df["PRES"] >= 800].empty else df["TEMP"].min()
                explanation += f"\n\n**Current Dataset Metrics**:\n- Active Surface Temp: **{s_t:.2f} °C**\n- Deep Water Temp (>800m): **{d_t:.2f} °C**\n- Mean Water Column Temp: **{m_t:.2f} °C**"
            elif ("salin" in term or "halocline" in term) and "PSAL" in df.columns:
                m_s = df["PSAL"].mean()
                explanation += f"\n\n**Current Dataset Metrics**:\n- Active Mean Salinity: **{m_s:.2f} PSU** (Range: {df['PSAL'].min():.2f} to {df['PSAL'].max():.2f} PSU)"
            
            return explanation

    # 4. Extremes / Superlatives queries
    if "saltiest" in q or "highest salinity" in q:
        return (
            "🧂 **The North Atlantic Ocean is the saltiest open ocean** on Earth!\n\n"
            "- **Average Salinity**: ~**35.94 PSU** (reaching up to 37.4 PSU in the subtropical gyre).\n"
            "- **Why?** Strong, dry trade winds drive immense evaporation exceeding precipitation, "
            "and the Mediterranean Sea discharges high-salinity outflow into the Atlantic."
        )

    if "freshest" in q or "lowest salinity" in q:
        return (
            "💧 **The North Pacific Ocean and Polar waters are the freshest**!\n\n"
            "- **North Pacific Salinity**: ~**34.31 PSU**\n"
            "- **Why?** Heavy mid-latitude precipitation and large river discharge dilute surface salinity, "
            "creating a permanent halocline that prevents deep vertical convection."
        )

    if "warmest" in q or "highest temperature" in q:
        return (
            "🔥 **The Indian Ocean has the warmest tropical surface waters**!\n\n"
            "- **Surface Temperature**: Commonly exceeds **28.0 – 30.5 °C**.\n"
            "- Hosts the Indo-Pacific Warm Pool, a massive thermal reservoir driving global monsoons and planetary atmospheric circulation."
        )

    if "coldest" in q or "lowest temperature" in q:
        return (
            "🧊 **The Southern Ocean and Arctic Ocean are the coldest**!\n\n"
            "- **Southern Ocean**: Temperatures plunge between **-1.6 °C and 2.5 °C**.\n"
            "- Extreme surface chilling produces dense Antarctic Bottom Water (AABW) that fills the world's abyssal ocean floor."
        )

    # 5. General Property Queries
    if "average salinity" in q or "mean salinity" in q:
        val = df["PSAL"].mean()
        return f"🧂 **Average Ocean Salinity** in active dataset: **{val:.2f} PSU** (Practical Salinity Units)."

    if "average temperature" in q or "mean temperature" in q:
        val = df["TEMP"].mean()
        return f"🌡️ **Average Ocean Temperature** in active dataset: **{val:.2f} °C**."

    if "depth" in q or "pressure" in q:
        val = df["PRES"].max()
        return f"📏 **Maximum Sampled Depth / Pressure**: **{val:.1f} dbar** (~{val:.0f} meters depth)."

    if "how many" in q or "observation count" in q:
        platforms = df["PLATFORM_NUMBER"].nunique() if "PLATFORM_NUMBER" in df.columns else "N/A"
        return f"📊 **Active Observation Count**: **{len(df):,} observations** recorded across **{platforms} distinct ARGO floats**."

    # 6. Broad Semantic Fallback for any other ocean question
    return (
        f"🌊 **Oceanographic Insight on: '{question}'**\n\n"
        "In physical and chemical oceanography, marine processes are governed by the coupled dynamics of "
        "**Temperature**, **Salinity**, and **Pressure** (Depth):\n\n"
        "- **Thermal Energy**: Solar radiation heats the upper 200m (Epipelagic zone), while deep water remains cold (~1–4°C).\n"
        "- **Salinity & Density**: Dissolved salts determine seawater buoyancy. Dense water sinks in polar regions, driving global thermohaline circulation.\n"
        "- **Global Observation**: Autonomous ARGO floats continuously profile the interior ocean down to 2,000m to track planetary heat absorption, ocean acidification, and sea-level rise.\n\n"
        f"*(Currently analyzing {len(df):,} ARGO measurements across active ocean depths)*"
    )
