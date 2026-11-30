import streamlit as st

st.set_page_config(page_title="SOC Management Explorer", layout="wide")

# Shared human-readable labels for tables, charts, cards, and map popups
DISPLAY_LABELS = {
    "similarity_rank": "Similarity Rank",
    "similarity_pct": "Similarity Score (%)",
    "similarity_distance": "Feature Distance",
    "sitecode": "Site Code",
    "state_prov": "State / Province",
    "num_of_experiments": "Experiments Count",
    "site_latitude": "Latitude",
    "site_longitude": "Longitude",
    "site_mean_temp": "Mean Annual Temp (°C)",
    "site_precip": "Annual Precipitation (mm)",
    "site_elevation": "Elevation (m)",
    "median_sand_%": "Median Sand (%)",
    "median_silt_%": "Median Silt (%)",
    "median_clay_%": "Median Clay (%)",
    "median_bd_2mm": "Median Bulk Density (g/cm³)",
    "silt_pct": "Silt (%)",
    "clay_pct": "Clay (%)",
    "sand_pct": "Sand (%)",
    "soil_bd": "Soil Bulk Density (g/cm³)",
    "baseline_soc": "Current SOC (%)",
    "temp_c": "Avg. Annual Temp (°C)",
    "map_mm": "Annual Precipitation (mm)",
    "elevation_m": "Elevation (m)",
    "tillage_intensity": "Tillage Intensity",
    "crop_rotation_length": "Crop Rotation Length",
    "residue_management": "Residue Management",
    "cover_crop_type": "Cover Crop Type",
    "total_crops": "Total Crops",
    "fertilizer_type": "Fertilizer Type",
    "crop_rot_cat": "Crop Rotation Category",
}


def get_label(key: str) -> str:
    """Returns the human-readable label for a key, falling back to the raw key."""
    return DISPLAY_LABELS.get(key, key)


def format_df_labels(df):
    """Renames DataFrame columns using DISPLAY_LABELS."""
    return df.rename(columns={col: DISPLAY_LABELS.get(col, col) for col in df.columns})


# Make accessible across pages even if a page imports directly
st.session_state["display_labels"] = DISPLAY_LABELS

# Initialize baseline field inputs once in session_state
if "field_payload" not in st.session_state:
    st.session_state.field_payload = {
        "silt_pct": 35.0,
        "clay_pct": 25.0,
        "sand_pct": 40.0,
        "soil_bd": 1.0,
        "baseline_soc": 1.8,
        "temp_c": 15.0,
        "map_mm": 900.0,
        "elevation_m": 200.0,
        "tillage_intensity": "None",
        "crop_rotation_length": "Perennial or None",
        "residue_management": "None",
        "cover_crop_type": "None",
        "total_crops": 1,
        "fertilizer_type": "None",
        "crop_rot_cat": "Non-Perennial/Other",
    }

pg = st.navigation(
    [
        st.Page("./pages/0_about.py", title="0. About the Model", icon="ℹ️"),
        st.Page("./pages/1_field_input.py", title="1. Field & Practices", icon="🌱"),
        st.Page("./pages/2_select_practices.py", title="2. Select Scenario Practices", icon="⚙️"),
        st.Page("./pages/3_forecast_results.py", title="3. Forecast Results", icon="📊"),
        st.Page("./pages/4_sites_map.py", title="4. Similar Sites Map", icon="🗺️"),
    ]
)
pg.run()