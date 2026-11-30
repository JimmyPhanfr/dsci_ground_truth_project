import streamlit as st
import pandas as pd

st.set_page_config(page_title="SOC Forecaster — Build Scenarios", layout="wide")
st.title("Step 2: Build Custom Management Scenarios")

if "field_payload" not in st.session_state:
    st.warning("No field details found yet. Please fill out Step 1 first.")
    if st.button("Go to Field Details"):
        st.switch_page("pages/1_field_input.py")
    st.stop()

if st.session_state.pop("scenarios_cleared_notice", False):
    st.info("Baseline field details were updated, so previously queued scenarios were cleared. Build your scenarios below.")

base = st.session_state["field_payload"]

if "texture_warning" in st.session_state:
    st.warning(f"{st.session_state['texture_warning']} Verify before running model inference.")

if "custom_scenarios" not in st.session_state:
    st.session_state["custom_scenarios"] = []

# Display baseline field & soil profile in card format
with st.container(border=True):
    header_col, btn_col = st.columns([4, 1])
    with header_col:
        st.subheader("Saved Baseline Field & Soil Profile")
        st.caption("Reference values carried into every candidate scenario you build below.")
    with btn_col:
        if st.button("✏️ Edit Details", use_container_width=True):
            st.switch_page("pages/1_field_input.py")

    st.divider()

    soil_col, site_col, prac_col = st.columns(3)

    with soil_col:
        st.markdown("**Soil Properties**")
        st.markdown(f"- **Current SOC:** {base['baseline_soc']:.2f}%")
        st.markdown(f"- **Bulk Density:** {base['soil_bd']:.2f} g/cm³")
        st.markdown(
            f"- **Texture (Clay / Silt / Sand):** "
            f"{base['clay_pct']:.1f}% / {base['silt_pct']:.1f}% / {base['sand_pct']:.1f}%"
        )

    with site_col:
        st.markdown("**Site & Climate**")
        st.markdown(f"- **Avg. Annual Temp:** {base['temp_c']:.1f} °C")
        st.markdown(f"- **Avg. Annual Precip.:** {base['map_mm']:.0f} mm")
        st.markdown(f"- **Elevation:** {base['elevation_m']:.0f} m")

    with prac_col:
        st.markdown("**Current Practices**")
        st.markdown(f"- **Tillage:** {base['tillage_intensity']}")
        st.markdown(f"- **Cover Crop:** {base['cover_crop_type']}")
        st.markdown(
            f"- **Rotation:** {base['crop_rotation_length']} yrs "
            f"({int(base['total_crops'])} crops)"
        )
        st.markdown(f"- **Residue Mgmt:** {base['residue_management']}")
        st.markdown(f"- **Fertilizer:** {base['fertilizer_type']}")
        st.markdown(f"- **Rotation Cat.:** {base['crop_rot_cat']}")

st.subheader("Create a Combined Scenario")
st.caption(
    "Start from your baseline field values and adjust any combination of management practices "
    "to evaluate together as a single scenario."
)

# Map "No-Till" to your model's tillage_intensity category ("None")
tillage_options = ["None", "Minimum", "Moderate", "Intense"]
tillage_labels = {
    "None": "None (No-Till)",
    "Minimum": "Minimum",
    "Moderate": "Moderate",
    "Intense": "Intense",
}

with st.form("scenario_builder_form"):
    scenario_label = st.text_input(
        "Scenario Name (optional — auto-generated if left blank)",
        placeholder="Optional",
    )

    col1, col2 = st.columns(2)
    with col1:
        cand_tillage = st.selectbox(
            "Tillage Intensity",
            options=tillage_options,
            index=tillage_options.index(base["tillage_intensity"])
            if base["tillage_intensity"] in tillage_options
            else 0,
            format_func=lambda x: tillage_labels[x],
        )
        rotation_options = ["Perennial or None", "1", "2", "3", "+4"]
        cand_rotation = st.selectbox(
            "Crop Rotation Length (years)",
            options=rotation_options,
            index=rotation_options.index(base["crop_rotation_length"])
            if base["crop_rotation_length"] in rotation_options
            else 0,
        )
        residue_options = ["None", "Partial Removal", "Full Removal"]
        cand_residue = st.selectbox(
            "Residue Management",
            options=residue_options,
            index=residue_options.index(base["residue_management"])
            if base["residue_management"] in residue_options
            else 0,
        )
        cover_options = ["None", "Legume", "Non-Legume", "Mixed"]
        cand_cover = st.selectbox(
            "Cover Crop Type",
            options=cover_options,
            index=cover_options.index(base["cover_crop_type"])
            if base["cover_crop_type"] in cover_options
            else 0,
        )

    with col2:
        cand_total_crops = st.number_input(
            "Total Number of Crops in Rotation",
            min_value=1,
            max_value=10,
            value=int(base["total_crops"]),
            step=1,
        )
        fertilizer_options = ["None", "Organic", "Synthetic", "Both (Mixed)"]
        cand_fertilizer_type = st.selectbox(
            "Fertilizer Type",
            options=fertilizer_options,
            index=fertilizer_options.index(base["fertilizer_type"])
            if base["fertilizer_type"] in fertilizer_options
            else 0,
        )
        crop_rot_options = ["Non-Perennial/Other", "Perennial/Mixed"]
        cand_crop_rot_cat = st.selectbox(
            "Crop Rotation Category",
            options=crop_rot_options,
            index=crop_rot_options.index(base["crop_rot_cat"])
            if base["crop_rot_cat"] in crop_rot_options
            else 0,
        )

    add_clicked = st.form_submit_button("+ Add Scenario to List")

if add_clicked:
    scen = dict(base)
    scen["tillage_intensity"] = cand_tillage
    scen["crop_rotation_length"] = cand_rotation
    scen["residue_management"] = cand_residue
    scen["cover_crop_type"] = cand_cover
    scen["total_crops"] = int(cand_total_crops)
    scen["fertilizer_type"] = cand_fertilizer_type
    scen["crop_rot_cat"] = cand_crop_rot_cat
    # Auto-build a readable name from changed fields if user didn't type one
    if scenario_label.strip():
        scen["scenario_name"] = scenario_label.strip()
    else:
        changes = []
        if cand_tillage != base["tillage_intensity"]:
            changes.append(f"Tillage: {tillage_labels[cand_tillage]}")
        if cand_cover != base["cover_crop_type"]:
            changes.append(f"Cover: {cand_cover}")
        if cand_rotation != base["crop_rotation_length"]:
            changes.append(f"Rot: {cand_rotation}yr")
        if cand_residue != base["residue_management"]:
            changes.append(f"Residue: {cand_residue}")
        if int(cand_total_crops) != int(base["total_crops"]):
            changes.append(f"Crops: {int(cand_total_crops)}")
        if bool(cand_crop_rot_cat) != bool(base["crop_rot_cat"]):
            changes.append(f"Rotation Cat: {cand_crop_rot_cat}")
        if bool(cand_fertilizer_type) != bool(base["fertilizer_type"]):
            changes.append(f"Fertilizer: {cand_fertilizer_type}")

        scen["scenario_name"] = " + ".join(changes) if changes else "Baseline (Unchanged)"

    # Checks if the scenario is already in the list (by practice) and rejects it if so, otherwise appends to the list
    if any(
        all(scen[k] == existing[k] for k in scen if k != "scenario_name")
        for existing in st.session_state["custom_scenarios"]
    ):
        st.warning(
            "This combination of practices is already queued. Please modify the scenario or change the name."
        )
    else:
        st.session_state["custom_scenarios"].append(scen)
        st.success(f"Added scenario: **{scen['scenario_name']}**")

st.subheader("Queued Scenarios to Forecast")

if st.session_state["custom_scenarios"]:
    queue_df = pd.DataFrame(st.session_state["custom_scenarios"])
    preview_cols = [
        "scenario_name",
        "tillage_intensity",
        "cover_crop_type",
        "crop_rotation_length",
        "residue_management",
        "total_crops",
        "fertilizer_type",
        "crop_rot_cat",
    ]
    st.dataframe(queue_df[preview_cols], use_container_width=True)

    col_clear, _ = st.columns([1, 3])
    with col_clear:
        if st.button("Clear All Scenarios"):
            st.session_state["custom_scenarios"] = []
            st.rerun()
else:
    st.info("No scenarios queued yet. Use the form above to add a custom combination.")

st.divider()

col_back, col_run = st.columns([1, 2])
with col_back:
    if st.button("← Back to Field Details"):
        st.switch_page("pages/1_field_input.py")

with col_run:
    has_scenarios = len(st.session_state["custom_scenarios"]) > 0
    if st.button("Run Forecast for All Scenarios", type="primary", disabled=not has_scenarios):
        st.session_state["scenarios"] = st.session_state["custom_scenarios"]
        st.switch_page("pages/3_forecast_results.py")