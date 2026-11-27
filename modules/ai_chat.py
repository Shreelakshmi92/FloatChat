import os
from dotenv import load_dotenv
from google import genai
from modules.chatbot import get_chatbot_response
from modules.argo_data import get_ocean_comparison_summary

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = None
if api_key and not api_key.startswith("your_"):
    try:
        client = genai.Client(api_key=api_key)
    except Exception as e:
        print(f"GenAI Client initialization notice: {e}")
        client = None

# Candidate models in order of priority (handles deprecations automatically)
CANDIDATE_MODELS = ["gemini-3.6-flash", "gemini-3.8-flash", "gemini-2.0-flash"]


def get_ai_response(question, df, ocean_name="Ocean"):
    """
    Generates intelligent, comprehensive, and grounded responses to ANY
    ocean-related term, question, or phenomenon.
    Connects to Gemini API with automatic candidate model failover,
    and seamlessly falls back to the rich offline oceanographic engine if offline.
    """
    if df is None or df.empty:
        from modules.argo_data import load_multi_ocean_archive
        df = load_multi_ocean_archive()

    # 1. Prepare detailed multi-level oceanographic session statistics
    obs_count = len(df)
    mean_temp = df["TEMP"].mean() if "TEMP" in df.columns else float("nan")
    min_temp = df["TEMP"].min() if "TEMP" in df.columns else float("nan")
    max_temp = df["TEMP"].max() if "TEMP" in df.columns else float("nan")
    mean_sal = df["PSAL"].mean() if "PSAL" in df.columns else float("nan")
    min_sal = df["PSAL"].min() if "PSAL" in df.columns else float("nan")
    max_sal = df["PSAL"].max() if "PSAL" in df.columns else float("nan")
    max_pres = df["PRES"].max() if "PRES" in df.columns else float("nan")
    min_pres = df["PRES"].min() if "PRES" in df.columns else float("nan")

    # Layer breakdowns
    surface_df = df[df["PRES"] <= 50]
    thermocline_df = df[(df["PRES"] > 100) & (df["PRES"] <= 500)]
    deep_df = df[df["PRES"] >= 800]

    surf_temp = surface_df["TEMP"].mean() if not surface_df.empty else mean_temp
    surf_sal = surface_df["PSAL"].mean() if not surface_df.empty else mean_sal
    deep_temp = deep_df["TEMP"].mean() if not deep_df.empty else min_temp
    deep_sal = deep_df["PSAL"].mean() if not deep_df.empty else mean_sal

    # Multi-ocean summary stats if dataset spans multiple basins
    multi_ocean_text = ""
    if "OCEAN" in df.columns and df["OCEAN"].nunique() > 1:
        comp_df = get_ocean_comparison_summary(df)
        multi_ocean_text = "\nMULTI-OCEAN BASIN COMPARISON STATS:\n" + comp_df.to_string(index=False)

    data_summary = f"""
    ACTIVE REGION / BASIN: {ocean_name}
    TOTAL ARGO OBSERVATIONS: {obs_count:,}
    DEPTH RANGE: {min_pres:.1f} to {max_pres:.1f} dbar (~meters)
    SURFACE LAYER (0-50m): Temp = {surf_temp:.2f} °C, Salinity = {surf_sal:.2f} PSU
    THERMOCLINE LAYER (100-500m): Mean Temp = {thermocline_df['TEMP'].mean():.2f} °C
    DEEP WATER (>800m): Temp = {deep_temp:.2f} °C, Salinity = {deep_sal:.2f} PSU
    OVERALL WATER COLUMN: Mean Temp = {mean_temp:.2f} °C, Mean Salinity = {mean_sal:.2f} PSU
    {multi_ocean_text}
    """

    prompt = f"""
    You are FloatChat AI, an expert oceanographer and marine intelligence assistant.
    
    The user can ask about ANY ocean-related topic, concept, question, or term across:
    - Physical Oceanography (Thermocline, Halocline, Pycnocline, Isopycnals, Mixed Layer Depth, Stratification)
    - Ocean Currents & Dynamics (AMOC, Coriolis Effect, Ocean Gyres, Upwelling, Downwelling, Ekman Transport)
    - Climate & Atmosphere Interaction (El Niño, La Niña, Indian Ocean Dipole, Monsoons, Ocean Heat Content)
    - Seawater Properties & Physics (Salinity in PSU, Density, Hydrostatic Pressure, Sound Velocity/SOFAR Channel)
    - Marine Geology & Deep Sea (Hydrothermal Vents, Mid-Ocean Ridges, Abyssal Plains, Marine Snow, Tsunamis)
    - ARGO Autonomous Floats & CTD Sensors
    
    Answer the user's question with scientific accuracy, clarity, and engaging structure.
    Use markdown formatting (bullet points, bold text, and tables where helpful).
    If the question relates to the active session data or ocean comparison, incorporate the ground truth data points below.
    
    ACTIVE ARGO OBSERVATIONAL DATA:
    {data_summary}
    
    USER QUESTION:
    {question}
    """

    # If client is available, attempt generation across candidate models
    if client:
        for model_name in CANDIDATE_MODELS:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )
                if response and response.text:
                    return response.text
            except Exception as e:
                # If error is model-specific (e.g. 404), try next candidate
                print(f"Model {model_name} invocation note: {e}")
                continue

    # Graceful fallback to the expanded oceanographic knowledge engine
    return get_chatbot_response(question, df)
