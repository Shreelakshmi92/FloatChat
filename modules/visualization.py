import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from modules.preprocessing import calculate_density

OCEAN_COLORS = {
    "Indian Ocean": "#00d2ff",      # Vivid Cyan
    "North Atlantic": "#ff6b6b",    # Vibrant Coral
    "South Atlantic": "#20c997",    # Mint Emerald
    "North Pacific": "#ffd166",     # Golden Amber
    "South Pacific": "#da77f2",     # Electric Orchid
    "Southern Ocean": "#4dabf7",    # Glacier Ice Blue
    "Arctic Ocean": "#adb5bd"       # Polar Silver
}

THEME_PALETTES = {
    "🌌 Midnight Dark (Abyss)": {
        "paper": "rgba(4, 12, 24, 0.98)",
        "plot": "rgba(2, 6, 15, 0.99)",
        "grid": "rgba(0, 240, 255, 0.12)",
        "accent": "#00f0ff",
        "ocean_map": "#020814",
        "land_map": "#081b33",
        "coastline": "#00f0ff"
    },
    "🌊 Deep Ocean Blue": {
        "paper": "rgba(7, 22, 42, 0.95)",
        "plot": "rgba(4, 15, 30, 0.98)",
        "grid": "rgba(56, 189, 248, 0.12)",
        "accent": "#38bdf8",
        "ocean_map": "#041326",
        "land_map": "#0c2340",
        "coastline": "#38bdf8"
    },
    "✨ Bioluminescent Night": {
        "paper": "rgba(10, 11, 35, 0.98)",
        "plot": "rgba(5, 5, 20, 0.99)",
        "grid": "rgba(168, 85, 247, 0.15)",
        "accent": "#c084fc",
        "ocean_map": "#06061a",
        "land_map": "#15163e",
        "coastline": "#a855f7"
    }
}

CURRENT_THEME = "🌌 Midnight Dark (Abyss)"


def set_active_theme(theme_name):
    """Sets the active theme for all Plotly oceanographic visualizations."""
    global CURRENT_THEME
    if theme_name in THEME_PALETTES:
        CURRENT_THEME = theme_name


def prepare_data(data):
    """Ensures input is a clean pandas DataFrame."""
    if hasattr(data, "to_dataframe"):
        return data.to_dataframe().reset_index()
    return data.copy() if isinstance(data, pd.DataFrame) else pd.DataFrame(data)


def apply_ocean_theme(fig, title="", theme_name=None):
    """Applies night dark / deep ocean styling to any Plotly figure."""
    t_name = theme_name if theme_name in THEME_PALETTES else CURRENT_THEME
    palette = THEME_PALETTES.get(t_name, THEME_PALETTES["🌌 Midnight Dark (Abyss)"])

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=palette["paper"],
        plot_bgcolor=palette["plot"],
        font=dict(color="#e2f1ff", family="Inter, sans-serif"),
        title=dict(text=title, font=dict(color=palette["accent"], size=15, weight="bold")),
        xaxis=dict(gridcolor=palette["grid"], zerolinecolor="rgba(56, 189, 248, 0.25)", tickfont=dict(color="#94a3b8")),
        yaxis=dict(gridcolor=palette["grid"], zerolinecolor="rgba(56, 189, 248, 0.25)", tickfont=dict(color="#94a3b8")),
        legend=dict(
            bgcolor="rgba(3, 10, 20, 0.88)",
            bordercolor=palette["grid"],
            borderwidth=1,
            font=dict(color="#e2f1ff")
        ),
        margin=dict(l=60, r=40, t=55, b=50)
    )
    return fig


def temperature_graph(df, ocean_name="Ocean", show_zones=True):
    """
    Oceanographic Temperature vs Depth profile with deep ocean theme.
    """
    df = prepare_data(df).dropna(subset=["TEMP", "PRES"])
    if df.empty:
        return apply_ocean_theme(go.Figure(), "No Temperature Data Available")

    sample_df = df.sample(min(len(df), 4000), random_state=42)
    fig = go.Figure()

    # Scatter points with ocean cyan glow
    fig.add_trace(go.Scatter(
        x=sample_df["TEMP"],
        y=sample_df["PRES"],
        mode="markers",
        marker=dict(size=4, color="#38bdf8", opacity=0.32),
        name="Observations",
        hoverinfo="text",
        text=[f"Temp: {t:.2f} °C<br>Depth: {p:.1f} dbar" for t, p in zip(sample_df["TEMP"], sample_df["PRES"])]
    ))

    # Calculate binned mean profile
    df_calc = df.copy()
    df_calc["PRES_BIN"] = (df_calc["PRES"] // 25) * 25 + 12.5
    mean_profile = df_calc.groupby("PRES_BIN", observed=False)[["TEMP", "PRES"]].mean().dropna().sort_values("PRES")

    if not mean_profile.empty:
        fig.add_trace(go.Scatter(
            x=mean_profile["TEMP"],
            y=mean_profile["PRES"],
            mode="lines",
            line=dict(color="#ff4d6d", width=3.5),
            name="Mean Profile"
        ))

    max_p = max(df["PRES"].max(), 500)
    shapes = []
    if show_zones:
        # Epipelagic (0-200m)
        shapes.append(dict(
            type="rect", xref="paper", yref="y",
            x0=0, x1=1, y0=0, y1=min(200, max_p),
            fillcolor="rgba(56, 189, 248, 0.08)", line_width=0, layer="below"
        ))
        # Mesopelagic (200-1000m)
        if max_p > 200:
            shapes.append(dict(
                type="rect", xref="paper", yref="y",
                x0=0, x1=1, y0=200, y1=min(1000, max_p),
                fillcolor="rgba(14, 116, 144, 0.14)", line_width=0, layer="below"
            ))
        # Bathypelagic (>1000m)
        if max_p > 1000:
            shapes.append(dict(
                type="rect", xref="paper", yref="y",
                x0=0, x1=1, y0=1000, y1=max_p,
                fillcolor="rgba(79, 70, 229, 0.16)", line_width=0, layer="below"
            ))

    fig = apply_ocean_theme(fig, f"🌡️ Temperature vs Depth Profile ({ocean_name})")
    fig.update_layout(
        xaxis=dict(title="Temperature (°C)", zeroline=False),
        yaxis=dict(title="Pressure / Depth (dbar)", autorange="reversed", zeroline=False),
        shapes=shapes,
        legend=dict(x=0.02, y=0.05),
        hovermode="closest"
    )

    return fig


def salinity_graph(df, ocean_name="Ocean", show_zones=True):
    """
    Oceanographic Salinity vs Depth profile with deep ocean theme.
    """
    df = prepare_data(df).dropna(subset=["PSAL", "PRES"])
    if df.empty:
        return apply_ocean_theme(go.Figure(), "No Salinity Data Available")

    sample_df = df.sample(min(len(df), 4000), random_state=42)
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=sample_df["PSAL"],
        y=sample_df["PRES"],
        mode="markers",
        marker=dict(size=4, color="#10b981", opacity=0.35),
        name="Observations",
        hoverinfo="text",
        text=[f"Salinity: {s:.2f} PSU<br>Depth: {p:.1f} dbar" for s, p in zip(sample_df["PSAL"], sample_df["PRES"])]
    ))

    df_calc = df.copy()
    df_calc["PRES_BIN"] = (df_calc["PRES"] // 25) * 25 + 12.5
    mean_profile = df_calc.groupby("PRES_BIN", observed=False)[["PSAL", "PRES"]].mean().dropna().sort_values("PRES")

    if not mean_profile.empty:
        fig.add_trace(go.Scatter(
            x=mean_profile["PSAL"],
            y=mean_profile["PRES"],
            mode="lines",
            line=dict(color="#06d6a0", width=3.5),
            name="Mean Halocline"
        ))

    max_p = max(df["PRES"].max(), 500)
    shapes = []
    if show_zones:
        shapes.append(dict(
            type="rect", xref="paper", yref="y",
            x0=0, x1=1, y0=0, y1=min(200, max_p),
            fillcolor="rgba(16, 185, 129, 0.08)", line_width=0, layer="below"
        ))
        if max_p > 200:
            shapes.append(dict(
                type="rect", xref="paper", yref="y",
                x0=0, x1=1, y0=200, y1=min(1000, max_p),
                fillcolor="rgba(14, 116, 144, 0.14)", line_width=0, layer="below"
            ))

    fig = apply_ocean_theme(fig, f"🧂 Salinity vs Depth Profile ({ocean_name})")
    fig.update_layout(
        xaxis=dict(title="Practical Salinity (PSU)", zeroline=False),
        yaxis=dict(title="Pressure / Depth (dbar)", autorange="reversed", zeroline=False),
        shapes=shapes,
        legend=dict(x=0.02, y=0.05),
        hovermode="closest"
    )

    return fig


def ts_diagram(df, ocean_name="Ocean"):
    """
    Temperature-Salinity (T-S) Diagram with Potential Density isopycnals.
    """
    df = prepare_data(df).dropna(subset=["TEMP", "PSAL", "PRES"])
    if df.empty:
        return apply_ocean_theme(go.Figure(), "No Data for T-S Diagram")

    sample_df = df.sample(min(len(df), 4000), random_state=42)

    s_min = max(28.0, df["PSAL"].min() - 0.5)
    s_max = min(40.0, df["PSAL"].max() + 0.5)
    t_min = max(-3.0, df["TEMP"].min() - 1.0)
    t_max = min(35.0, df["TEMP"].max() + 1.0)

    s_grid = np.linspace(s_min, s_max, 50)
    t_grid = np.linspace(t_min, t_max, 50)
    S_mesh, T_mesh = np.meshgrid(s_grid, t_grid)
    sigma_mesh = calculate_density(T_mesh, S_mesh)

    fig = go.Figure()

    # Isopycnal background contour lines in cyan
    fig.add_trace(go.Contour(
        x=s_grid,
        y=t_grid,
        z=sigma_mesh,
        contours=dict(
            coloring="none",
            showlabels=True,
            labelfont=dict(size=10, color="#7dd3fc"),
            start=22.0,
            end=29.0,
            size=0.5
        ),
        line=dict(color="rgba(56, 189, 248, 0.35)", width=1),
        showscale=False,
        hoverinfo="skip",
        name="Isopycnals (σθ)"
    ))

    # Scatter points colored by Depth (PRES) with vivid turbo/plasma palette
    fig.add_trace(go.Scatter(
        x=sample_df["PSAL"],
        y=sample_df["TEMP"],
        mode="markers",
        marker=dict(
            size=4.5,
            color=sample_df["PRES"],
            colorscale="Plasma",
            colorbar=dict(
                title=dict(text="Depth (dbar)", font=dict(color="#e2f1ff")),
                tickfont=dict(color="#94a3b8"),
                len=0.75,
                y=0.5
            ),
            opacity=0.65,
            showscale=True
        ),
        name="Observations",
        hoverinfo="text",
        text=[
            f"Salinity: {s:.2f} PSU<br>Temp: {t:.2f} °C<br>Depth: {p:.0f} dbar<br>Density: {d:.2f} kg/m³"
            for s, t, p, d in zip(
                sample_df["PSAL"],
                sample_df["TEMP"],
                sample_df["PRES"],
                sample_df["SIGMA_THETA"] if "SIGMA_THETA" in sample_df.columns else [0]*len(sample_df)
            )
        ]
    ))

    fig = apply_ocean_theme(fig, f"🧬 Temperature-Salinity (T-S) Fingerprint ({ocean_name})")
    fig.update_layout(
        xaxis=dict(title="Practical Salinity (PSU)", range=[s_min, s_max]),
        yaxis=dict(title="Temperature (°C)", range=[t_min, t_max]),
        hovermode="closest"
    )

    return fig


def argo_map(df, color_by="TEMP", title="ARGO Observation Locations"):
    """
    Enhanced Deep Ocean Map showing ARGO float locations worldwide.
    """
    df = prepare_data(df).dropna(subset=["LATITUDE", "LONGITUDE"])
    if df.empty:
        return apply_ocean_theme(go.Figure(), "No Geographic Data Available")

    if "PLATFORM_NUMBER" in df.columns and "CYCLE_NUMBER" in df.columns:
        profile_df = df.drop_duplicates(subset=["PLATFORM_NUMBER", "CYCLE_NUMBER"]).copy()
    else:
        profile_df = df.copy()

    sample_df = profile_df.sample(min(len(profile_df), 3500), random_state=42)

    if color_by == "OCEAN" and "OCEAN" in sample_df.columns:
        fig = px.scatter_geo(
            sample_df,
            lat="LATITUDE",
            lon="LONGITUDE",
            color="OCEAN",
            color_discrete_map=OCEAN_COLORS,
            hover_name="OCEAN",
            hover_data={
                "LATITUDE": ":.2f",
                "LONGITUDE": ":.2f",
                "TEMP": ":.2f °C",
                "PSAL": ":.2f PSU",
                "PLATFORM_NUMBER": True
            },
            title=title
        )
    else:
        colorscale = "Turbo" if color_by == "TEMP" else "Viridis"
        label = "Temperature (°C)" if color_by == "TEMP" else "Salinity (PSU)"
        fig = px.scatter_geo(
            sample_df,
            lat="LATITUDE",
            lon="LONGITUDE",
            color=color_by if color_by in sample_df.columns else "TEMP",
            color_continuous_scale=colorscale,
            labels={color_by: label},
            hover_data={
                "LATITUDE": ":.2f",
                "LONGITUDE": ":.2f",
                "TEMP": ":.2f °C",
                "PSAL": ":.2f PSU",
                "PLATFORM_NUMBER": True
            },
            title=f"{title} (Colored by {label})"
        )

    # Deep Ocean Cartography Styling
    palette = THEME_PALETTES.get(CURRENT_THEME, THEME_PALETTES["🌌 Midnight Dark (Abyss)"])
    fig.update_geos(
        projection_type="natural earth",
        showcoastlines=True,
        coastlinecolor=palette["coastline"],
        showland=True,
        landcolor=palette["land_map"],
        showocean=True,
        oceancolor=palette["ocean_map"],
        bgcolor=palette["paper"],
        showlakes=False
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=palette["paper"],
        plot_bgcolor=palette["paper"],
        font=dict(color="#e2f1ff", family="Inter, sans-serif"),
        title=dict(font=dict(color=palette["accent"], size=15, weight="bold")),
        margin=dict(l=20, r=20, t=50, b=20)
    )

    return fig


def ocean_comparison_temp_chart(df_all, selected_oceans=None):
    """
    Overlaid Temperature vs Depth profile curves for all selected oceans.
    """
    if df_all.empty or "OCEAN" not in df_all.columns:
        return apply_ocean_theme(go.Figure(), "No Multi-Ocean Data for Comparison")

    if selected_oceans is None:
        selected_oceans = list(df_all["OCEAN"].unique())

    fig = go.Figure()

    for ocean in selected_oceans:
        ocean_df = df_all[df_all["OCEAN"] == ocean].dropna(subset=["TEMP", "PRES"])
        if ocean_df.empty:
            continue

        ocean_df = ocean_df.copy()
        ocean_df["PRES_BIN"] = (ocean_df["PRES"] // 25) * 25 + 12.5
        binned = ocean_df.groupby("PRES_BIN", observed=False)[["TEMP", "PRES"]].mean().dropna().sort_values("PRES")

        color = OCEAN_COLORS.get(ocean, "#38bdf8")

        fig.add_trace(go.Scatter(
            x=binned["TEMP"],
            y=binned["PRES"],
            mode="lines+markers",
            name=ocean,
            line=dict(color=color, width=3.2),
            marker=dict(size=4),
            hoverinfo="text",
            text=[f"{ocean}<br>Temp: {t:.2f} °C<br>Depth: {p:.0f} dbar" for t, p in zip(binned["TEMP"], binned["PRES"])]
        ))

    fig = apply_ocean_theme(fig, "⚖️ Ocean Basin Comparison: Temperature Profiles")
    fig.update_layout(
        xaxis=dict(title="Temperature (°C)", zeroline=False),
        yaxis=dict(title="Pressure / Depth (dbar)", autorange="reversed", zeroline=False),
        legend=dict(x=0.72, y=0.95),
        hovermode="closest"
    )

    return fig


def ocean_comparison_sal_chart(df_all, selected_oceans=None):
    """
    Overlaid Salinity vs Depth profile curves for all selected oceans.
    """
    if df_all.empty or "OCEAN" not in df_all.columns:
        return apply_ocean_theme(go.Figure(), "No Multi-Ocean Data for Comparison")

    if selected_oceans is None:
        selected_oceans = list(df_all["OCEAN"].unique())

    fig = go.Figure()

    for ocean in selected_oceans:
        ocean_df = df_all[df_all["OCEAN"] == ocean].dropna(subset=["PSAL", "PRES"])
        if ocean_df.empty:
            continue

        ocean_df = ocean_df.copy()
        ocean_df["PRES_BIN"] = (ocean_df["PRES"] // 25) * 25 + 12.5
        binned = ocean_df.groupby("PRES_BIN", observed=False)[["PSAL", "PRES"]].mean().dropna().sort_values("PRES")

        color = OCEAN_COLORS.get(ocean, "#38bdf8")

        fig.add_trace(go.Scatter(
            x=binned["PSAL"],
            y=binned["PRES"],
            mode="lines+markers",
            name=ocean,
            line=dict(color=color, width=3.2),
            marker=dict(size=4),
            hoverinfo="text",
            text=[f"{ocean}<br>Salinity: {s:.2f} PSU<br>Depth: {p:.0f} dbar" for s, p in zip(binned["PSAL"], binned["PRES"])]
        ))

    fig = apply_ocean_theme(fig, "⚖️ Ocean Basin Comparison: Salinity Profiles (Halocline)")
    fig.update_layout(
        xaxis=dict(title="Practical Salinity (PSU)", zeroline=False),
        yaxis=dict(title="Pressure / Depth (dbar)", autorange="reversed", zeroline=False),
        legend=dict(x=0.03, y=0.05),
        hovermode="closest"
    )

    return fig


def ocean_comparison_ts_chart(df_all, selected_oceans=None):
    """
    Multi-Ocean Temperature-Salinity diagram overlay showing water masses across basins.
    """
    if df_all.empty or "OCEAN" not in df_all.columns:
        return apply_ocean_theme(go.Figure(), "No Multi-Ocean Data for T-S Comparison")

    if selected_oceans is None:
        selected_oceans = list(df_all["OCEAN"].unique())

    fig = go.Figure()

    # Isopycnal background contour curves in glowing cyan
    s_grid = np.linspace(32.0, 38.0, 50)
    t_grid = np.linspace(-2.0, 32.0, 50)
    S_mesh, T_mesh = np.meshgrid(s_grid, t_grid)
    sigma_mesh = calculate_density(T_mesh, S_mesh)

    fig.add_trace(go.Contour(
        x=s_grid,
        y=t_grid,
        z=sigma_mesh,
        contours=dict(coloring="none", showlabels=True, start=22.0, end=29.0, size=0.5),
        line=dict(color="rgba(56, 189, 248, 0.35)", width=1),
        showscale=False,
        hoverinfo="skip",
        name="Isopycnals (σθ)"
    ))

    for ocean in selected_oceans:
        ocean_df = df_all[df_all["OCEAN"] == ocean].dropna(subset=["TEMP", "PSAL"])
        if ocean_df.empty:
            continue

        sample_df = ocean_df.sample(min(len(ocean_df), 1200), random_state=42)
        color = OCEAN_COLORS.get(ocean, "#38bdf8")

        fig.add_trace(go.Scatter(
            x=sample_df["PSAL"],
            y=sample_df["TEMP"],
            mode="markers",
            name=ocean,
            marker=dict(size=4.5, color=color, opacity=0.55),
            hoverinfo="text",
            text=[f"{ocean}<br>Salinity: {s:.2f} PSU<br>Temp: {t:.2f} °C" for s, t in zip(sample_df["PSAL"], sample_df["TEMP"])]
        ))

    fig = apply_ocean_theme(fig, "🧬 Multi-Ocean T-S Fingerprint Overlay (Water Masses)")
    fig.update_layout(
        xaxis=dict(title="Practical Salinity (PSU)", range=[32.0, 38.0]),
        yaxis=dict(title="Temperature (°C)", range=[-2.0, 32.0]),
        legend=dict(x=0.02, y=0.98),
        hovermode="closest"
    )

    return fig


def ocean_comparison_bar_chart(summary_df, metric="Surface Temp (°C)"):
    """
    Bar chart comparing key ocean metrics across ocean basins.
    """
    if summary_df.empty or metric not in summary_df.columns:
        return go.Figure()

    fig = px.bar(
        summary_df,
        x="Ocean Basin",
        y=metric,
        color="Ocean Basin",
        color_discrete_map=OCEAN_COLORS,
        text=metric,
        title=f"📊 Ocean Basin Comparison: {metric}"
    )

    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    fig = apply_ocean_theme(fig, f"📊 Ocean Comparison: {metric}")
    fig.update_layout(
        showlegend=False,
        yaxis=dict(title=metric),
        margin=dict(l=40, r=40, t=55, b=50)
    )

    return fig


def thermocline_gradient_chart(df, ocean_name="Ocean"):
    """
    Displays vertical temperature gradient (|dT/dz| in °C per 100m)
    to visually identify the thermocline depth.
    """
    df = prepare_data(df).dropna(subset=["TEMP", "PRES"])
    if df.empty or len(df) < 20:
        return apply_ocean_theme(go.Figure(), "Insufficient Data for Thermocline Gradient")

    df_calc = df.copy()
    df_calc["PRES_BIN"] = (df_calc["PRES"] // 20) * 20 + 10
    binned = df_calc.groupby("PRES_BIN", observed=False)[["TEMP", "PRES"]].mean().dropna().sort_values("PRES")

    if len(binned) < 4:
        return apply_ocean_theme(go.Figure(), "Insufficient Depth Levels")

    dz = np.gradient(binned["PRES"].values)
    dt = np.gradient(binned["TEMP"].values)
    gradient = np.abs(dt / dz) * 100.0

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=gradient,
        y=binned["PRES"],
        mode="lines+markers",
        line=dict(color="#f59e0b", width=3),
        marker=dict(size=5, color="#fbbf24"),
        fill="tozerox",
        fillcolor="rgba(245, 158, 11, 0.2)",
        name="|dT/dz|"
    ))

    max_idx = np.argmax(gradient)
    peak_depth = binned["PRES"].iloc[max_idx]
    peak_grad = gradient[max_idx]

    fig.add_annotation(
        x=peak_grad,
        y=peak_depth,
        text=f"Core Thermocline (~{peak_depth:.0f}m)",
        showarrow=True,
        arrowhead=2,
        arrowcolor="#f43f5e",
        font=dict(color="#f43f5e", size=12, family="Inter, sans-serif")
    )

    fig = apply_ocean_theme(fig, f"📉 Thermocline Gradient Rate (|dT/dz| per 100m) - {ocean_name}")
    fig.update_layout(
        xaxis=dict(title="Temperature Gradient Magnitude (°C / 100m)", zeroline=False),
        yaxis=dict(title="Depth (dbar)", autorange="reversed", zeroline=False)
    )

    return fig
