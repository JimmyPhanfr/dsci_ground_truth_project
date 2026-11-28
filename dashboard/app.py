import streamlit as st

st.set_page_config(page_title="SOC Management Explorer", layout="wide")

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