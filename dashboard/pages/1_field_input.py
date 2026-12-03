import streamlit as st
# Field Options for select boxes stored in ui_options.py to avoid circular imports
import ui_options

st.set_page_config(page_title="SOC Forecaster — Field Details", layout="wide")

LABELS = st.session_state.get("display_labels", {})


def lbl(key: str) -> str:
    """Returns the human-readable display label for a session/model key."""
    return LABELS.get(key, key)


def safe_index(options: list, key: str, default_idx: int = 0) -> int:
    """Finds the index of a previously saved value in `options`, or falls back safely."""
    val = saved.get(key)
    return options.index(val) if val in options else default_idx


# ---------------------------------------------------------------------------
# Page header & saved baseline payload
# ---------------------------------------------------------------------------
st.title("Step 1: Field & Baseline Management Details")
st.caption(
    "Enter your current field and site conditions. You will choose candidate practices "
    "to test on the next screen."
)

saved = st.session_state.get("field_payload", {})

# ---------------------------------------------------------------------------
# Baseline field, climate, and management form
# ---------------------------------------------------------------------------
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
        # Sand % is collected for soil texture completeness/validation alongside silt and clay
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
            options=ui_options.ROTATION_LEN_OPTIONS,
            index=safe_index(ui_options.ROTATION_LEN_OPTIONS, "crop_rotation_length"),
        )
        crop_rot_cat = st.selectbox(
            lbl("crop_rot_cat"),
            options=ui_options.CROP_ROT_CAT_OPTIONS,
            index=safe_index(ui_options.CROP_ROT_CAT_OPTIONS, "crop_rot_cat"),
        )
        cover_crop_type = st.selectbox(
            lbl("cover_crop_type"),
            options=ui_options.COVER_OPTIONS,
            index=safe_index(ui_options.COVER_OPTIONS, "cover_crop_type"),
        )
        cash_crop_ct = st.number_input(
            f"{lbl('cash_crop_ct')} in Rotation",
            min_value=1,
            max_value=10,
            value=int(saved.get("cash_crop_ct", 1)),
            step=1,
        )
        cover_crop_ct = st.number_input(
            f"{lbl('cover_crop_ct')} in Rotation",
            min_value=0,
            max_value=10,
            value=int(saved.get("cover_crop_ct", 0)),
            step=1,
        )
        perennial_crop_ct = st.number_input(
            f"{lbl('perennial_crop_ct')} in Rotation",
            min_value=0,
            max_value=10,
            value=int(saved.get("perennial_crop_ct", 0)),
            step=1,
        )
    with col_g:
        tillage_intensity = st.selectbox(
            lbl("tillage_intensity"),
            options=ui_options.TILLAGE_OPTIONS,
            index=safe_index(ui_options.TILLAGE_OPTIONS, "tillage_intensity"),
        )
        residue_management = st.selectbox(
            lbl("residue_management"),
            options=ui_options.RESIDUE_OPTIONS,
            index=safe_index(ui_options.RESIDUE_OPTIONS, "residue_management"),
        )
        fertilizer_type = st.selectbox(
            lbl("fertilizer_type"),
            options=ui_options.FERTILIZER_OPTIONS,
            index=safe_index(ui_options.FERTILIZER_OPTIONS, "fertilizer_type"),
        )
        irrigation_type = st.selectbox(
            lbl("irrigation_type"),
            options=ui_options.IRRIGATION_OPTIONS,
            index=safe_index(ui_options.IRRIGATION_OPTIONS, "irrigation_type"),
        )

    submitted = st.form_submit_button("Save & Choose Practices")

# ---------------------------------------------------------------------------
# Save baseline payload & route to Step 2
# ---------------------------------------------------------------------------
if submitted:
    # Surface a non-blocking warning if clay + sand + silt doesn't sum to 100%
    texture_sum = clay_pct + sand_pct + silt_pct
    if abs(texture_sum - 100.0) > 1e-6:
        st.session_state["texture_warning"] = (
            f"{lbl('clay_pct')} + {lbl('sand_pct')} + {lbl('silt_pct')} "
            f"equals {texture_sum:.2f}% (expected 100%)."
        )
    else:
        st.session_state.pop("texture_warning", None)

    # Clear previously queued scenarios so they don't mix with a new baseline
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
        "cash_crop_ct": cash_crop_ct,
        "cover_crop_type": cover_crop_type,
        "cover_crop_ct": cover_crop_ct,
        "perennial_crop_ct": perennial_crop_ct,
        "irrigation_type": irrigation_type,
    }
    st.session_state["field_submitted"] = True
    st.switch_page("pages/2_select_practices.py")