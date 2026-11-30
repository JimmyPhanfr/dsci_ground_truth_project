import streamlit as st

st.set_page_config(page_title="SOC Forecaster — Field Details", layout="centered")


LABELS = st.session_state.get("display_labels", {})


def lbl(key: str) -> str:
    return LABELS.get(key, key)


st.title("Step 1: Field & Baseline Management Details")
st.caption("Enter your current field and site conditions. You will choose candidate practices to test on the next screen.")

saved = st.session_state.get("field_payload", {})


def safe_index(options: list, key: str, default_idx: int = 0) -> int:
    val = saved.get(key)
    return options.index(val) if val in options else default_idx


tillage_options = ["None", "Minimum", "Moderate", "Intense"]
rotation_len_options = ["Perennial or None", "1", "2", "3", "+4"]
residue_options = ["None", "Partial Removal", "Full Removal"]
cover_options = ["None", "Legume", "Non-Legume", "Mixed"]
fertilizer_options = ["None", "Organic", "Synthetic", "Both (Mixed)"]
crop_rot_cat_options = ["Non-Perennial/Other", "Perennial/Mixed"]

with st.form("field_test_form"):
    st.subheader("Soil & Field Details")
    col_a, col_b = st.columns(2)
    with col_a:
        silt_pct = st.number_input(
            lbl("silt_pct"),
            min_value=0.0,
            max_value=100.0,
            value=float(saved.get("silt_pct", 35.0)),
            step=0.01,
        )
        clay_pct = st.number_input(
            lbl("clay_pct"),
            min_value=0.0,
            max_value=100.0,
            value=float(saved.get("clay_pct", 25.0)),
            step=0.01,
        )
        sand_pct = st.number_input(
            lbl("sand_pct"),
            min_value=0.0,
            max_value=100.0,
            value=float(saved.get("sand_pct", 40.0)),
            step=0.01,
        )
    with col_b:
        soil_bd = st.number_input(
            lbl("soil_bd"),
            min_value=0.0,
            max_value=10.0,
            value=float(saved.get("soil_bd", 1.0)),
            step=0.01,
        )
        baseline_soc = st.number_input(
            lbl("baseline_soc"),
            min_value=0.0,
            max_value=25.0,
            value=float(saved.get("baseline_soc", 1.8)),
            step=0.01,
        )

    st.subheader("Site Conditions")
    col_c, col_d, col_e = st.columns(3)
    with col_c:
        temp_c = st.number_input(
            lbl("temp_c"),
            value=float(saved.get("temp_c", 15.0)),
            step=1.0,
        )
    with col_d:
        map_mm = st.number_input(
            lbl("map_mm"),
            min_value=0.0,
            value=float(saved.get("map_mm", 900.0)),
            step=1.0,
        )
    with col_e:
        elevation_m = st.number_input(
            lbl("elevation_m"),
            value=float(saved.get("elevation_m", 200.0)),
            step=1.0,
        )

    st.subheader("Current Practices")
    col_f, col_g = st.columns(2)
    with col_f:
        crop_rotation_length = st.selectbox(
            f"{lbl('crop_rotation_length')} (years)",
            options=rotation_len_options,
            index=safe_index(rotation_len_options, "crop_rotation_length"),
        )
        crop_rot_cat = st.selectbox(
            lbl("crop_rot_cat"),
            options=crop_rot_cat_options,
            index=safe_index(crop_rot_cat_options, "crop_rot_cat"),
        )
        cover_crop_type = st.selectbox(
            lbl("cover_crop_type"),
            options=cover_options,
            index=safe_index(cover_options, "cover_crop_type"),
        )
        total_crops = st.number_input(
            f"{lbl('total_crops')} in Rotation",
            min_value=1,
            max_value=10,
            value=int(saved.get("total_crops", 1)),
            step=1,
        )
    with col_g:
        tillage_intensity = st.selectbox(
            lbl("tillage_intensity"),
            options=tillage_options,
            index=safe_index(tillage_options, "tillage_intensity"),
        )
        residue_management = st.selectbox(
            lbl("residue_management"),
            options=residue_options,
            index=safe_index(residue_options, "residue_management"),
        )
        fertilizer_type = st.selectbox(
            lbl("fertilizer_type"),
            options=fertilizer_options,
            index=safe_index(fertilizer_options, "fertilizer_type"),
        )

    submitted = st.form_submit_button("Save & Choose Practices")

if submitted:
    texture_sum = clay_pct + sand_pct + silt_pct
    if abs(texture_sum - 100.0) > 1e-6:
        st.session_state["texture_warning"] = (
            f"{lbl('clay_pct')} + {lbl('sand_pct')} + {lbl('silt_pct')} "
            f"equals {texture_sum:.2f}% (expected 100%)."
        )
    else:
        st.session_state.pop("texture_warning", None)

    if st.session_state.get("custom_scenarios"):
        st.session_state["custom_scenarios"] = []
        st.session_state["scenarios_cleared_notice"] = True

    st.session_state["field_payload"] = {
        "soil_bd": soil_bd,
        "clay_pct": clay_pct,
        "sand_pct": sand_pct,
        "silt_pct": silt_pct,
        "baseline_soc": baseline_soc,
        "temp_c": temp_c,
        "map_mm": map_mm,
        "elevation_m": elevation_m,
        "tillage_intensity": tillage_intensity,
        "crop_rotation_length": crop_rotation_length,
        "crop_rot_cat": crop_rot_cat,
        "residue_management": residue_management,
        "fertilizer_type": fertilizer_type,
        "total_crops": total_crops,
        "cover_crop_type": cover_crop_type,
    }
    st.session_state["field_submitted"] = True
    st.switch_page("pages/2_select_practices.py")