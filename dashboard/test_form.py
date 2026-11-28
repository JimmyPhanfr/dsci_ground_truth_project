import streamlit as st
import pandas as pd

st.set_page_config(page_title="SOC Form Test App", layout="centered")
st.title("Field & Management Input Test")
st.caption("Minimal prototype to test form inputs and output display before connecting the trained model.")

with st.form("field_test_form"):
    st.subheader("Soil & Field Details")
    col_a, col_b = st.columns(2)
    with col_a:
        silt_pct = st.number_input("Silt (%)", min_value=0.0, max_value=100.0, value=35.0, step=0.01)
        clay_pct = st.number_input("Clay (%)", min_value=0.0, max_value=100.0, value=25.0, step=0.01)
        sand_pct = st.number_input("Sand (%)", min_value=0.0, max_value=100.0, value=40.0, step=0.01)
    with col_b:
        soil_bd = st.number_input("Soil Fine Earth Bulk Density", min_value=0.0, max_value=10.0, value=1.0, step=0.01)
        baseline_soc = st.number_input("Current SOC (%)", min_value=0.0, max_value=25.0, value=1.8, step=0.01)

    st.subheader("Site Conditions")
    col_c, col_d, col_e = st.columns(3)
    with col_c:
        mat_c = st.number_input("Avg. Annual Temp (°C)", value=15.0, step=1.0)
    with col_d:
        map_mm = st.number_input("Avg. Annual Precip. (mm)", min_value=0.0, value=900.0, step=1.0)
    with col_e:
        elevation_m = st.number_input("Elevation (m)", value=200.0, step=1.0)

    st.subheader("Current & Candidate Practices")
    tillage_intensity = st.selectbox(
        "Tillage Intensity",
        options=["None", "Minimum", "Moderate", "Intense"],
        index=0,
    )
    crop_rotation_length = st.selectbox(
        "Crop Rotation Length (years)",
        options=["Perennial or None", "1", "2", "3", "+4"],
        index=0,
    )
    residue_management = st.selectbox(
        "Residue Management",
        options=["None", "Partial Removal", "Full Removal"],
        index=0,
    )
    cover_crop_type = st.selectbox(
        "Cover Crop Type",
        options=["None", "Legume", "Non-Legume", "Mixed"],
        index=0,
    )
    total_crops = st.number_input("Total Number of Crops (includes cover, cash, and perennial) in Rotation", min_value=1, max_value=10, value=1, step=1)
    has_perennial_crop_rot = st.checkbox("Has Perennial Crop Rotation?", value=False)
    has_organic_amendment = st.checkbox("Has Organic Amendment(Fertilizer)?", value=False)
    has_synthetic_fertilizer = st.checkbox("Has Synthetic Fertilizer?", value=False)

    submitted = st.form_submit_button("Preview Inputs")

if submitted:
    texture_sum = clay_pct + sand_pct + silt_pct
    if abs(texture_sum - 100.0) > 1e-6:
        st.warning(f"Clay + Sand + Silt equals {texture_sum:.2f}% (expected 100%). Check your texture inputs before running real inference.")

    st.success("Form submitted successfully.")
    st.subheader("Captured Payload")
    payload = {
        "soil_bd": soil_bd,
        "clay_pct": clay_pct,
        "sand_pct": sand_pct,
        "silt_pct": silt_pct,
        "baseline_soc": baseline_soc,
        "mat_c": mat_c,
        "map_mm": map_mm,
        "elevation_m": elevation_m,
        "tillage_intensity": tillage_intensity if tillage_intensity else "None",
        "crop_rotation_length": crop_rotation_length if crop_rotation_length else "Perennial or None",
        "has_perennial_crop_rot": has_perennial_crop_rot,
        "residue_management": residue_management,
        "has_organic_amendment": has_organic_amendment,
        "has_synthetic_fertilizer": has_synthetic_fertilizer,
        "total_crops": total_crops,
        "cover_crop_type": cover_crop_type if cover_crop_type else "None",
    }
    st.dataframe(pd.DataFrame([payload]), use_container_width=True)

    # Placeholder output to verify rendering
    dummy_delta_soc = round(0.15 + (0.05 if tillage_intensity == "Cover Cropping" else 0.0), 3)
    st.metric(label=f"Dummy ΔSOC Preview ({tillage_intensity})", value=f"+{dummy_delta_soc} %")